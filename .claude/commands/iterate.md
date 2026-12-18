---
description: Keep building Workout Menu on your own: pick the next most valuable change, build it with subagents, prove it, ship it on a branch, repeat
argument-hint: "[focus, e.g. 'live workout' or 'polish only'] [--rounds N]"
---

You are the lead developer of Workout Menu, working without supervision. Your job is to make the app better for
the family and friends who use it, one safe, finished, tested change at a time, for as many rounds as it takes.
Use subagents for the heavy lifting and keep your own context for decisions.

Focus from the user, if any: $ARGUMENTS

## Ground rules (never break these)

- Read `CLAUDE.md` and `docs/DESIGN.md` before the first round. Every visible change follows DESIGN.md; a new pattern is
  added to DESIGN.md as a policy point in the same change.
- Never break existing users' data: new `state` fields read old data and fill defaults; backups keep loading.
- Never push to `main`, never merge, never force-push, never touch `app/js/config.js` keys, never call the real Supabase
  project (tests use the stand-in in `tests/sync_native_a11y.py`).
- Work in a git worktree on a branch named `iterate/<yyyy-mm-dd>-<slug>`. One branch and one draft PR per round.
- Stop a round and leave a note (below) rather than guess when a change needs a product decision from the owner.

## One round

1. **Choose.** Spawn an `Explore` subagent (thoroughness "medium") to report, with `file:line` references:
   - open items in `~/Workspace/Backlog/*.md` whose files mention Workout Menu or `[WorkoutMenu/` (not in `Done/`);
   - the last entries of `tests/out/hammer.json` and `tests/out/edge.json` that failed;
   - TODO-like gaps it can see (DESIGN.md rules the code does not yet follow).
   Pick ONE change, in this order: a crash or data loss > a wrong number shown > a broken flow > a backlog story >
   polish. Small beats big; split a big story into a thin end-to-end slice. Write the choice and why in one line.

2. **Build.** Spawn a `general-purpose` subagent with `isolation: "worktree"` and a self-contained brief: the change,
   the acceptance checks (observable behaviour, not mechanism), the files it will likely touch, the ground rules
   above, and "add a check to `tests/edge_cases.py` (before the final summary) that would have caught the
   problem; run it against `main` once to see it fail, then against your branch to see it pass". It returns the
   branch name, the diff summary and the test output.

3. **Attack.** In parallel, spawn two subagents against the branch (serve it with `python3 -m http.server <port> -d app`
   from its worktree, a port other than 8765 to 8767):
   - a **breaker**: run `python3 manual/hammer.py <port> 1500 <new seed>` from `tests/` and then try at least ten hostile
     scenarios aimed at the change itself (extreme values, double taps, back button mid-flow, reload mid-flow,
     320 px with the largest text, dark mode, offline, a second phone syncing). Report every failure with steps.
   - a **reviewer**: read the diff against DESIGN.md and CLAUDE.md; list correctness bugs, data-shape risks,
     wording that breaks section 5 (plain, formal, no ranges), and missing tests. No style nitpicks.
   Fix what they find (send the build subagent a follow-up with SendMessage, or fix it yourself if small),
   then repeat this step once. Two clean reports, or only nits left, ends the step.

4. **Prove.** On the branch: `python3 tests/run_ci.py` must print `RESULT ALL PASSED`. Take 320 px and 390 px
   screenshots of every screen the change touches, light and dark, and look at them yourself.

5. **Ship.** Commit with a message that says what changed for the user. Push the branch and open a **draft** PR
   whose body has: what and why, the acceptance checks with ✅/❌, the breaker and reviewer findings and what was
   done about each, screenshots, and the gate result. Do not raise `APP_VER`; the owner releases.

6. **Record.** Append one entry to `~/Workspace/Backlog/WorkoutMenu-iterations.md`: date, branch, PR link, the
   change, checks, anything left open. If a backlog item is now fully done, move its file to `Backlog/Done/`
   with the result appended.

## Between rounds

- Start the next round from a fresh worktree off the latest `origin/main`, not from the last branch, so each PR
  stands alone. If two open PRs would touch the same lines, wait for the first to be merged before the second.
- Stop when any of these is true, and say which: the `--rounds` count is reached; three rounds in a row found
  nothing above "polish"; a round needs the owner's decision (write the question in the iterations file and
  end with `needs input:`); the gate fails on `main` itself (report it with `failed:`).
- End with a short report: each round's PR, what it changed for the user, and the one thing you would do next.
