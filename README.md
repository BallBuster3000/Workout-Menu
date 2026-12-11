# Workout Menu

A personal workout app for iPhone and Android. You pick a session by how you feel, log sets and see progress. It installs from a web address to the home screen or, once published, from the App Store and Google Play. It works offline and keeps data on the phone; people who sign in also have it synced to their account.

Version 1.8.0. Intended for family and friends. STORE.md describes the sync server and the store apps.

## What is in this folder

| Path | Purpose |
|---|---|
| index.html | The page: the app's markup and the list of its code files, in load order |
| css/app.css | All styles |
| js/ | The app code, one file per part (figures, workouts, state, sync, native, engine, recommendation, views, sheets, progress, onboarding, timer, events, start-up). js/config.js holds the version and the sync server settings. No build step: the browser loads these files as they are |
| manifest.webmanifest | Name, icon and colours used when the app is added to a home screen |
| sw.js | Service worker: makes the web app work offline and picks up new versions |
| icons/ | App icons (192, 512, maskable 512, Apple touch 180) |
| img/ | Exercise illustrations (CC BY-SA 4.0, credited in the app) |
| DESIGN.md | Design system and product rules; every change is checked against it |
| PRIVACY.md | Privacy and safety statement, matching the in-app page |
| STORE.md | Setting up the sync server (Supabase) and publishing to Google Play and the App Store |
| supabase/schema.sql | The sync database: one row per person, readable only by its owner |
| android/, ios/, capacitor.config.json, package.json, scripts/, assets/ | The store app (Capacitor) and its icons |
| tests/ | Browser tests (Playwright) |

## Putting it online

The app is a set of static files. It needs HTTPS for offline use and installation, which both hosts below provide free.

**GitHub Pages**
1. Create a repository on GitHub and push this folder to it.
2. In the repository, open Settings, then Pages. Under Source choose "Deploy from a branch", branch `main`, folder `/ (root)`.
3. After a minute the app is at `https://<your-user>.github.io/<repository>/`.

**Netlify**
1. Sign in at app.netlify.com and choose "Add new site", then "Deploy manually".
2. Drag this folder onto the page. The address is shown when the upload finishes.

Share the address with the people who will use the app.

## Adding it to a phone

**iPhone (Safari):** open the address, tap Share, then "Add to Home Screen", then Add.
**Android (Chrome):** open the address, tap the menu, then "Install app" or "Add to Home screen".

Open it from the home screen icon after that. It runs full screen and works without a connection.

## Data and backups

Each person's history is stored on their own phone. Signing in (Account, "Sign in to sync") also keeps it in their account on the sync server, so it appears on every phone they sign in on and survives losing a phone. Sign-in appears only once the server is set up (STORE.md).

Without signing in, nothing is sent anywhere, which means:

- Deleting the app, or clearing Safari website data, deletes the history.
- On iPhone, Safari can clear data for a site that has not been opened for several weeks. Opening the app from the home screen regularly avoids this; the app also asks the phone to keep its storage.

Account, then "Back up my data", saves a backup file. The app reminds people who are not signed in once a month after their fifth workout. To move to a new phone without signing in, or after data is lost, use Account, then "Restore from a backup".

## Releasing a new version

Every push to `main` runs the release gate on GitHub Actions ("Test and deploy"). If it passes, the app is published to GitHub Pages; if it fails, the live app stays on the last good version. Pull requests run the gate without publishing. GitHub Pages must be set to Source: GitHub Actions (Settings, Pages).

1. Change `APP_VER` in js/config.js and `VERSION` in sw.js to the same new number. The gate fails if they differ.
2. If you add or rename an illustration in img/, regenerate the list in sw.js (the gate fails if it is out of date):
   `python3 -c "import os,json;print(json.dumps(sorted('./img/'+f for f in os.listdir('img'))))"`
3. Run `python3 tests/run_ci.py` locally.
4. Push. Phones pick up the new version the next time the app is opened with a connection, and use it from the launch after that.
5. The store apps are updated separately, by uploading a new build (STORE.md).

## Running the tests

```
pip install playwright && python3 -m playwright install chromium
python3 tests/run_ci.py            # release gate: static checks, regression, edge cases, sync, store app, text sizes, offline and backup
python3 tests/run_ci.py --quick    # static checks only, a few seconds
```

The other scripts in tests/ (gestures, drag, fuzz, centring, performance, the 300-day simulation) are run by hand: start `python3 -m http.server 8765` in this folder, then run them from tests/. Screenshots are written to tests/out/.

## Known limits of this version

- Sync needs the Supabase project from STORE.md; until `js/config.js` names it, the app behaves as before (data on the phone only).
- The store apps need developer accounts and a Mac for the iPhone build (STORE.md). Reminders exist only in the store apps; a web page cannot schedule notifications while it is closed.
- A setting changed on two phones before either syncs keeps the value from the phone that synced first. Workouts, body records and soreness are never lost this way.
