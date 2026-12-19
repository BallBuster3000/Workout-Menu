# Workout Menu

A personal workout app for iPhone and Android, used by family and friends. It is a static web app in `app/` (`index.html`, `css/app.css`, `js/*.js`, `sw.js`, `manifest.webmanifest`, `icons/`, `img/`) installed from GitHub Pages to the home screen, and the same files wrapped with Capacitor as a store app (`android/`, `ios/`, docs/STORE.md). Paths below such as `js/sync.js` are inside `app/`; docs are in `docs/` (DESIGN.md, STORE.md), PRIVACY.md stays at the root because the store listings link to it. Each person's data lives on their phone (`localStorage` key `wm-state`). Optional sign-in syncs it to Supabase (`js/sync.js`, `supabase/schema.sql`, docs/DESIGN.md 4w); it is off while `SUPA_URL` in `js/config.js` is empty. Store-app-only behaviour (reminders, Android back button, backups through the share sheet) is in `js/native.js` behind `isNative()` (DESIGN.md 4x).

## Rules for every change

- Read `docs/DESIGN.md` before changing anything visible. Every change must follow it. A new pattern is added to `DESIGN.md` as a policy point in the same change, without contradicting existing rules.
- Keep it simple. No frameworks, build step, external scripts or fonts. The code is split into plain script files in `js/` that share one scope and load in the order `index.html` lists them; a file may only call, while loading, what an earlier file defines. A new file is added to `index.html`; the gate checks that `sw.js` lists it too. All paths relative (the site is served from `/Workout-Menu/`).
- Never break existing users' data. Changes to the `state` shape must read old data and fill defaults. Backups (`backupObj`, `readBackup`) must keep accepting older formats. Sync carries every field of `state`: a plain setting takes the server's value automatically, but a field that holds records two phones add to or edit (like `hist` or `body`) needs its own record-by-record rule in `mergeRemote` in `js/sync.js`.
- Wording: plain, formal, factual, no promotional language, no ranges in values ("30 min", not "20-40 min"). Subtext must tell the user something useful.
- `PRIVACY.md` and the in-app Privacy and safety page (`vPrivacy`) must say the same thing.

## Where to look

Start at the first place listed for the kind of change, then check the others. `docs/DESIGN.md` opens with a Contents list of its sections. A visible change still follows the whole guide, because rules for one change are often spread over several sections (a call-to-action colour is set by the tokens in §2, the call-to-action rules in 4ab.2 and the contrast rules in §6).

| Change | Read first | Also check |
|---|---|---|
| Colour, size, spacing or type | DESIGN.md §2 tokens (`:root` in `css/app.css`) | 4q sizing, §6 contrast, light and dark |
| A component, row or sheet | §3 atomic design, then the section for that part (4, 4b, 4c, 4l) | §7 adding something new, 4n density |
| Calls to action | 4ab.2 | §2 accent and coral hues, §6 |
| Wording, labels, tips | §5 content and voice | 4k plain words, the wording rule above |
| A page under Account, Settings | 4y, 4g | 4b control slot, 4o confirm before deleting |
| Weekly plan, suggestions, rest days | 4h, 4j | 4i long-term rules, 4ab.5 |
| Weights, sets, progression | 4s, 4u (`js/engine.js`) | 4e suggested numbers, `tests/engine_test.js` |
| During a workout, timer, sharing | 4z, 4aa.1, 4aa.5, 4ad | 4c bottom layers |
| The `state` shape, backups | the data rule above, 4r | `backupObj`, `readBackup`, `tests/backup_compat.py` |
| Sign-in and sync | 4w (`js/sync.js`) | `mergeRemote`, `tests/sync_native_a11y.py` |
| Store app only | 4x (`js/native.js`) | docs/STORE.md |
| Privacy | `PRIVACY.md` and `vPrivacy` together | 4r |
| Screen sizes | 4f | 320 and 390 wide, every text size (§6) |
| Tests | Tests below, DESIGN.md §8 | `tests/onb.py` helpers |

A new design topic becomes the next section of 4, before §5 (after 4ad comes 4ae). A rule that refines an existing topic goes into that section. Section numbers never change, because the code cites them. After adding or renaming a section, run `python3 scripts/design_toc.py`. The quick gate fails if the Contents list is out of date or a section is out of order.

