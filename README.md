# Workout Menu

A personal workout app for iPhone and Android. Pick a session by how you feel, log your sets and see your progress. It works offline and keeps data on the phone; signing in is optional and syncs it to your account.

Version 1.10.1. Live at **https://ballbuster3000.github.io/Workout-Menu/**

- **Plain web app.** HTML, CSS and JavaScript with no framework and no build step.
- **Two ways to install.** Add it to the home screen from the web, or install the store app, which wraps the same files with Capacitor.
- **Private by default.** Data stays on the phone unless you sign in (Supabase sync).

## Repository layout

```
app/              The web app: everything GitHub Pages serves
  index.html        Page markup and the list of scripts, in load order
  js/               App code, one file per part (config.js holds the version and sync settings)
  css/app.css       All styles
  sw.js             Service worker: offline use and updates
  img/, icons/      Exercise illustrations (CC BY-SA 4.0) and app icons
tests/            Release gate (run_ci.py) and the browser tests it runs (Playwright)
  manual/           Hand-run tools: stress test, Safari smoke test, simulations
docs/
  DESIGN.md         Design system and product rules; every change follows it
  STORE.md          Setting up sync (Supabase) and publishing to the app stores
PRIVACY.md        Privacy and safety statement (matches the in-app page)
supabase/         Sync database schema
android/, ios/    Native store-app projects (Capacitor)
assets/           Source images for the store app's icon and splash screen
scripts/          copy-web.mjs (app/ to the store app), set_version.py
.github/          CI: test and deploy to Pages, nightly stress tests, Android build, Supabase keep-alive
```

## Run it locally

```
python3 -m http.server 8765 -d app
```

Then open http://localhost:8765. Run the release gate before you push:

```
pip install playwright && python3 -m playwright install chromium
python3 tests/run_ci.py            # full gate (needs Node and Chromium)
python3 tests/run_ci.py --quick    # static checks only, a few seconds
```

## Release

1. `python3 scripts/set_version.py X.Y.Z` sets the version everywhere. The gate fails if any copy differs.
2. If files in `app/img/` changed, regenerate the `IMAGES` list in `app/sw.js` (see CLAUDE.md).
3. Push to `main`. GitHub Actions runs the gate and publishes `app/` to Pages only if it passes. Phones pick up the new version the next time the app is opened.
4. The store apps are released separately: `npm run android` / `npm run ios` (docs/STORE.md).

## Install on a phone

- **iPhone (Safari):** open the address, then Share, then Add to Home Screen.
- **Android (Chrome):** open the address, then the menu, then Install app.

Without sign-in, history lives only on that phone: deleting the app or clearing the browser's data removes it. Use Account, then Back up my data, to save a backup file.

## More

- [CLAUDE.md](CLAUDE.md): rules for changes, and the full test suite
- [docs/DESIGN.md](docs/DESIGN.md): design system and product rules
- [docs/STORE.md](docs/STORE.md): sync server and store publishing
- [PRIVACY.md](PRIVACY.md): privacy and safety
