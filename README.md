# Session trainer

Replays the first 15 minutes after the NQ futures opens (9:30 am and 6 pm New York) from real 1-minute bars, with the date hidden. Trade it in real time, then get the reveal, your trades marked on the chart, an automatic analysis and a running trading report.

It's a web app you can install: open the site, then

- **iPhone / iPad (Safari):** Share → **Add to Home Screen**
- **Android (Chrome):** menu → **Install app** (or **Add to Home screen**)
- **Laptop (Chrome or Edge):** the install icon at the right of the address bar

Once installed it opens full screen and works offline.

## Pace

- **Live** (default): real time for the whole session, like the real open.
- **Quick:** 3× while you're flat, real time once you're in a trade.

Why Quick is 3× and not 10×: fast-forward multiplies your reaction time in market time. A 0.4–0.8 s reaction at 10× lets 4–8 s of market pass. At the NY open in this data (about 37 pts standard deviation per minute), that's roughly 8–11 pts of typical movement before your click lands, against 2–3 pts at real time. At 3× it's about 4–6 pts. Fast-forward also compresses the boring flat stretches. Sitting through those patiently is a big part of the live skill, and a chart that slows down once you enter quietly rewards entering. Practice carries over best when the timing and information match the real thing ("representative learning design", Pinder, Davids, Renshaw & Araújo, 2011). The deck is also small (about two new sessions a day), so the number of sessions you can get through isn't the bottleneck.

Each session records its pace, and Review breaks results down by Live vs Quick, so your own numbers show whether Quick is hurting you.

## Your history

Your sessions are saved on the device you play on. Use **Export history** to back them up or move them to another device, and **Import history** there. Importing skips sessions you already have, so you can merge freely.

## Data

`sessions.json` holds the sessions. Each is `{d, k, c, b}`: date, open (`Morning` or `Evening`), up to 180 lead-in bars and the 15 session bars, every bar `[open, high, low, close, volume]`.

Yahoo Finance only keeps about 30 days of 1-minute history, so `.github/workflows/update-data.yml` runs `scripts/update_sessions.py` every evening and commits any new sessions. The deck grows from there. You can run it by hand from the **Actions** tab (**Add new sessions → Run workflow**) or locally:

```
python scripts/update_sessions.py sessions.json
```

GitHub pauses scheduled workflows in repositories with no activity for 60 days. If the data stops growing, re-enable the workflow in the Actions tab.

The data comes from Yahoo Finance's public chart endpoint and is for personal practice.

## Updating the app

`sw.js` caches the app for offline use. After changing `index.html`, bump `VERSION` in `sw.js` so installed copies pick up the change (they update on the next launch after that).
