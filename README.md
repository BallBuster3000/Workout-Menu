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

1. Change `APP_VER` in index.html and `VERSION` in sw.js to the same new number.
2. If you add or rename an illustration in img/, the list in sw.js must match; regenerate it with:
   `python3 -c "import os,json;print(json.dumps(sorted('./img/'+f for f in os.listdir('img'))))"`
3. Run the tests (below).
4. Push or upload the files. Phones pick up the new version the next time the app is opened with a connection, and use it from the launch after that.

## Running the tests

```
pip install playwright && python3 -m playwright install chromium
python3 -m http.server 8765        # in this folder, in a second terminal
cd tests
python3 regression.py              # every page, sheet and workout; expect "ISSUES []"
python3 edge_cases.py              # 41 edge cases; expect PASS on each
python3 install_offline_backup.py  # manifest, offline reload, backup and restore
python3 gestures.py; python3 drag_reorder.py; python3 fuzz.py; python3 centring.py; python3 performance.py
python3 simulate_300_days.py grandma out/grandma.json && python3 analyse_simulation.py out/grandma.json
```

Screenshots are written to tests/out/.

## Known limits of this version

- No accounts and no cross-device sync. Adding them needs a backend (for example Supabase or Firebase) and a sign-in method.
- Not in the App Store. Publishing there needs an Apple Developer account, a native wrapper (for example Capacitor), a hosted privacy policy, and features beyond a repackaged website to meet App Review guideline 4.2.
- No reminders or notifications.
- Inside Claude the same file uses the Claude account for storage; the stand-alone version does not.
