# Workout Menu

A personal workout app for iPhone and Android. You pick a session by how you feel, log sets and see progress. It installs from a web address to the home screen, works offline, and keeps all data on the phone.

Version 1.0.0. Intended for family and friends; not yet an App Store app.

## What is in this folder

| Path | Purpose |
|---|---|
| index.html | The whole app: layout, styles and code in one file |
| manifest.webmanifest | Name, icon and colours used when the app is added to a home screen |
| sw.js | Service worker: makes the app work offline and picks up new versions |
| icons/ | App icons (192, 512, maskable 512, Apple touch 180) |
| img/ | Exercise illustrations (CC BY-SA 4.0, credited in the app) |
| DESIGN.md | Design system and product rules; every change is checked against it |
| PRIVACY.md | Privacy and safety statement, matching the in-app page |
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

Each person's history is stored on their own phone, in the browser storage that belongs to the app. Nothing is sent to a server. This means:

- Deleting the app from the home screen, or clearing Safari website data, deletes the history.
- On iPhone, Safari can clear data for a site that has not been opened for several weeks. Opening the app from the home screen regularly avoids this; the app also asks the phone to keep its storage.
- There is no sync between devices.

Account, then "Back up my data", saves a backup file (or copies it as text). The app reminds people once a month after their fifth workout. To move to a new phone, or after data is lost, use Account, then "Restore from a backup".

## Releasing a new version

Every push to `main` runs the release gate on GitHub Actions ("Test and deploy"). If it passes, the app is published to GitHub Pages; if it fails, the live app stays on the last good version. Pull requests run the gate without publishing. GitHub Pages must be set to Source: GitHub Actions (Settings, Pages).

1. Change `APP_VER` in index.html and `VERSION` in sw.js to the same new number. The gate fails if they differ.
2. If you add or rename an illustration in img/, regenerate the list in sw.js (the gate fails if it is out of date):
   `python3 -c "import os,json;print(json.dumps(sorted('./img/'+f for f in os.listdir('img'))))"`
3. Run `python3 tests/run_ci.py` locally.
4. Push. Phones pick up the new version the next time the app is opened with a connection, and use it from the launch after that.

## Running the tests

```
pip install playwright && python3 -m playwright install chromium
python3 tests/run_ci.py            # release gate: static checks, regression, edge cases, offline and backup
python3 tests/run_ci.py --quick    # static checks only, a few seconds
```

The other scripts in tests/ (gestures, drag, fuzz, centring, performance, the 300-day simulation) are run by hand: start `python3 -m http.server 8765` in this folder, then run them from tests/. Screenshots are written to tests/out/.

## Known limits of this version

- No accounts and no cross-device sync. Adding them needs a backend (for example Supabase or Firebase) and a sign-in method.
- Not in the App Store. Publishing there needs an Apple Developer account, a native wrapper (for example Capacitor), a hosted privacy policy, and features beyond a repackaged website to meet App Review guideline 4.2.
- No reminders or notifications.
- Inside Claude the same file uses the Claude account for storage; the stand-alone version does not.
