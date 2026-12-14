# Workout Menu

A personal workout app for iPhone and Android, used by family and friends. It is a static web app (`index.html`, `css/app.css`, `js/*.js`, plus `sw.js`, `manifest.webmanifest`, `icons/`, `img/`) installed from GitHub Pages to the home screen, and the same files wrapped with Capacitor as a store app (`android/`, `ios/`, STORE.md). Each person's data lives on their phone (`localStorage` key `wm-state`). Optional sign-in syncs it to Supabase (`js/sync.js`, `supabase/schema.sql`, DESIGN.md 4w); it is off while `SUPA_URL` in `js/config.js` is empty. Store-app-only behaviour (reminders, Android back button, backups through the share sheet) is in `js/native.js` behind `isNative()` (DESIGN.md 4x).

## Rules for every change

- Read `DESIGN.md` before changing anything visible. Every change must follow it. A new pattern is added to `DESIGN.md` as a policy point in the same change, without contradicting existing rules.
- Keep it simple. No frameworks, build step, external scripts or fonts. The code is split into plain script files in `js/` that share one scope and load in the order `index.html` lists them; a file may only call, while loading, what an earlier file defines. A new file is added to `index.html`; the gate checks that `sw.js` lists it too. All paths relative (the site is served from `/Workout-Menu/`).
- Never break existing users' data. Changes to the `state` shape must read old data and fill defaults. Backups (`backupObj`, `readBackup`) must keep accepting older formats. Sync carries every field of `state`: a plain setting takes the server's value automatically, but a field that holds records two phones add to or edit (like `hist` or `body`) needs its own record-by-record rule in `mergeRemote` in `js/sync.js`.
- Wording: plain, formal, factual, no promotional language, no ranges in values ("30 min", not "20-40 min"). Subtext must tell the user something useful.
- `PRIVACY.md` and the in-app Privacy and safety page (`vPrivacy`) must say the same thing.

## Releasing

1. Raise `APP_VER` in `js/config.js` and `VERSION` in `sw.js` to the same number (`1.0.1` and `wm-1.0.1`). Without it, installed phones keep the old files.
2. If files in `img/` change, regenerate the `IMAGES` list in `sw.js` (and the `APP` list when a file is added to `css/` or `js/`):
   `python3 -c "import os,json;print(json.dumps(sorted('./img/'+f for f in os.listdir('img'))))"`
3. Run `python3 tests/run_ci.py` and fix anything that fails. `--quick` runs only the static checks.
4. Commit with a message that says what changed for the user, then push to `main`. GitHub Actions runs the same gate and deploys to Pages only if it passes. Confirm the "Test and deploy" run is green (`gh run watch`).

Prefer a branch and pull request for larger changes: the gate runs on the PR without deploying.

The store apps are released separately (STORE.md): `npm run android` / `npm run ios` copy the web app into the native projects (Node 24 or later).

## Tests

`tests/run_ci.py` is the release gate (the browser scripts run in parallel, up to three at a time, and one whose browser crashes is run again once; `--serial` runs them one at a time, `--quick` only the static checks). It starts a local server on port 8765 and runs `regression.py` (every page, sheet and workout, plus a spacing check), `edge_cases.py` (over 250 cases, including first launch and the full-screen first questions, Preferences, the health, days and menopause questions, the weekly days, period tracking, yoga and Pilates, measurements, first name, silent updates, the beginner sessions and progression), `engine_test.js` (59 Node unit tests of the progression engine in `js/engine.js`, blocks and volume, run first by `run_ci.py`; needs Node), `sync_native_a11y.py` (sign-in and sync against a stand-in Supabase on port 8767 with two phones, the store app against a stand-in Capacitor, the 13px minimum and the text sizes at 320), `personas.py` (five people answer the first questions, visit every main page at 320 and 390, light and dark, and do a workout; checks wording, leaked values, unnamed controls, overflow and script errors; see DESIGN.md §8), `backup_compat.py` (older backup formats, malformed files, old stored data) and `install_offline_backup.py` (manifest, service worker, offline, backup and restore). The gate reads the last `cases N fails M` line of a script and fails a script that stops part way, so add new edge cases before the final summary at the end of `edge_cases.py`. Other scripts in `tests/` (hammer.py, which tries to break the app with random taps, hostile input, damaged stored data, offline use and clock changes: `python3 hammer.py [port] [steps] [seed]`; gestures, drag, fuzz, centring, performance, `webkit_smoke.py` for Safari's engine after `python3 -m playwright install webkit`, the 300-day simulation) are run by hand for larger changes; they need the same server: `python3 -m http.server 8765` from the repository root, then run them from `tests/`. Screenshots go to `tests/out/` (ignored by git). `tests/onb.py` holds the shared helpers for getting past the first questions: `finish_onb` (the app as an existing user without answers sees it) and `finish_real` (answering them as a new user).

When a bug is fixed, add a check that would have caught it to `regression.py` or `edge_cases.py`, and run it once against the previous build to see it fail. The app's top-level names (`state`, `persist`, `S`, …) are reachable from `page.evaluate`, because the script files share the global scope. A test that seeds `wm-state` and then opens a page by hash must reload, or the app keeps its old state (`fresh()` in `edge_cases.py` does this).
