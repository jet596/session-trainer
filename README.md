# Session trainer

Replays the first 15 minutes after the NQ futures opens (9:30 am and 6 pm New York) from real 1-minute bars, with the date hidden. Trade it in real time, then get the reveal, your trades marked on the chart, an automatic analysis and a running trading report.

It's a web app you can install: open the site, then

- **iPhone / iPad (Safari):** Share → **Add to Home Screen**
- **Android (Chrome):** menu → **Install app** (or **Add to Home screen**)
- **Laptop (Chrome or Edge):** the install icon at the right of the address bar

Once installed it opens full screen and works offline.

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