## Releasing

1. Set the new version everywhere with `python3 scripts/set_version.py X.Y.Z` (`APP_VER`, `sw.js` `VERSION`, package.json, README, PRIVACY.md, iOS). Without it, installed phones keep the old files, and the gate fails if they differ.
2. If files in `img/` change, regenerate the `IMAGES` list in `sw.js` (and the `APP` list when a file is added to `css/` or `js/`):
   `cd app && python3 -c "import os,json;print(json.dumps(sorted('./img/'+f for f in os.listdir('img'))))"`
3. Run `python3 tests/run_ci.py` and fix anything that fails. `--quick` runs only the static checks.
4. Commit with a message that says what changed for the user, then push to `main`. GitHub Actions runs the same gate and deploys to Pages only if it passes. Confirm the "Test and deploy" run is green (`gh run watch`).

Prefer a branch and pull request for larger changes: the gate runs on the PR without deploying.

The store apps are released separately (docs/STORE.md): `npm run android` / `npm run ios` copy `app/` into the native projects (Node 24 or later).

## Tests

`tests/run_ci.py` is the release gate (the browser scripts run in parallel, up to three at a time, and one whose browser crashes is run again once; `--serial` runs them one at a time, `--quick` only the static checks; it stops at once if ports 8765 or 8767 are already in use, for example by a second checkout running its own gate, because it would otherwise test that copy's files). It serves `app/` on port 8765 and runs `regression.py` (every page, sheet and workout, plus a spacing check), `edge_cases.py` (over 250 cases, including first launch and the full-screen first questions, Preferences, the health, days and menopause questions, the weekly days, period tracking, yoga and Pilates, measurements, first name, silent updates, the beginner sessions and progression), `engine_test.js` (59 Node unit tests of the progression engine in `js/engine.js`, blocks and volume, run first by `run_ci.py`; needs Node), `sync_native_a11y.py` (sign-in and sync against a stand-in Supabase on port 8767 with two phones, the store app against a stand-in Capacitor, the 13px minimum and the text sizes at 320), `personas.py` (five people answer the first questions, visit every main page at 320 and 390, light and dark, and do a workout; checks wording, leaked values, unnamed controls, overflow and script errors; see DESIGN.md §8), `backup_compat.py` (older backup formats, malformed files, old stored data) and `install_offline_backup.py` (manifest, service worker, offline, backup and restore). The gate reads the last `cases N fails M` line of a script and fails a script that stops part way, so add new edge cases before the final summary at the end of `edge_cases.py`. `edge_cases.py` runs as three processes at once (`WM_SHARD=k/3`; by hand with no `WM_SHARD` it runs everything), each taking its share of the top-level `for p in section():` blocks: put new cases in such a block, open browsers with `launch(p)` (or `mk`, `fresh`, `mkh`), never `p.chromium.launch`, and never use a name an earlier block set, because that block may run in another process. The scripts in `tests/manual/` are run by hand for larger changes, from `tests/` (for example `python3 manual/hammer.py 8765 1500 7`), with the app served: `python3 -m http.server 8765 -d app` from the repository root. `hammer.py [port] [steps] [seed]` tries to break the app with random taps, hostile input, damaged stored data, offline use and clock changes (the nightly workflow runs it, and `webkit_smoke.py` for Safari's engine after `python3 -m playwright install webkit`); `gestures.py`, `drag_reorder.py`, `fuzz.py`, `centring.py` and `performance.py` check one area each; `simulate_300_days.py <persona> <out.json>` and `sim_progression.py` simulate long use and progression, and `analyse_simulation.py`, `analyse_progression.py` and `metrics_progression.py` summarise their JSON output. Screenshots go to `tests/out/` (ignored by git). `tests/onb.py` holds the shared helpers for getting past the first questions: `finish_onb` (the app as an existing user without answers sees it) and `finish_real` (answering them as a new user).

When a bug is fixed, add a check that would have caught it to `regression.py` or `edge_cases.py`, and run it once against the previous build to see it fail. The app's top-level names (`state`, `persist`, `S`, …) are reachable from `page.evaluate`, because the script files share the global scope. A test that seeds `wm-state` and then opens a page by hash must reload, or the app keeps its old state (`fresh()` in `edge_cases.py` does this).
