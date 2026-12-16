"""Add new open sessions for one market from Yahoo Finance 1-minute bars.

Each session is {d: 'YYYY-MM-DD', k: 'Morning'|'Evening', c: lead-in bars, b: 15 session bars},
every bar [open, high, low, close, volume]. Morning = 9:30-9:44 ET, Evening = 18:00-18:14 ET.
Lead-in is up to 600 bars (10 hours) before the open, within 24 hours. Existing sessions keep their
session bars; their lead-in is extended if Yahoo still has the earlier bars. Only new sessions are added. Yahoo only serves about 30 days of 1-minute history, which is why this runs daily.

Standard library only:  python scripts/update_sessions.py [MARKET] [path/to/file.json]
MARKET is one of NQ (default, sessions.json), ES, CL, GC, BTC (sessions-<MARKET>.json).
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

# Yahoo symbol and tick size (prices are rounded to the tick)
MARKETS = {'NQ': ('NQ=F', 0.25), 'ES': ('ES=F', 0.25), 'CL': ('CL=F', 0.01), 'GC': ('GC=F', 0.1), 'BTC': ('BTC=F', 5.0)}
SYMBOL, TICK = MARKETS['NQ']
LEAD = 600
OPENS = {'Morning': (9, 30), 'Evening': (18, 0)}


def us_eastern_offset(utc):
    """Hours from UTC for New York at this UTC time (US DST rules since 2007)."""
    y = utc.year
    mar = datetime(y, 3, 8, tzinfo=timezone.utc)   # second Sunday of March
    start = mar + timedelta(days=(6 - mar.weekday()) % 7, hours=7)   # 2:00 EST = 7:00 UTC
    nov = datetime(y, 11, 1, tzinfo=timezone.utc)  # first Sunday of November
    end = nov + timedelta(days=(6 - nov.weekday()) % 7, hours=6)     # 2:00 EDT = 6:00 UTC
    return -4 if start <= utc < end else -5


def fetch(p1, p2):
    url = ('https://query1.finance.yahoo.com/v8/finance/chart/%s?interval=1m&period1=%d&period2=%d&includePrePost=true'
           % (urllib.parse.quote(SYMBOL), p1, p2))
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)['chart']['result'][0]
    q = res['indicators']['quote'][0]
    out = {}
    for i, t in enumerate(res.get('timestamp') or []):
        o, h, l, c, v = q['open'][i], q['high'][i], q['low'][i], q['close'][i], q['volume'][i]
        if None in (o, h, l, c):
            continue
        rt = lambda x: round(round(x / TICK) * TICK, 4)
        out[t] = [rt(o), rt(h), rt(l), rt(c), int(v or 0)]
    return out


def main():
    global SYMBOL, TICK
    args = sys.argv[1:]
    market = args.pop(0).upper() if args and not args[0].endswith('.json') else 'NQ'
    if market not in MARKETS:
        sys.exit('Unknown market %s; use one of %s' % (market, ', '.join(MARKETS)))
    SYMBOL, TICK = MARKETS[market]
    path = args[0] if args else ('sessions.json' if market == 'NQ' else 'sessions-%s.json' % market)
    try:
        with open(path, encoding='utf-8') as f:
            sessions = json.load(f)
    except FileNotFoundError:
        sessions = []
    have = {(s['d'], s['k']) for s in sessions}

    # Yahoo allows 7 days of 1-minute bars per request, going back about 30 days
    now = int(time.time())
    bars = {}
    for back in range(28, 0, -7):
        p1, p2 = now - back * 86400, min(now, now - (back - 7) * 86400)
        try:
            bars.update(fetch(p1, p2))
        except Exception as e:  # one bad chunk shouldn't lose the rest
            print('chunk failed:', e)
        time.sleep(1)
    if not bars:
        sys.exit('No data from Yahoo')

    ts = sorted(bars)
    local = {}  # (date, hh, mm) -> index in ts
    for i, t in enumerate(ts):
        u = datetime.fromtimestamp(t, timezone.utc)
        et = u + timedelta(hours=us_eastern_offset(u))
        local[(et.strftime('%Y-%m-%d'), et.hour, et.minute)] = i

    def lead_for(first):
        return [j for j in range(max(0, first - LEAD), first) if ts[first] - ts[j] <= 24 * 3600]

    # longer lead-in for sessions already in the file, where Yahoo still has the bars
    longer = 0
    for s in sessions:
        hh, mm = OPENS[s['k']]
        first = local.get((s['d'], hh, mm))
        if first is None or len(s['c']) >= LEAD:
            continue
        lead = lead_for(first)
        if len(lead) > len(s['c']):
            s['c'] = [bars[ts[j]] for j in lead]
            longer += 1

    added = 0
    for d in sorted({k[0] for k in local}):
        for kind, (hh, mm) in OPENS.items():
            if (d, kind) in have:
                continue
            idx = [local.get((d, hh, mm + m)) for m in range(15)]
            if None in idx or idx != list(range(idx[0], idx[0] + 15)):
                continue  # incomplete or still forming
            first = idx[0]
            lead = lead_for(first)
            if len(lead) < 60:
                continue
            sessions.append({'d': d, 'k': kind, 'c': [bars[ts[j]] for j in lead], 'b': [bars[ts[j]] for j in idx]})
            have.add((d, kind))
            added += 1

    sessions.sort(key=lambda s: (s['d'], 0 if s['k'] == 'Morning' else 1))
    with open(path, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(s, separators=(',', ':')) for s in sessions) + '\n]\n')
    print('%s: added %d session(s), longer lead-in for %d; %d in total, %s to %s' % (market, added, longer, len(sessions), sessions[0]['d'], sessions[-1]['d']))


if __name__ == '__main__':
    main()
