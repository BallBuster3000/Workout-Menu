# Workout Menu: Design Guide

This guide decides every UI question in the app. When something new is added, it is built from the pieces below, in the order below. If a new need does not fit, the guide is updated first, then the code. File paths in this guide (`js/config.js`, `css/app.css`, `sw.js`, `index.html`) are inside the `app/` folder.

**Rule for every change.** Before any UI change ships: (1) check it against this guide and fix anything that breaks a rule here; (2) if the change introduces something the guide does not cover (a new component, state, layer or measurement), add it here as a new policy point in the same change; (3) check the screens it touches on a 320 and a 390 wide phone, light and dark, with the bottom bars and the mini timer showing.

## 1. Principles

1. **Calm and familiar.** It should feel like a built-in iPhone app: grouped lists, large titles, one accent colour. Nothing decorative.
2. **One job per screen.** Pick a workout, do it, see it done. Extra information goes behind a tap.
3. **For everyone.** Beginners, older people and stiff joints are first-class. Every workout has a simpler path, and nothing depends on colour alone, small text or fast reactions.
4. **Show, then hide.** Controls appear when they are needed (the Per hand / Total switch appears after you tap a weight box), not all at once.
5. **Few words.** Labels are short, plain and in sentence case. No exclamation marks, no hype.

## 2. Design tokens

All values live as CSS custom properties in `:root`. Never hard-code a colour or size that a token covers.

### Colour

The palette is **neutrals plus one complementary pair**: a deep teal and its complement, a warm coral. Nothing else. Teal carries everything positive or interactive; coral carries everything that needs care. Every other surface is a neutral grey.

| Token | Light | Dark | Used for |
|---|---|---|---|
| `--bg` | #F2F2F7 | #000000 | Page background |
| `--grp` | #FFFFFF | #1C1C1E | Cards, grouped lists, sheets |
| `--ink` | #111111 | #F2F2F2 | Main text, primary (black/white) buttons |
| `--mute` | #636366 | #98989F | Secondary text, labels, units (4.5:1 on white, on `--bg`, on `--neu` tags and on `--hover`) |
| `--faint` | #C2C2C6 | #5A5A5E | Placeholders, chevrons, empty states |
| `--sep` | #E2E2E6 | #38383A | Hairlines between rows |
| `--neu` | #ECECF0 | #2C2C2E | Neutral fills: value boxes, icon buttons, rank badges, chips, secondary buttons, Moderate tag |
| `--rest` | #4A7A74 | #64988F | Rest days: week-row circle, calendar day, Rest day hero. A muted teal, so rest sits inside the palette without reading as a workout. The check on it uses `--on-acc` |
| `--track` | #E4E4E9 | #2C2C2E | Segmented-control tracks, search fields, empty progress dots |
| `--thumb` | #FFFFFF | #636366 | The raised selected segment |
| `--grp2` | #F2F2F7 | #2C2C2E | A grouped list inside a sheet |
| `--hover` / `--press` | #E5E5EA / #E5E5EA | #2C2C2E / #2C2C2E | Row hover (mouse only) and pressed rows |
| `--inv` / `--on-inv` / `--acc-inv` | #1C1C1E / #FFF / #3CC4B4 | #F2F2F2 / #111 / #0B786E | Toasts: inverted surface, its text and its Undo link |
| `--acc` | #0B786E | #3CC4B4 | **Teal.** Links, selected states, done, workout days, charts, rank 1, Easy |
| `--acc-1/2/3` | #E6F3F1 / #C4E5DF / #8FCFC5 | #0F2B28 / #164640 / #22685F | Teal tints: done card, stretching-only days, Easy tag |
| `--on-acc` | #FFFFFF | #03211E | Text and ticks on a solid teal fill |
| `--on-alt` | #FFFFFF | #111111 | Text on a solid coral fill (Delete, End, swipe Delete). White on the light coral is 6.0:1; dark text on the dark coral is 8.5:1 |
| `--alt` | #A8432D | #FF8B72 | **Coral (complement).** Sore and pain, Hard tag, End and Delete, timer work phase |
| `--alt-1` | #FBEBE6 | #3A1D16 | Coral tint: Hard tag, sore banners |

`--ok`, `--green`, `--red` and `--orange` are kept only as aliases (`--ok`/`--green` → teal, `--red`/`--orange` → coral) so older rules resolve to the pair.

Rules:
- **Two hues, each with one meaning.** Teal = tap it, or it went well. Coral = be careful, or it removes something. No blue, green, amber, purple or other one-off colours.
- **Rest is muted, not bright.** Rest days and the rest-day check use `--rest`, a muted teal, so they match the theme and stay quieter than a workout day. The Moderate tag stays grey.
- **Tints before solids.** Large areas use the lightest tint (`-1`); solid teal or coral is for small marks only (dots, ticks, badges, one bar series).
- **Difficulty** reads as a scale across the pair: Easy = teal tint, Moderate = neutral, Hard = coral tint, always with the 1–3 bar icon and a word, so colour is never the only signal.
- **Primary buttons stay black (white in dark mode).** Colour is not needed to make the main action stand out.
- **Dark mode** uses its own lighter values of the same two hues; text on a solid fill switches to `--on-acc` (teal) or `--on-alt` (coral). White on the dark-mode teal or coral fails 4.5:1, so never hard-code white or black on a solid fill.
- **Contrast.** Coral text is at least 4.5:1 on `--grp`, `--bg`, `--alt-1`, `--hover` and `--press` in both themes. Teal and neutral text follow the same floor.
- **One exception to token fills:** the exercise figure `.fig` is a black pictogram drawn on a white panel in both themes (the images are not recoloured), so it sets its own white background and `#111` ink.
- A new colour needs a design-guide change first. Do not add a hex value or a `light-dark()` pair in a component; every fill is a token. The only exception is the iOS switch track.

### Typography

System font only (`-apple-system, system-ui`), so it works offline and matches iOS. Sizes follow the iOS text styles and nothing else:

| Style | Size / weight | Used for |
|---|---|---|
| Large title | 34 / 700 | Page titles ("Workouts") |
| Title 1 | 28 / 700 | "Done for today" |
| Title 2 | 22 / 700 | Sheet titles, stat tiles |
| Title 3 | 20 / 600 | Stepper values, profile name |
| Headline | 17 / 600 | Compact header title, calendar month, emphasised lines |
| Body | 17 / 400 | Row titles, exercise names, notes, inputs |
| Subhead | 15 / 400 | Row subtitles, sets and reps, values, links, segmented controls |
| Footnote | 13 / 400 (600 in badges) | Section labels, hints, legends, rank badges |
| Caption | 13 / 400 (600 in tags) | Tags, credits, weekday letters, set labels |
| Tab label | 13 / 500 | Tab bar labels only |
| Chart axis | 13 / 400 | Inside charts only |
| Timer | 76 / 300, tabular | Full-screen timer only |

**Nothing is smaller than 13px.** The app is used by older people, so the smallest text (captions, tags, tab labels, chart axes) is 13px, the iOS Footnote size. The release gate checks every main page, a workout and the charts for anything smaller.

**Text size.** Settings, General starts with Text size: Standard, Large or Larger (a segmented control). Every size in the table above is multiplied by `--fs` (1, 1.15 or 1.3) in `css/app.css`; a new font size is always written `calc(Npx*var(--fs))` with N from this table. Two exceptions keep a fixed size: tab labels stay 13px (as iOS keeps tab bars fixed and the icons carry the meaning), and the timer digits stay as they are. At Large and Larger, rows wrap rather than clip, and the Progress period control becomes two rows of three. A title word too long for the line ("Progression", "Themistocles" at Larger on a 320 screen) breaks onto the next line rather than running off the screen. Layout must hold with wider system fonts too, as some Android phones use them; the release gate on GitHub runs with a wider font than an iPhone. The choice is part of the person's data (`state.fs`), so it syncs and is backed up. Older data without it opens at Standard.

Colour and type work together:
- **Text uses three greys only:** `--ink` for content, `--mute` for supporting text, `--faint` for placeholders.
- **Teal text** only on things you can tap (links, back button, action rows, the selected tab, a suggested weight to try).
- **Coral text** only for warnings (sore, "Loads your elbow") and destructive actions.
- **Weight carries hierarchy before colour:** 700 for titles, 600 for emphasis and selected states, 500 only for tab labels, 400 for everything else.
- **Numbers** use `font-variant-numeric: tabular-nums` (weights, sets, timers, stats), so columns line up.
- **Text inputs** are 16px or larger (we use 17), so iOS does not zoom in.
- **Section labels** use sentence case at 13px in `--mute`, never all caps. The one exception is the timer's phase label (GET READY / WORK / REST).
- **No more than three text sizes on one card,** not counting tags and buttons. Nothing between the sizes in this table, and no weight other than 400, 600 and 700 (500 is for tab labels only).

### Spacing (4-point grid)

| Token | Value | Used for |
|---|---|---|
| xs | 4 | Icon to label, tag gaps |
| s | 8 | Inside compact controls, between stacked text |
| m | 12 | Between columns in a row, between buttons |
| l | 16 | Card padding, page side margin, row padding |
| xl | 24 | Between sections |

- **Page side margin:** 16 to the card edge. Titles, section labels, row text and notes all start 16 further in (32 from the screen edge on a phone), so the text forms one left line.
- **Rows:** 12 vertical and 16 horizontal padding, at least 50 tall (52 for exercise rows).
- **Hairlines** start where the row's text starts, not at the card edge.

### Shape and elevation

- **Radius:** cards 12, buttons 12, value boxes and segmented tracks 9, segments inside a track 7, search fields 10, sheets 14 (top corners), pills and round buttons fully round.
- **Shadows** are only for things that float: sheets, the mini timer and pressed toggles. Cards are flat.

### Motion

- **Durations:** 120 ms for a press, 250–400 ms for entering, 2.6–3 s for slow breathing loops (the done checkmark runs at 3 s).
- **Easing:** `cubic-bezier(.2,.8,.2,1)` for entering (no overshoot or bounce curves), `ease-in-out` for loops.
- **Animate only on arrival.** Toggling something on the same page does not replay entrance animations.
- **Loops are rare and small:** the done checkmark and the live dot. The done card background, the week-strip dots and the timer buttons never loop. Today's ring in the calendar does not animate. A pulsing ring must stay inside its own space, never over a neighbour.
- **`prefers-reduced-motion`** turns all of it off.

## 3. Atomic design

Build upward. A page is never styled directly; it is made of organisms, which are made of molecules, which are made of atoms.

### Atoms

| Atom | Spec |
|---|---|
| Primary button `.btn` | 50 tall, full width, radius 12, `--ink` background with `--grp` text, 17/600 |
| Secondary button `.btn.lt2` | Same size, light grey background |
| Destructive button `.btn.red` | Same size, red background. Only inside a confirm sheet |
| Button pair | Two buttons side by side always share one row with **equal width and height** (`flex: 1 1 0`, 50 tall), with a 10 gap and no extra top margin. Secondary (Back, Skip, Cancel) goes on the left and primary (Next, Save, Pause) on the right. Stacked pairs use full width with a 10 gap |
| Text button `.lnk`, `.txtbtn` | Accent (or red for End), no background, 44 tap height. A link smaller than 44 keeps its look and gains the area with an invisible `::after` |
| Round icon button `.tmb`, `.ib`, `.x`, `.calb`, `.tmr button`, `.stepper.sm button` | 32 diameter with a 44 tap area (an invisible `::after` with a 6 px inset), `--neu` fill, glyph drawn as SVG (never a text character). Play is solid accent |
| Value box `.rxb` | `--neu` box, radius 9, one fixed size per page (see 4b), centred tabular numbers and a pencil icon. Means "tap to change" |
| Segmented control `.choice`, `.seg` | Grey track with a white raised selected segment. Segments are always **equal width**. In a row it fills the control slot (see section 4b); with three or more options it moves under the label at full width. Used only to pick one of several named options, never for on/off |
| Switch `.sw` | iOS switch, 51 × 31, teal when on. The only control for an on/off setting. The row label says what turns on |
| Action row `.r.act` / `.r.rd` | Accent (or red for destructive) text, left aligned like every other row, **no chevron**. Used for rows that do something on this page or open a sheet (Add exercise, Show others, Delete) |
| Chip `.chip` | Round pill used to filter or select. Selected is ink-filled |
| Tag `.tg span` | 13px pill for information only, not tappable |
| Stepper `.stepper` | − value +. In a settings row (`.sm`) it fills the 168 control slot with 32 round buttons at each end and the value centred (15/600). In an editor sheet it fills the 196 slot with 40 round buttons and a 96 × 40 grey value box, so Sets, Reps and Weight boxes line up |
| Input `.wt input`, `.fld` | Grey fill, radius 9, 16px or larger. Decimal keypad for weights |
| Check circle `.ck`, `.pdot` | 22–24 circle. Filled teal when on |
| Rank badge `.rkn` | 24 circle (20 for rank 1 on the hero) with the rank number at 13/600, `--neu` fill; rank 1 is solid teal with `--on-acc` text. The digit is centred on its cap height (`text-box: trim-both cap alphabetic`), so it sits in the middle in every font. Only on ranked recommendation lists |
| Swap chip `.swb` | Teal-tint pill, 13 / 600 teal text, "⇄ Swap for …". Sits under an exercise name that strains a sore area; today only, with an "Undo swap" link afterwards |
| Warning line `.sorex` | 13 px coral text with ⚠ under an exercise name ("Loads your elbow"). Never a full coral row |
| Status line `.dstat` | One 15 px sentence above the recommendations when a day rule applies (early morning, late evening, comeback, easy day). No card, no icon. The hero's reason never repeats it: the same sentence is said once on a page |
| Sore badge `.srd` | 10 px coral dot with a 2 px card-coloured ring at the top-right of a calendar day |

### Molecules

| Molecule | Made of |
|---|---|
| List row `.r` | Title + optional subtitle + optional tags + chevron. A chevron means it opens another page; nothing else gets one |
| Settings row | Label and optional subtitle on the left, one control in the control slot on the right (section 4b) |
| Exercise row `.xr` | A three-column grid (see section 4) |
| Weight entry `.wt` | Input + unit + total hint. Tapping it reveals the Per hand / Total switch and the per-set link |
| Call to action `.cta` | Round intent icon + title + one-sentence subtitle + chevron, optional × (section 4ab.2) |
| Stat tile `.tile` | Big number + small label |
| Week strip `.wk` | Seven day circles with letters |
| Tag row `.tg` | Difficulty + minutes + up to two tags (all tags on the workout page). The difficulty is the level the workout opens at for this person (a level they chose, or the plan's easier level), on the hero, ranked rows, menus and the suggestion sheet, so opening a workout never changes its tag |

### Organisms

| Organism | Notes |
|---|---|
| Grouped list `.grp` | White card of rows separated by hairlines |
| Hero card `.hero` | Today's suggestion or the done state. One per page, always first |
| Bottom action bar `.bar` | Start or Finish. Replaces the tab bar on workout pages |
| Tab bar `.tabs` | Floating glass pill (iOS 26 style): 10 from each side, sitting low just above the home indicator, about 64 tall, 26 px outline icons on a 24 grid with 12/500 labels in `--ink`, tabs share the width equally. A full-width layer covering only the bar's own height (never above it) softly blurs and slightly darkens content underneath and to its sides, fading out at the bar's top edge, translucent blurred background with a thin light edge and soft shadow. Five tabs, icon over label; the current tab turns accent and sits on an `--acc-1` capsule. Falls back to a solid background where blur is not supported. Hidden during a live workout |
| Bottom sheet `.panel` | Details, editors, questions. Grab handle and a close button |
| Confirm sheet `.confirm` | Title, one sentence, a destructive button and a cancel button |
| Timer | Mini bar by default above the action bar; expands to full screen on request |
| Chart card `.chart` | One chart, a caption line for tap details, no legend for a single series |

### Templates

1. **List page:** large title → optional subtitle → sections of grouped lists. Used for the home, menu, Library, Account and History pages.
2. **Workout page:** eyebrow path → title → tag row → subtitle → warm-up → Simpler version switch → exercises → after → notes. A bottom action bar.
3. **Dashboard page:** title → range control → one line saying the period ("Since Fri, Nov 13.") → stat tiles → chart cards → list. Used for Progress. Each tile label says exactly what is counted: Workouts (in the period), This week's plan ("5 of 7", or This week without a goal) and Days you trained. No averages, which read as targets. The mix section is called "Workouts by type".
4. **Sheet:** handle → title and subtitle → content → buttons pinned at the bottom.

## 4. The exercise row grid

Every exercise row is the same grid, so everything lines up down the page:

```
| 22px number | content (fills)                | meta (auto)        |
|  1          | Incline Dumbbell Press         | [▶] [4×8 ✎]        |
|             | Last: 24 kg per hand · 48 kg   |                    |
```

- **Column 1** holds the number. For superset members it is empty and carries a 2px bracket line, so the group reads as one block.
- **Column 2** holds the name, which may wrap. The weight entry or "Last:" line spans columns 2–3 below it.
- **Column 3** holds the timer button (only if the exercise is timed) and then the sets and reps box. The box is always the right-most item.
- **Back-to-back header:** a 22 round badge with the number, "Back to back" with the rounds detail under it, and the rounds on the right, lined up with the sets and reps text. The word "Superset" is not used (see 4k).
- **Mark set done.** During a workout, each back-to-back set has a teal text button under its name, "Mark set done". Tapping it dims that set's rows, changes the button to "Done. Tap to undo" and scrolls to the next set that is not done. It is a convenience only: it logs nothing and changes no target. A switch, "Mark sets done" in Preferences (on by default), removes the buttons.
- **Reps and weight are labelled.** A weighted exercise box shows the reps with the word "reps" on the first line ("8 reps/side", "10 reps") and the weight on the second line, so the two are never mixed up. Times and distances ("30s", "225m") stay as they are.
- **Numbers** in column 1 are centred in the column and share the first-line baseline with the name.
- **Add exercise** is the last row of the grid: a + icon centred in column 1, "Add exercise" on the name line in accent, and the hairline above it starts at the name column like every other exercise hairline.

### Selection rules

- **No auto-advance.** Tapping an option only selects it. The person moves on with Next, so they can change their mind.
- **Single choice:** tapping another option moves the selection.
- **Multiple choice** is labelled "Choose all that apply". A "None" option clears the others, and picking any other option clears "None".
- **Equipment** is multiple choice (a gym and dumbbells at home). The widest set decides which workouts are suggested: gym, then dumbbells, then no equipment.
- **Limited multiple choice** is labelled "Choose up to two" (the goal question). A third pick drops the oldest pick. The first pick leads: it is the main goal and the second is the second goal.
- **Next stays disabled** (35% opacity) until there is an answer, but it keeps its full size and position.

## 4b. Control slot (settings and editor rows)

Every row that holds a control uses one template, so controls line up down the page and across pages:

```
| label (fills, wraps)            | control slot (fixed) |
| Weight unit                     | [  kg  |  lb  ]      |
| Level picker on workouts        |          (switch)    |
| Warm-up length                  | (−)   10 min   (+)   |
```

- **Slot width:** 168 in settings rows (`--slot`), 196 in editor sheets (`--slot-lg`). Two-option segmented controls and steppers fill the slot exactly; segments split it equally.
- **Switch** sits at the right edge of the slot. Never use Off/On segments.
- **Three or more options** (Never / Default / Always) do not fit the slot: the control goes under the label and spans the full row width, segments still equal.
- **Value boxes** in an editor are all the same size (96 × 40) whether they show a number or an input.
- The label column takes whatever is left and may wrap; the control never shrinks.
- **Row types and touch:** three kinds of row, and only the first two react to a tap as a whole.
  - *Navigation row* (`a.r`, chevron): the whole row highlights grey on press and opens a page.
  - *Action row* (`button.r.act` / `.rd`): the whole row highlights and does its action.
  - *Settings row* (`div.r` holding a switch, segmented control or stepper): the row itself is inert. No press highlight, no pointer, no text selection; only the control responds.
- **Text selection** is off across the app (it is an app, not a page). Only text fields and your own notes can be selected or copied.
- **Grouped lists:** related rows live in one `.grp` card separated by hairlines. Don't stack a separate card per row (for example, the "Add to your plan" sections are one card of expandable rows).
- **Dates** read as "Thu, Oct 22"; only "today" and "yesterday" are lowercase mid-sentence.
- **Sets and reps text** never wraps inside its box (`25s/side`); the exercise name wraps instead. Every value box on a page is one size (124 × 52, 112 wide under 360 screens), whether it holds one line ("3×8") or two ("3×8" over "Try ~14 kg"). Text is centred and 15/400 on both lines, the pencil sits 10 from the right edge, and the back-to-back rounds use the same column width. Different content never changes a box's size.
- **Weights that differ by set** never run past the box. The row shows one value: the heaviest set as "Top 130 kg" (the same single-number rule as 4q). When every set has the same weight it shows that weight ("100 kg"). The full list ("100/110/120/130 kg") is in the sets, reps and weight sheet that opens on a tap, one stepper per set, and in the button's spoken label. Nothing in a value box is allowed to be wider than the box; the regression run measures it at 320, 360, 390 and 430 in kg and lb. If a line would still run past the box (a very large weight, or a wider system font), its letter spacing tightens in 0.2 px steps, at most 0.6 px; the text size never changes.
- **Play before the workout starts.** The play button on a timed exercise or the warm-up works as the Start button does when no workout is running: it opens the confirm dialog "Start this workout?" (body names the timer that follows, buttons "Start workout" and "Cancel", the main button in the accent colour because nothing is lost). Confirm starts the workout and then the timer; Cancel changes nothing. If a different workout is in progress the title is "Start this workout instead?" and the body says it will end without saving. While the workout is running, play starts the timer straight away.

## 4c. Bottom layers (dock and floating bars)

Only one **dock** is on screen at a time: the tab bar on top-level pages, or the bottom action bar (Start / Finish) on workout pages. Everything else that floats at the bottom stacks above whichever dock is showing.

- **Measured, not guessed.** The app measures the visible dock's height into `--dock` on every page change and resize. Floating bars sit at `bottom: calc(var(--dock) + 8px)`. Never position a floating bar with a fixed pixel offset from the screen bottom.
- **Order from the bottom up:** dock → mini timer → toasts. 8 px gap between each layer. Floating bars never cover a dock's buttons.
- **Width:** floating bars use the same side inset as the content (12–20 px) and the radius of their dock family (16 for the mini timer).
- **Toast position:** centred on the content column (the screen minus `--rail`), and while the mini timer shows (`body.tmon`) it sits 8 px above the timer, which is 65 tall (`--tmh`).
- **Content clearance:** when a floating bar is showing, the page gets extra bottom padding so the last row can scroll clear of it.
- **Text in bars** follows the units rule: seconds are written `30s`, never "sec".

## 4d. Day records (editing any day)

- Every fact about a day (workouts, soreness, rest day) can be viewed and edited from that day's sheet in the Calendar. The 7-day row on the Workouts page opens the same sheet.
- Editing a day changes that day only. It never deletes or rewrites other days.
- Soreness applies to the day it is recorded only. Nothing carries forward silently.
- **Soreness has a severity for each area, set on the chip.** The sheet lists areas in groups (Head and neck, Back and chest, Shoulders and arms, Hips and legs, Ankles and feet); "More specific areas" adds left and right sides, foot, hand and similar. Tapping an area cycles Mild, Moderate, Strong and back to off; the chip shows three dots and the level name. There is no separate severity section, so the sheet never grows as areas are added, and a one-line note under the chips explains the taps. A chip keeps one width at every level: the level label takes the width of the longest level, "Moderate", so tapping never moves the chips around it. Each area is saved with its own level, so one can be mild and another moderate.
- **Next-day check-in.** If yesterday was sore and today has no record, Workouts opens with a "Check-in" group: a status row ("Yesterday: elbow sore. How is it today?") and three action rows: Better now (records today as not sore), Still sore (copies yesterday to today) and Different, update it (opens the sore sheet, prefilled). Until it is answered, yesterday's areas still apply for today only. On the day after that, nothing applies.
- When soreness is recorded for today, the status row reads "Sore today: …" and says the next day will ask how it feels.
- The plan's "Next" never names a workout that today's soreness rules out.
- Past days can get a workout added after the fact ("Add a workout to this day"). It opens straight into edit mode to set reps and weights.
- Future days only allow marking a rest day.
- **Rest-day limits.** A rest day cannot sit next to another rest day, and no 7-day stretch holds more than three. A day that breaks either rule is a non-workout day: its sheet shows the reason in place of "Mark as rest day" and only "Add a workout" remains. Home does not offer "Mark today as rest" on such a day.
- A marked rest day shows a check in the 7-day row, on `--rest`, the same as a workout day shows its check.
- Deleting from a log (for example a soreness period) asks first (4o) and only removes that one fact, never neighbouring days.

## 4e. Suggested numbers and extra sessions

- **Suggested weights always say where they come from.** From your own history: "Try 22 kg ↑" with "Last time · date: 3×8 at 20 kg" in the editor. For an exercise you have never logged: "Try ~55 kg", with a "~" and the source ("Estimated from your Back Squat (60 kg)"). Never show a number without its basis.
- Estimates only use an exercise with the same equipment type (barbell, dumbbell, kettlebell, machine), and are rounded to that exercise's weight step.
- **More than one session a day is normal.** The "Done for today" card lists today's sessions under the title. "Add another workout today" is the last row of that card.
- **Expanding card (pattern).** A follow-up action on a card expands that same card instead of adding a new section below it. The light extras live inside that row's open list as ranks 1 and 2 (Light stretching or the Mobility finisher, then Easy walk or ride), so the done card stays short until someone asks for more. The three suggested workouts follow as 3 to 5, each with its own reason; there is no separate reason line for the list. It uses the add-row look shared with "Add exercise": an accent + on the left (22 column, no circle) and the label in accent 17/400. Tapping it rotates the + 45° into × and changes the label to "Another workout today", same colour and weight, so both states look like one control.
    - **What changes inside the card:** the "Only if you feel like it" rows are replaced by the open list. Each ranked row carries its own reason; no separate reason line is shown.
    - **Motion:** height animates with grid rows (0fr to 1fr, 420 ms, cubic-bezier(.32,.72,0,1)). The picks fade and rise in, 60 ms apart. If the opened card ends under the tab bar, the page scrolls it into view.
    - **Closing:** tapping × reverses the whole animation.
    - **Implementation:** the toggle never re-renders the page. Collapsed parts are `inert`, the state is kept across reloads for the day, and with reduced motion the change is instant.
    - Once today is done, the page shows no suggestions for tomorrow; they appear tomorrow.

## 4f. Screen sizes (phone, iPad, desktop)

One layout, three widths. Content stays a single reading column; only the column width, navigation and sheets change.

| Width | Column (`--cw`) | Navigation | Sheets |
|---|---|---|---|
| under 700px (phone, iPhone landscape) | 528px max | Floating tab bar at the bottom | Bottom sheet with grab handle |
| 700–1023px (iPad portrait, small windows) | 640px | Floating tab bar at the bottom | Centred dialog, 560px wide, no grab handle (needs 560px of height) |
| 1024px and up (iPad landscape, laptops, monitors) | 680px (720px from 1440px) | Left sidebar (`--rail` 248px, 272px from 1440px) with the app name on top | Centred dialog |

- Every fixed element (bottom bar, timer, page-transition layer) starts at `--rail`, never at 0.
- The sidebar stays visible on every page. During a live workout its other items are dimmed and cannot be tapped, matching the phone, where the tab bar hides.
- The sidebar is not a bottom layer: `setDock` ignores it.
- Charts draw at the column width (`chW()`), so text inside them stays 13px (times the text size) at every width. The first and last date under a bar chart are aligned to the chart's edges so they are never cut off. Never scale a fixed-size SVG chart up.
- With a mouse, tappable rows get a hover background; focus shows a 2px accent outline.
- Test every change at 320, 390, 820 (iPad), 1180 (iPad landscape) and 1440, in light and dark.

## 4g. Settings, body records and end-of-workout questions

- **Settings page.** Settings is a list of categories (General, Workouts, Progression, Body and health, Reminders in the store app only, Suggestions), each row with a neutral icon tile, a title and a one-line summary of the current state. A category opens its own page (`#settings-general` and so on) holding its controls; the list itself holds no controls. This follows the Settings apps of iOS, Windows, GitHub and Claude. Every configuration lives in one of these categories. Account holds a profile card with the chosen icon (or initials, or a person icon), then grouped sections in this order: Activity, Preferences (your answers, Settings), Help (with Send feedback), Data and about. Data and about holds two rows that open their own pages: **Data and privacy** (Sync when sign-in is offered (4t), Back up my data, Restore from a backup, sample history, Privacy and safety, then "Delete all my data" alone in the last group with a note saying it cannot be undone) and **About** (Version, Send feedback, and the credits for the exercise illustrations). On Account the rows are one line: an outline icon, the title, the current value on the right in grey when there is one (the history count, the latest weight, the appearance, Synced, Backed up or No backup) and a chevron (4y). On Settings the rows keep a one-line summary under the title. The separator starts after the icon. A new option goes into one of these groups, using the control slot rules in 4b.
- **Recorded vs shown.** The app always records workout duration. Whether it is shown during a workout is a setting (Workout clock, on by default; turning it off is kept). When off, the live pill reads "Workout live"; when on, "Workout · 12:34". History always shows the duration.
- **Finish question.** "How hard was it?" is a dialog opened by Finish workout, not a section on the page. Each answer is a full-width row that saves immediately; "Save without answering" is the escape. Closing the dialog returns to the workout without saving.
- **Body records.** One entry per date (weight and height, both optional), stored in kg and cm, shown in the chosen unit (lb uses ft/in). The weight always follows the weight unit and the height follows "Height in"; choosing cm for height never changes how a weight in lb is read. Stored data from before body records existed has none, and saving the first one works. A segmented control "Height in" (ft and in, cm) always sits above the height field and switches it between two fields (ft, in) and one (cm). It starts at ft and in with lb and at cm with kg, and the choice is kept. The unit chosen in About you applies at once, so the weight field below it uses it. Body fat and waist are no longer asked for or shown; values already saved are kept in the data. Same editing rules as day records (4d): tap an entry to edit or delete it, newest change wins in sync.
- **Weekly check-in.** A "Weekly check-in" group on Workouts, at most once a week, only when the setting is on: one action row (Log your weight) and one dismiss row (Not this week). The setting is offered at onboarding and in Settings and on the Body page.
- **First run.** A phone with no saved data (onboarding not done, no answers, no plan, no history) opens the first questions by itself on first launch, whichever page the app opens on. They are **full screen**, not a sheet: a title and progress bar at the top, the options in a scrolling area, and Back and Next fixed at the bottom, so nothing is ever cut off, on any phone size. There is no close button, no Skip, and Escape, a tap outside and a pull down do nothing: they are answered once, then the app opens on the page that was opened. They are never shown again. Anyone with history, a plan, answers or onboarding done, including someone who restored a backup that holds any of these, is never asked. Later changes are made one answer at a time in Account, Preferences (a list of every answer; tapping one opens a sheet with that question and Save). Deleting all data starts the first questions again.
- **Account header.** One tappable row at the top of Account (chevron, the profile icon on the left, never a photo): the first name as the title ("Your profile" when there is none), and one line below with age and gender ("33 years · Woman", or "Add your name and details"). It opens Preferences, where every answer including name and gender is changed. Account has no separate name field.
- **First name.** Optional. One text field: "Name" in the About you question (and in Account, Preferences, About you); the question's subtext says it stays on this phone. It is saved when the field is left, Next is pressed or Save is pressed, trimmed, at most 24 characters, and kept in state as `name`. It is part of a backup; older backups have no name and restore unchanged. It is never sent anywhere. It is used in two places only: the Account header (in place of "Not signed in") and the backup file name, `workout-backup-<name>-<date>.json`, where letters and numbers are kept, anything else becomes a dash and an empty name is left out. No greetings. Delete all my data removes it.
- **Profile icon.** The first question is "Choose your icon": twelve line icons of plain objects and animals (cat, dog, fish, car, sailboat, bicycle, rocket, tree, mountain, sun, top hat, shoe), in a four-column grid of round `--neu` buttons; the chosen one is teal on `--acc-1` with a 2 px teal ring. Nothing about age or gender is drawn. Next is enabled without a pick. It is stored as `ans.av`, shown in a 56 circle on the Account header and an 88 circle at the top of Preferences, and changed from Preferences (tap the circle or "Change icon"). Without one, initials, then a person icon, are shown. Older data has none.
- **Preferences layout.** Like the account pages of iOS and Windows: a centred header (88 icon, the name in Title 2, age and gender in 15 grey, then a "Change icon" link), then grouped sections. About you: Name, Age, Gender and Weights as single-line rows with the value on the right. Goals and week: Goals (the answer as a subtitle), Days a week and Time per workout (values). Training: Activity level, Equipment. Health: Careful with, Health conditions, Menopause when it applies. One note at the end says a change applies from today. Every row opens the sheet for that answer.
- **Scrolling is for content.** On touch screens the page's scroll indicator is hidden, so it never runs down behind the bottom bar or the tab bar. In About you, the name and age fields are drawn on the page colour so they read as fields, and the gender control has an outline so its track shows.
- **Onboarding extras.** Optional steps say "Optional" above the title and carry Back, Skip and Next.

## 4h. Weekly plan and suggestion actions

- **Plan model.** The plan is a set of workouts plus a weekly target ("4 a week"). Any logged workout counts toward the target. The app picks which plan workout comes next (the one done longest ago, unless today's rules say otherwise).
- **This week section.** Replaced by the goal plan in 4j; the rules below that conflict with 4j no longer apply. On Workouts, above the suggestions. Collapsed by default to its progress row, which is a button with a chevron: tap to show the plan workouts. Edit plan opens it in edit mode. Expanded it has the progress row ("2 of 4 workouts", "Next: …", one dot per target workout), then one row per plan workout with a check circle (filled when done this week) and "Last done …". The section-header link "Edit plan" switches the same section into edit mode: a target stepper, ✕ per workout, and "Add workouts" (a searchable sheet). With no plan, the section is a single action row, "Plan your week".
- **Tick colours.** A filled check circle in the This week list uses the same colour as that day in the schedule (the 7-day strip and the calendar): workout `--ok`, stretching or mobility `--acc-3` with ink text, rest `--rest` (grey). A day with only mobility counts as stretching. One meaning, one colour, everywhere. A day with only cardio (the Cardio and Intervals groups) is a teal ring with a teal tick, not a new colour (4ab.4).
- **Suggestion options.** Every suggestion (hero and ranked rows) has a ⋯ button in the trailing slot. It replaces the chevron, and the row itself still opens the workout. The hero also carries a "Why this?" link. Both open one sheet: "Why this?" reasons specific to that workout, then the actions Open workout, Swap for something else, Not today, Add or Remove from plan, and Never suggest this (destructive style).
- **Hiding.** "Not today" lasts until midnight and is listed under the suggestions with "Show again". "Never suggest" is permanent until restored from Settings → Suggestions or the How suggestions work page. Hidden workouts drop out of every suggestion list.
- **How suggestions work** is reference only: rules, options, questions and restoring hidden workouts. The plan is edited on Workouts, not there.

## 4i. Long-term use rules (from the 300-day simulation)

- **One prompt at a time.** The Workouts page shows at most one optional prompt below the suggestions: "Ready for more?" first, then "Weekly check-in". The soreness check-in is the only prompt allowed above the suggestions, because it changes them.
- **Back returns to where you were.** Going back (edge swipe, back link or browser back) restores the previous screen's scroll position, including on tab roots such as Workouts. The edge-swipe preview shows that screen at the same position. Moving forward, or switching tabs, starts the new screen at the top.
- **Coaching belongs to workouts.** An exercise sheet opened from the Library (or History) is reference only: picture, how-to cues, load hint and progress. "Make it easier" and "Too easy?" appear only when the sheet is opened from a workout. There the easier option is a real action, "Swap in this workout for <exercise>": it swaps the exercise for today, closes the sheet, and shows "Undo swap" on the row. A sheet never opens another sheet with no way back.
- **Sheets.** A search field inside a sheet uses the sheet search style (pinned to the top edge of the sheet, sheet background), never the page search style, which pins 50 px down and is see-through to the sheet. In tall sheets nothing may shrink: every section keeps its natural height and the sheet scrolls.
- **Tap targets** are at least 44 × 44, including small text links such as "Edit plan" and the swap chips. A control may look smaller (32) when padding or an invisible `::after` makes up the 44.
- **Layout audit.** Every change runs the layout audit, which visits every page and every sheet at 320 and 390 px wide, at the top, middle and end of each scroll. It checks for overlapping text, see-through pinned layers, misplaced pinned elements, squeezed groups, content hidden behind the bottom bars and small tap targets.
- **Calendar today.** See 4q for the ring. In any other month, a "Today" text button sits on the title line, right-aligned to the content edge. The title line keeps the same height whether the button shows or not, and the calendar always draws six weeks, so the card never changes size or position between months. Page actions never sit on their own line under a large title.
- **Every action gives visible feedback.** If tapping something changes nothing on the screen, as with resets or toggles whose effect shows elsewhere, confirm it with a short toast (5 s, above the bottom bars) and update the row's state. For example, "Show tips again" becomes "Tips are on".
- **Compact header title** (shown after scrolling) sits between the back button and the right-hand controls. It is centred on the screen when it fits, otherwise centred in the free space, and always truncates with "…". It never runs under the kg/lb switch. The kg/lb switch in the header uses the small size (30 px tall).
- **Segmented controls in sheets** that stand alone, outside a row, take the full width with equal segments. They never use the fixed row slot width, which squeezes the labels into each other.
- **Create where you are.** Every exercise picker ends with "+ Create a new exercise", or "+ Create “<search text>”" when you've typed something; with no matches it is the only row. It opens the new-exercise form prefilled with the search text. Saving adds the exercise to the library and returns to the picker with it already selected, then a toast confirms. Nobody needs to leave a workout to go to the Library.
- **The day changes by itself.** When the app comes back to the foreground on a new day (or is left open past midnight), it re-renders. "Today" is never stale.
- **Workouts belong to the day they started.** A workout that crosses midnight is logged on its start day. A workout left open for more than 6 hours is "stale": the session shows "Started <day>. Finish to save it on that day, or cancel it. After 12 hours it is saved automatically." Finishing saves it on the start day with no duration.
- **Auto-close at 12 hours.** A workout still open after 12 hours is saved on its start day, marked "closed automatically" in history. Workouts then opens with a status group: "<Workout> was left open, so it was saved for yesterday", with the rows Keep it and Delete it.
- **History is never trimmed** below 20,000 workouts (previously 1,500, about 4 years of daily use).
- **Dates outside this year show the year** ("Mon, 12 Jun 2025") in history, lists and check-ins.
- **Long lists page.** History shows the latest 60 days with entries, then "Show older" (120 more days each time). Rendering time must not grow with years of data. Entries are grouped **one card per month** (header "December 2026 · 8 workouts"), each row a workout with "Wed, Dec 9 · 9:26 PM" under it, so a long history stays short to scan.
- **Beginner graduation.** At the "New" level, 15 or more workouts in 6 weeks, or 20 in 12 weeks for someone steady at two or three a week, bring up "Ready for more?" (Switch to regular / Not yet; "Not yet" waits 4 weeks).
- **Persistent soreness.** If the same area is recorded sore 3 days running, the soreness status adds "If it is not getting better, check with a doctor or physio." in the coral warning style.
- **Plan "Next" follows the suggestion order.** It names the highest-ranked plan workout that fits today. If none fits, it says so.
- **Short suggestion lists.** Suggested for today shows the top pick plus 2 ("Next best"), rest-day alternatives show 3, and "Another workout today" shows 3. Everything else is under More recommendations.
- **Default weekly target** is 3, or the number of plan workouts up to 5 if that is larger.
14. **A back-to-back set moves up together.** Exercises in one set share a pair of dumbbells or a kettlebell, so a weight goes up only when more than half of the weighted exercises in that set are ready, and then the others in the set keep their reps and weight ("most of the exercises in this set are not ready for more weight"). A new exercise in a set is never suggested heavier than the heaviest weight already used in that set. The written reps are respected: an exercise written with 6 or more reps is never turned into a 3 to 5 rep power set.
15. **Steps are the next step up.** A weight goes up to the next multiple of the equipment step above the last weight, never two steps. When one step is more than 15% of the weight (2 kg on 11 kg), reps are added first, up to 3 above the usual top. A reset, a gap or an easy week lowers the weight by about 10%, never by more than about 20%, even on a large step.
16. **Reset goes to what is suggested.** In the sets, reps and weight sheet, "Reset" returns to the suggested target for today, not to the written default, and the sheet says "Suggested" when they differ.

## 4j. Goal-based weekly plan

- **The plan is a goal, not a list of workouts.** It has a main goal, an optional second goal, and per-type adjustments. The goals are Build muscle, Get lean, General fitness, Healthy and active, and Move better and sport.
- **Weekly mix.** Each goal sets a weekly count for four types: Strength (full, lower, upper), Cardio (cardio, intervals), Core (core, functional, conditioning) and Mobility. A second goal adds one session of its main type. At the New level the mix keeps its balance but is scaled to about three sessions a week (for example Healthy and active becomes 1 strength, 1 cardio, 1 mobility), so someone training two or three times a week can finish their week. The +/- adjustments are stored as offsets, so changing the goal resets them. The weekly target is the sum.
- **Daily pick.**
    1. Choose the type furthest behind its weekly count (ratio done / target). On a tie, the type with the larger count wins.
    2. Within Strength, choose the muscle group trained longest ago.
    3. Within the type (and before the muscle-group rotation), workouts that suit you first: the right level (Easy for New, Moderate or Hard for people who train regularly) and your own equipment (a gym member gets gym workouts before dumbbell-only or no-equipment versions). Workouts that load an area you said to be careful with at onboarding (knees, back, other joints) come after the ones that don't. Then favourites, then the workout done longest ago.
    - **Next best is a change.** The two alternatives under Today's pick come from other types first, then the next workout of the same type, so the short list always offers something different (a cardio day for someone who wants one).
    4. Equipment, level, hidden workouts, soreness, rest days and time of day still apply afterwards.
    - The reason line names the type and count ("No core yet this week." or "Core: 1 of 2 done this week.").
- **Starting level.** A plan for someone new, or with some exercise, starts its upper-body workout one level easier. A regular trainee's plan, with no health condition, has every workout at its written level.
- **Favourites.** The old plan list becomes "Favourite workouts". They get first pick within their type, and they are edited from the expanded This week group or a suggestion's options ("Add to favourites").
- **This week row.** It uses the standard row look at standard height: one-line subtitle with ellipsis, 8 px dots. the goal as the title, "4 of 6 · Next: Mobility" as the subtitle, one dot per weekly session in the trailing slot, and a chevron. The next item names the type, plus the workout when the name differs from the type. Expanded, it shows one row per type: check circle, type name, the workouts done, and "2 of 3" as the value. Below those is the Favourite workouts row. There are no per-type bars or extra visual elements. "Edit plan" opens the plan sheet: goal rows, second-goal chips, +/- per type and Save plan.
- **Set days.** The first questions ask how many days a week the person can work out (1 to 6). The weekly mix is scaled to that number: a larger mix is cut down in proportion, a smaller one gains sessions in its biggest types. A New starter has at most 3. Menopause or perimenopause, or post-menopause (asked only of women over 40), raises Strength to at least 2; the extra strength session replaces a mobility, then core, then cardio session, so the week still has the number of days chosen.
- **The week as days.** Expanded, This week lists one row per session as "Monday · Strength", spread over the week (2 sessions: Monday and Thursday; 3: Monday, Wednesday, Friday; and so on) with no two strength sessions in a row. The row shows the workout done, "Today", "Not done yet" for a past day or "Planned". A session counts by type, so a missed day can be done later. With more than 7 sessions the rows fall back to one per type. Today's pick prefers the type set for today when it is not yet done.
- **Limits.** The plan sheet allows at most 5 sessions of one type and 7 a week, so there is time to recover; + is disabled at either limit and a note under the steppers says so. An older saved plan above the limits is read with the largest type reduced until it fits.
- **Health answers.** The first questions also ask for health conditions (arthritis, heart condition or high blood pressure, autoimmune condition, osteoporosis, another, none) and age, and for women over 40, menopause. Any condition, or age 65 and over, caps workouts at the easier two levels and treats a Hard regular as Moderate. Arthritis counts as "other joints" and osteoporosis as back and knees in the areas to be careful with. A heart condition also leaves out intervals and conditioning and uses gentle walks. The plan screen then says to check with a doctor. All of it is optional, stored with the other answers, and absent in older data (treated as none).
- **About you question.** One question near the end of the first questions asks for first name, age, gender (Woman, Man, Other) and weights (kg, lb) as rows in one card, using the standard input row and segmented control. All are optional and Next is always enabled. An age outside 13 to 99 is not saved: while the field holds one, the Age row's subtitle reads "Use 13 to 99, or leave empty", and it goes away when the age is fixed or cleared. It replaces the separate training style, age and weights questions. Below that card, under "Measurements, optional", the same page has weight and height (the Body fields) and the weekly weight check-in switch, in the onboarding card style; a row whose fields do not fit wraps them onto a second line. There is no separate measurements step. Preferences, About you, does not show the measurements: they are edited on Body. A follow-up menopause question appears only for a woman over 40.
- **Finishing the first questions.** The last question's button reads "Start my plan". It builds the plan and opens Workouts, which already shows it; there is no starting-plan screen. The doctor note ("Check with your doctor before you start…") shows on that last question for anyone with a health condition or a gentle start.
- **Period tracking.** Opt-in, shown only when gender is Woman. Settings has a Period group: a switch, "Period dates" (a sheet with start date, optional end date and a list of logged periods, tap to delete) and the usual length (2 to 10 days, default 5, used when no end date is logged). When on, Workouts shows a "Log period dates" row, or on a period day a Period card: "Period day 2", "Gentle day today" (or "Train as usual today" once chosen), "Period ended today" and "Edit period dates". A period day trains as usual: the evidence finds cycle phase makes little difference to strength, so the calendar alone never makes a day gentle (1.8.5). Only when the person taps "Gentle day today" is that day's type "period": suggestions are limited to mobility and easy cardio, the reason reads "Period day 2. You asked for a gentle day: light mobility, stretching and easy walks.", and a rest or strong-pain day still comes first. The choice is kept for that day only. The weekly counts are unchanged.
- **Yoga and Pilates.** A menu page of five workouts: Gentle Yoga Flow, Standing Yoga, Restorative Yoga, Gentle Pilates (all counted as Mobility, so they are offered on period days) and Pilates Core (counted as Core). Each exercise has the standard two-frame figure and 4 short cues, drawn with the same figure engine as the other exercises. The figures are line drawings, not photographs.
- **Mobility finishers.** When the plan includes mobility, the "Done for today" card offers a "Mobility finisher" (10 min) after a strength day.
- **Ranked rows in goal mode** read "<Type> · 1 of 3 this week", plus "favourite" when it applies.
- **Migration.** An existing plan or onboarding answer becomes a goal automatically (Strength → Build muscle, Fitter → General fitness, Move better → Move better and sport, Healthy → Healthy and active).
- **The week shows what was done.** The expanded plan lists each finished workout on the day it was done, ticked, with its name. A finished workout fills the first open planned slot of its type. The slots still open are moved onto today and the days after it, spread out and unticked ("Today" for the first, "Planned" for the rest), so a missed day never sits in the past beside what was done that day, and a day that has not come yet is never ticked early. Today's pick uses the same rows. A logged rest day shows as a ticked "Rest" row on its day. When today is a rest day, logged or suggested, the open workouts start tomorrow and a "Rest" row ("Suggested today" when not logged) takes today.
- **Levels of steady cardio.** For a cardio workout written as minutes (a bike ride, a swim, machines), Easy is a shorter session (about two thirds of the time, half for the easiest step), and Hard keeps about the same length as intervals ("Bike intervals: 2 min hard / 2 min easy", 3 and 2 for a second step up), run with the interval timer. Walks, runs and anything with its own easier or harder version keep it. People with a heart or health condition keep the plain longer version instead of intervals.

## 4k. Simplicity: progressive disclosure, tips and plain words

- **Features appear as you use the app; nothing is locked.** There are four stages, based on logged workouts:

  | Stage | When | What shows |
  |---|---|---|
  | 0 | No workouts yet | Today's pick with "See other options" and "Sore or in pain?". No plan row, no ⋯ menus, no rank numbers. |
  | 1 | After the 1st workout | The "This week" row and the Done card. |
  | 2 | After the 3rd workout | "Next best" options, ⋯ menus, Progress charts. Before this stage, Progress shows the count tiles and a green tip saying what the charts show and how many workouts are left. |
  | 3 | 6 workouts, or 7 days since the first (at the New level: 10 workouts) | Rank numbers, "Why this?", swap chips, favourites. |

  The stages are one list in the code (`stageList`), which also feeds the tips and the What opens and when page (4ab.6). "Show everything" in Settings jumps straight to stage 3. It is on by default for people who answer "I train regularly". Soreness reporting is always available, for safety. The stage is set as `body[data-st]`, and CSS hides the rest.
- **One-time tips, not a tour.** A tip is a teal-tint note with a "Got it" link, shown once, at the moment it matters, and at most one per screen. The current tips:
  - Before the first workout starts: reps and time can be changed.
  - During the first workout: tap a number, tap a name, finish.
  - On Workouts once the week row appears: what it means.
  - When ⋯ first shows: what it does.
  - On History: the swipe gestures.
  - On Workouts, before stage 3: what opens next and when ("Progress opens after your 3rd workout … 2 more to go.", then "After 3 more workouts, or a week after your first one, the app ranks today's picks …"). Nothing is locked away without saying so. Got it hides it until the next stage. It gives way to any other tip on the screen.

  "Show tips again" in Settings resets them.
- **Plain words.**
  - "Today's pick", not "Best match".
  - "Back to back · 3 rounds", not "Superset".
  - "No strength yet this week." or "Strength: 1 of 3 done this week.", not "Strength is behind this week (0 of 2)."
  - "Favourite" is only mentioned from stage 3.
- **Kind labels.** Tags describe the workout, never the person. Use Gentle, Chair-friendly, Posture or Joint-friendly. Never use labels about age or body issues, such as "Older adults" or "Hunched back".
- **Contrast.** Secondary text (`--mute`) is #636366 in light mode, at least 4.5:1 on white, on the grey background, on grey tags and on a hovered row, so older eyes can read it. The dark value is unchanged. `personas.py` checks every text on every main page, in light and dark, against WCAG 2 (4.5:1, 3:1 for large text).

## 4l. Sheet gestures

- **Pull down to close.** Drag the handle or header, or drag anywhere when the sheet is scrolled to the top. The sheet follows the finger and the backdrop fades. Releasing past 30% of the sheet's height (at most 160 px), or with a quick flick, closes it. Otherwise it springs back.
- **Pull up to expand.** When the content is taller than the sheet, pushing up on the handle or header, or anywhere while the content is at its top, expands it to the full screen height (rubber-band resistance while dragging). Tapping the handle toggles the same. Pulling down a little from full size returns it to normal height, and pulling further closes it.
- **Scrolling still wins.** A drag inside scrolled content scrolls; it only moves the sheet when the content is at the top. Inputs, steppers, chips and switches never start a sheet drag.
- **Action buttons stay in view.** In every sheet the bottom action bar (`.sheetb`: Back and Next in the questions, Save, Cancel and the like) sticks to the bottom of the sheet while the content above it scrolls. A short fade sits above the bar, and the sheet's bottom padding moves inside the bar. The buttons are inside the screen, with no scrolling needed, at 320×568, 844×390 (phone in landscape) and every larger size. Confirm dialogs are short enough to fit as they are. regression.py checks the questions and every sheet it opens at seven sizes.
- **Nothing behind a sheet moves.** A sheet covers the tab bar and the mini timer (they are hidden while it is open). A drag that nothing inside the sheet can scroll is stopped at the sheet, and the sheet's own scrolling never passes on to the page (`overscroll-behavior: contain`), so the page behind it never scrolls into view.
- Motion uses cubic-bezier(.32,.72,0,1) over 300 ms. On tablet and desktop, sheets are centred dialogs and have no drag.

## 4m. Editing a workout without an edit mode

- The exercise list on a workout page can always be edited. There is no Edit button.
- **Swipe left** on an exercise to reveal two actions, **Swap** (accent) and **Delete** (coral), each 82 px wide. Delete opens the confirm dialog. Tapping anywhere else closes an open row.
- **Hold to drag.** The pressed row tints after 0.14 s. At 0.38 s it lifts: scale 1.02, a soft shadow, a rounded card and a light vibration. Moving the finger before then counts as a scroll or a swipe.
    - **While dragging,** the list does not re-render. The lifted row follows the finger exactly, and the other rows glide aside (220 ms ease-out) to open a gap where it will land. Each time the gap moves, the phone gives a tiny vibration.
    - **Back-to-back groups:** a row dropped between two members joins the group, and so does a row dropped right under the group header. At the end of a group, slide slightly right to join or left to leave; the row indents live.
    - **Edge scrolling:** near the top edge, or near the bottom bars, the page scrolls gradually.
    - **Dropping:** the row settles into the gap (200 ms), then the new order is saved. Dropping in the same place changes nothing.
- **"+ Add exercise"** is the last row of the list.
- **Delete asks first** (4o). After deleting, a toast says what was removed (5 s, above the bottom bars), without Undo.
- **Reset:** a changed workout shows "You changed this workout. Reset to original" under the list.
- **Not editable:** gestures are off during a live workout, at easier or harder levels, and on custom workouts, which have their own builder.
- The one-time tip "Swipe an exercise left to swap or delete it. Hold it to drag it somewhere else." explains the gestures.

## 4n. Content density (keep every page calm)

1. **One idea per row.** A row has a title, at most one line of secondary text, and an optional value on the right. Counts go in the value slot ("2×", "73"), not in sentences.
2. **Don't state the normal.** Show only exceptions. History says "No cool-down" only when it was skipped, never "Cool-down done" on every row.
3. **Long lists start short.** More than 8 rows: show the most useful 6, then "Show all … (n)" or "Show older". This applies to Progress exercises, History, the soreness log and suggestions (3).
4. **Detail is one tap away.** A list row opens a detail sheet or page; it does not carry inline links, "Before:" lists or delete buttons. Example: soreness log rows open the day sheet, which shows the workouts before and lets you edit or delete.
5. **Explanations are short.** At most a one-line note under a group. Rule lists show 3 items, and the rest sit behind "n more rules". Intros under a page title are one short line.
6. **No duplicate entry points on one page.** If a section links to a page, the page title is enough ("Soreness 2", not "Soreness log · 2 entries · see which exercises came before").
7. **New content must pass this check before it ships:** could a first-time user in their 60s scan this page in 5 seconds and know what to tap next?

## 4o. Confirm before losing or deleting anything

- **Every delete asks first.** Removing an exercise (swipe Delete, the ✕ in the builder, the ✕ on a logged workout), deleting a workout, an exercise or history: all open the same confirm dialog. The title is a question ("Remove this exercise?"), the body names the thing in one line, the main button is red and says the action ("Remove", "Delete workout"), the second says Cancel. After a confirmed delete a short toast says what was removed, with no Undo.
- **Scope.** The same dialog guards every removal of recorded facts: a body entry, the plan ("Clear plan"), soreness and a rest day in the day sheet, a library exercise, sample history and a logged workout. Each states "This cannot be undone." or, where something brings it back (Reset to original, the library, retaking the questions), says so. The toast after each confirmed delete names what was removed ("Deleted Push day", "Soreness removed").
- **Confirms that do not destroy** (for example "Add an exercise first",) use the neutral primary button, never the red one.
- **Delete all my data** resets everything personal to a new install (history, body records, goal, plan, answers, tips, settings) and says where it applies: "from this phone", or, when signed in, "from this phone, from your account and from every phone you are signed in on". Only the markers that sync needs are kept. A backup file saved earlier is not touched, and the dialog says so.
- **Unsaved work is never lost silently.** The body measurements sheet ("Discard this entry?") and the plan sheet ("Discard your changes?") follow the same rule as the builder when closed after typing. Leaving the workout builder with changes, by the back link, a tab or a swipe back, opens "Discard this workout?" (new) or "Discard your changes?" (edit) with Discard and Keep editing. Closing the New exercise sheet after typing or choosing anything, by ✕, the backdrop, Escape or dragging down, opens "Discard this exercise?". Keep editing puts back exactly what was typed.
- **Sheets that edit.** Closing the soreness sheet after tapping areas, without Save, opens "Discard your changes?" (Discard, Keep editing); Keep editing puts back what was tapped. Closing Send feedback with a message typed opens "Discard this message?".
- **No dialog when nothing changed.** Opening the builder or the sheet and leaving untouched closes straight away. A dialog that guards nothing teaches people to tap through dialogs.
- **Things that save as you go** (workout notes, sets, logged entries, settings) need no guard.

## 4p. Workout builder

- **Copy a workout.** A new, empty workout offers "Copy a workout" above "Add from library". It opens a searchable sheet of every workout grouped like the menu. Picking one fills the name ("<name> (mine)") only if no name was typed, sets the matching section, and flattens supersets into single rows. The original is never changed.
- **Fits the plan.** With a goal set, the note under Section says which plan type the workout counts as ("Counts as Strength in your weekly plan, so it can be suggested"). Your own workouts can be suggested by the plan like any other in their type.
- **Builder rows** use a fixed grid (number, name, sets, ↑, ✕) so long names wrap inside their column and the buttons never drop to a new line.

## 4q. Sizing and alignment system

One set of sizes for every page, so screens feel like one app. New CSS uses these values and nothing in between.

- **Spacing scale:** 4, 8, 12, 16, 24, 32. Page side margin 16. Text inside a group starts 16 in from the group edge, and the large title lines up with that text.
- **Vertical rhythm:** large title to a card 16, to a search field 12, to its one-line intro 4, to a section header 24. Section header: 24 above, 8 below. Between two cards with no header 24. A note under a card sits 8 below it.
- **Nothing touches.** Two separate blocks stacked on top of each other (buttons, text fields, cards, chip groups, choice rows, search fields) are never 0 apart, on a page or in a sheet. Inside a sheet: header to the first control 20; one control to the next control in the same task 12 ("Choose backup file", the paste field and "Use pasted text" are one stack); the sheet's final action 20 below the content above it. A label belongs to its own field and sits 8 above it. Rows inside one card are the only things that touch, separated by hairlines. Spacing comes from one shared rule for stacked controls, not from a margin on one particular class, so a new combination of controls is spaced without extra CSS. The regression run measures the gap between every pair of stacked blocks on every page and sheet and fails anything under 8.
- **Tap targets never overlap.** No two controls share any part of their tap area, counting the invisible padding that enlarges small buttons and links (`::after`). The ⋯ More button owns the trailing end of the large-title row on every main page: nothing else goes in that row, at any width or text size. A page-level action (such as the calendar's "Back to today") lives inside the content it acts on, never beside the title. When space runs out at the largest text size, a control wraps to its own line; it never slides under another. `tests/edge_cases.py` checks every main page at 320 px in normal and largest text with `tests/taps.js`.
- **Type:** large title 34 bold; sheet title 22 bold; row title 17; row description 15 grey; section header 13 grey with 24 above and 8 below; notes under a group 13 grey.
- **Rows:** at least 50 tall with a title only, about 64 with a description. Descriptions in summary cards (This week, Favourites) stay on one line and end in "…". Descriptions in Settings and Browse may wrap to two lines.
- **Trailing slot.** The right side of a row holds one thing: a value, a chevron, a switch, a compact stepper, or a two-option segmented control. They are centred on the row.
- **Values line up in a card.** When some rows in a card have a chevron and others don't, values in rows without one are pushed in by the chevron's width (24), so every number sits on one right-hand line. Values use tabular numbers.
- **Stack, don't squeeze.** A segmented control in a row that has a description, or with three or more options, goes under the text at full width. A description never wraps to three lines because a control is beside it.
- **Control heights:** segmented controls, steppers and chips are 32 to 36; switches 31; primary buttons 50. Values inside a stepper never wrap.
- **Icon buttons** (month arrows, "⋯", ↑, ✕) are one 32px grey circle with a 44px tap area. Arrows use the chevron icon, not text characters.
- **Section header with an action:** the link ("Edit plan") sits on the header's baseline, right aligned, 15 accent, with its tap area padded out.
- **Calendar:** the month name and arrows sit inside the calendar card, name left, arrows right. Each day is a 40px tap area. Fills are 32px circles in its middle: workout filled, stretching light fill, rest day grey fill. Today adds a 2px accent ring at the 40px edge, so there is a 2px gap in the card colour between the ring and any fill; today's number is 600, accent when there is no fill. The sore dot sits on the top right of the 32px fill. Nothing grows past 40px.
- **Optical centring.** Icons are centred by what you see, not by their box. Every glyph in a button (+, −, ✕, ↑, ⋯, ‹, ›) is an SVG with display:block, so no font or text baseline moves it; chevron arrows are nudged 1px toward the direction they point. Text in a small shape (rank badges, back-to-back numbers, calendar days) is trimmed to its cap height (`text-box: trim-both cap alphabetic`) and centred on that, which holds in every font, including San Francisco on iPhone. Disclosure chevrons and badges must be within 1px of their row or shape centre. The check measures the drawn ink in three different fonts, because a fix tuned to one font is not a fix.
- **Alignment lines.** Large title, section headers, row text, notes, legend and the calendar month all start on the same left line (32px on a phone). Values, switches, steppers and progress dots are centred on their row. Exercise rows are the exception: they align to the first line, because names can wrap.
- **Number fields and steppers.** The value and its unit ("28 kg") are centred as one group: the field grows with the number, it is never a fixed right-aligned box. Tapping the number selects all of it, so typing 140 replaces 28 straight away. Tap + or − for one step. Hold for repeats that speed up after about half a second, so a big change takes a second without typing.
- **Tab bar.** Five outline icons on a 24 grid with the same 1.8 stroke. Selected and unselected icons keep the same shape and weight; only the colour changes (accent) and a soft accent-tinted pill sits behind the selected tab. No filled or heavier "selected" icon variants. The bar is near-opaque (90% white in light, 92% #1c1c1e in dark) and unselected items are set to the text colour for each theme directly, not through light-dark(), so labels stay readable in dark mode on every phone and whatever scrolls beneath.
- **No hover colours on touch screens.** Hover backgrounds only apply where a real pointer can hover (`@media (hover:hover)`); on phones they stick after a tap and leave rows grey.
- **Cards have no gaps of their own.** A row that is a `<button>` gets no margin, so the first row of a card touches the card's top edge, with no white strip above it.
- **One value, never a range.** Sets, reps, time and distance are a single number everywhere ("3×8", "30 min", "25s each"), so editors and chips never wrap. Reps take the low end of a range (progress by adding reps); time and distance take the middle, rounded to 5 (25 m for distance). Old saved ranges are converted on load, and anything typed into an editor is converted on save. Short labels and row descriptions follow the same rule ("10 min", "30 min, easy pace"); only coaching sentences in notes may describe a range.

- **Search fields** filter on every keystroke and never wait for Enter. They turn off autocorrect, auto-capitals and spellcheck, and they update on keyup, composition end and change as well as input, because phone keyboards with word suggestions can skip the input event.

- **Descriptions say what you can't see yet.** A row description tells you why you'd pick it (what it targets, how long, how many), never a preview of the list you get by tapping it. Example: "Hips, hamstrings and calves · 4 stretches", not the stretch names. Progress rows say where you are and which way it's going: "16 kg per hand · up 2 kg since 3 Nov", or the date when there is only one entry. A description never repeats the control beside it (no "On" or "Off" next to a switch or a segmented control); it says what the setting does. Summaries on the Settings list have no control beside them, so they may say On or Off.
- **Filters are per visit.** Search text and chip filters on a tab (Library) stay while you look at an exercise and come back, and reset to All when you switch to another tab.
- **Chip rows fade on both sides.** A scrolling chip row fades over 32px on each edge that has more chips beyond it, left as well as right, and shows no fade on an edge that is at its end.
- **Chips slide into view.** Tapping a chip in a scrolling chip row scrolls the row so that chip is fully visible with a bit of the next one showing. When a page opens with a chip already selected, the row starts scrolled to it.
- **One-shot actions leave.** A row that does a one-time thing ("Show tips again") only appears while it has something to do. Tapping it does the thing, the row disappears, and a toast confirms ("Done. Tips will show again"). It comes back once there is something to undo again (a tip dismissed).
- **Every "Show more" can be undone.** A list that expands in place ("4 more rules", "Show all exercises") ends with the matching collapse row ("Show fewer rules") at the bottom of what it opened, and the spacing between items is the same before and after the fold. Paged lists ("Show older") are the exception: they only add.
- **Swipe rows are opaque.** The row that slides over a Delete layer always keeps its card background, in every state (pressed, hovered, half swiped), so the red layer never shows through the text.
- **Swipe back moves the whole page.** During an edge swipe the back link and compact title fade out with the page, so the old page's breadcrumb never lingers on the new one.
- **A suggestion is a link.** When a page suggests something else ("Want longer? Try the Mobility routine"), it is a tappable row that opens it, not a sentence in a note. Links that do stay inside a sentence never break across lines.

## 4r. Installed app, backups and privacy

The app runs in two places: as a web app added to the home screen from GitHub Pages, and as the store app (4x), which wraps the same files. Behaviour that differs is gated by isNative(). There is no storage mode for running inside Claude.

- **Installed app.** A manifest, icons and a service worker make the app installable and usable offline. Pages load network first, so a new version arrives on the next launch or when the app is shown again (Silent updates); icons, the manifest and exercise illustrations come from the saved copy. Bump VERSION in sw.js with every release.
- **Silent updates.** The service worker calls skipWaiting() on install and clients.claim() on activate, so a new version takes over at once. The app asks for an update on launch and each time it becomes visible again, because a home-screen app on iPhone resumes without reloading. When a new worker takes control the app reloads once, silently, but never while a workout is active, a sheet or dialog is open, or a text field has focus. It then waits for the next time the app is hidden and shown again, or for the workout to be saved or discarded. At most one reload per app version (the `wm-upd` key). The very first install never reloads. A workout in progress and all saved data live in localStorage and survive the reload. The Version row shows the version that is running.
- **No sync row without a server.** Sign-in and the Sync group appear only when js/config.js names a server (4w). A row that can never change is not shown.
- **Backups are files the person keeps.** "Back up my data" saves one JSON file (app, format, version, exported, state) and offers "Copy as text" as a fallback. The sheet shows only those two buttons and what the file holds in one sentence; the backup's contents are never shown on screen. "Restore from a backup" accepts the file or pasted text, states what will be replaced (or, for an older backup format, that its workouts are added and nothing is removed), and asks for confirmation (4o). A file that is not a backup gets one plain sentence explaining why.
- **Backup reminder.** Only when not signed in (a signed-in person's data is already kept in their account), after five workouts, when the last backup is 30 or more days old, as the one card on Workouts (gradCard, then bodyCard, then backupCard). "Not now" hides it for seven days.
- **Privacy and safety page.** Reached from Account and from the welcome screen. It says the app is not medical advice, where data is kept, how to back up and delete, and that health data is used only for the person's own progress and suggestions. Signed out, nothing leaves the device; signed in, a private copy is kept in the person's account (4w). PRIVACY.md leads with the wording of the published build, which has sign-in. Wording follows section 5: plain, no reassurance beyond what is true.
- **Screen stays on during a workout.** A wake lock is held while a workout is active and released when it ends or the app is hidden.
- **Version.** Shown as a value row on the About page, matching APP_VER and the service worker VERSION.
- **A reload opens Workouts.** When the page is reloaded (a silent update, pull to refresh, or the phone restoring the app) it opens on Workouts, unless a workout is in progress, which always opens its own page. A link opened directly still opens its page.
- **The first frame is a skeleton.** Until the first page is drawn, the page shows grey shapes (a title bar and two cards) and the header shows nothing. No control, unit or value is shown before the app knows it, so the kg/lb switch never flashes on a page that does not use it.
- **Send feedback.** A ⋯ button sits at the top right of the five tab pages (32 round icon button, 44 tap area). It opens a short "More" sheet: Send feedback and About only. Tips stay in Account, Help. Send feedback is also in Account, Help and on About. Its sheet has a kind (Idea, Problem, Other) as a full-width segmented control, a message field and "Open email app", which is disabled until something is typed. It opens the person's own email app with a message to `FEEDBACK_TO` (set in index.html; the address is never shown on any page or sheet), the subject "Workout Menu feedback: Idea", and the app version and phone type added at the end. The app sends nothing itself; Privacy and safety and PRIVACY.md say so.

## 4s. Progression: targets that follow what you logged

The app turns the menu into a program. Each finished workout changes what the next one prescribes, by fixed rules on the phone. Nothing is sent anywhere and nothing is estimated by a model.

1. **No questions, no nagging.** The app never requires an answer about how a workout felt, never asks for an effort rating on a set, and never reminds anyone to log reps. The one exception is the optional "How hard was it?" dialog on Finish (4g), which always offers "Save without answering". Finishing a workout logs every exercise exactly as shown (sets, reps or time, and the shown weight). Changing a number is optional and quiet. What is logged is taken as true.
2. **One value.** A target is one number ("4×9", "62.5 kg", "30s"). Rep ranges and rules exist only in the engine and never reach the screen.
3. **A small mark, not a panel.** The only change to an exercise row is a small up or down arrow after the target when it differs from last time. Same as last time shows nothing. The arrow is teal for up and grey for down. The reason goes in the exercise sheet, in one plain sentence ("Up 5 kg: all 3 sets of 10 done last time.", "Held: your knee is sore today.", "Lighter: 3 weeks since you last did this."). No praise copy, streaks or points.
4. **Held, never punished.** A different level, a swapped-in exercise, a sore area that loads the exercise, and easy, rest or easing-back days never count as a miss and never move a target up. The row shows the last target with the reason.
5. **The person has the last word.** A typed set, rep or weight is used for that session, logged, and the next target is worked out from what was logged. A typed prescription lasts for that workout only.
6. **Derived, not stored.** Targets are recomputed from the history, so editing or deleting a past workout changes the next target. The only stored settings are Progression on or off, the smallest weight jump for each kind of equipment, small plates, and a restart date for one exercise.
7. **Settings.** A Progression group in Settings holds the on or off switch, the smallest jump for barbell legs and back, barbell upper body, dumbbell (per hand), kettlebell and machine, and Small plates. Defaults are 5, 2.5, 2, 4 and 5 kg, or 10, 5, 5, 8 and 10 lb. Off keeps targets as written.
8. **Goals and gender.** Onboarding offers Build strength and muscle, Get lean and defined, Lose weight, Get fitter, Move better and Stay healthy and active (up to two). The About you question asks for gender (Woman, Man, Other), optional. It only changes which workouts are suggested first, and for a woman it allows period tracking and, over 40, the menopause question; no workout is hidden and no weight is assumed. It is changed in Account, Preferences, not in Settings, and is saved with the rest of the data (PRIVACY.md and the Privacy and safety page say so).
9. **Next time.** After Finish, one "Next time" card under the done message lists only the exercises whose target changed, each as its new target and the reason ("4×9 at 62.5 kg · Up 1 rep: all 4 sets of 8 done last time."). Nothing is listed when nothing changed. At most 8 rows, then "n more". No praise copy.
10. **Weeks and easy weeks.** A quiet one-line "Week 3 of 4" sits under the Workouts title once there is a training week behind it (a week with 2 or more strength sessions). The week after the block says "Easy week. Same exercises, lighter." and shows lighter targets (about 60% of the sets, 10% less weight, holds 25% shorter, easier cardio). Easy-week sessions are logged as such and record no progression decisions. A break of 3 weeks or more starts a new block. Block length is 4+1, 5+1 or Off in Settings; Off only offers an easy week.
11. **An easy week is offered, never forced.** A stall is judged against the target that workout gave the exercise, never the exercise's library default, so a first workout, or a session written lighter than the library, never reads as a stall. When 2 or more lifts have stalled together, or soreness was logged on 3 of the last 7 days, a card under the title asks "Take an easy week?" with the reason and two buttons, "Start an easy week" and "Not now". Not now hides it for 7 days. Accepting starts an easy week now and restarts the block after it.
12. **Weekly volume.** Hard sets per area are counted over 7 days. Below the minimum for two weeks running, sessions that cover the area are suggested a little earlier. Above the maximum, accessory targets for that area are held, with the reason in the exercise sheet. The bands are 10 to 20 sets for muscle and lean, 6 to 12 for fitness, weight loss and movement, and 4 to 10 for health. The numbers stay inside the app and are never shown.
13. **Progress per exercise.** The exercise page adds an estimated 1RM chart (Epley, from the best set of 12 reps or fewer), a "Stalled recently" row when a reset happened, and "Restart progression for this exercise", which asks first and says the history stays.

## 5. Content and voice

- **Plain, short, calm:** "Done for today", "Simpler version", "Make it easier".
- **Sentence case everywhere.** Exercise names keep their normal capitals.
- **Numbers before words:** "3×8", "30s", "10 min". Use × for sets, never x. In boxes, chips and bars seconds are "30s"; in sentences write "30 seconds". Sentences the app writes (progression reasons, the Next time card, sheet subtitles) are sentences too: "Up 5 seconds", never "Up 5 sec".
- **Never blame, never push:** "Only if you feel like it", "Stop whenever you need".
- **Every destructive action** says what will happen and whether it can be undone.
- **Session notes and health wording.** A workout may carry one short note under its tags. It says how to do the session and how to progress, in plain sentences. When a session follows a published programme the note may say "Based on the Otago programme" and nothing more. It never says it treats, prevents or cures anything, never names a disease in a title, and never cites trials. A session with hard effort says who should ask a doctor first. Safety text in the app and in PRIVACY.md is the same, word for word.
- **Beginner and new-user sessions.** A session marked for people who are not new (level 3, or flagged `nonew`) and the Full Body variants for regular users are never suggested to someone who answered "new". Interval sessions keep their bout lengths at every level; only the number of rounds changes. A substituted exercise keeps the session's own time.

## 6. Accessibility checklist

- [ ] Tap targets are at least 44×44 (row height counts).
- [ ] Text contrast meets WCAG AA on both `--bg` and `--grp`, in light and dark.
- [ ] Difficulty, status and done states carry a text label or icon as well as colour.
- [ ] Every icon-only button has an `aria-label`.
- [ ] Timers announce phases with sound and vibration, and still show on screen.
- [ ] No feature needs typing a number when a stepper will do.
- [ ] Nothing smaller than 13px (section 2).
- [ ] Works with Reduce Motion and at every Text size (Standard, Large, Larger) at 320 wide: rows wrap, never clip, nothing scrolls sideways.
- [ ] Every workout has an easier path: the Simpler version switch, a "Make it easier" swap and Easy Start sessions.

## 7. Adding something new

1. **Check the parts.** Can it be built from existing atoms and molecules? If yes, use them unchanged.
2. **Pick the template.** If it is a new page, it follows one of the four templates.
3. **Add a missing part properly.** If a new atom is needed, add it to section 3 with its spec, using only tokens from section 2.
4. **Check both widths.** Look at it at 390px and 320px, in light and dark, scrolled and not.
5. **Run the regression script** (every page, every sheet, every workout) and fix anything it reports.

## 8. Checking a change

The release gate (`tests/run_ci.py`) is the only proof that a change is safe, so it must not be able to pass by accident.

- **Personas.** `tests/personas.py` walks the app as five people: a 68-year-old beginner with arthritis and weak bones in lb; a 25-year-old who trains six days at a gym; a 47-year-old woman in perimenopause with dumbbells and a careful back; someone with a heart condition who leaves name and age empty; and someone who leaves most answers at the default with a long name. Each answers the first questions, visits every main page and Settings page at 320 (light) and 390 (dark), does today's pick and returns to Workouts. Every page is checked for what this guide rules out that a layout audit cannot see: values that leaked (undefined, NaN), "sec", ranges in values, exclamation marks, controls with no name, sideways scrolling, clipped or off-screen text, script errors and an easy week offered after a first workout. When a new kind of person is supported (a new question or answer), a persona for them is added.
- **Every summary counts.** A test script may print a running summary more than once; the gate reads the last one, and a script that stops part way fails the gate even if an earlier summary passed. New checks go before the final summary line.
- **Seeded state is really loaded.** A test that seeds stored data and then opens a page by its hash reloads the page, because a hash-only change does not restart the app.
- **A fix comes with a check that would have caught it**, run once against the previous build to see it fail.


## Added in 1.7.2

- **History months fold.** On the History page each month heading is a button with a chevron. The newest month starts open and older months start closed. Tapping a heading opens or closes that month and keeps the scroll position.
- **The large title shares the top row.** On the main pages the large title sits in the same row as the More (…) button instead of below it. The bar is clear at the top and fills in once the page scrolls. Pages whose title row has its own action (the Calendar's Today link) keep the title below the bar.
- **Marking a set done scrolls to the set.** The next set's header line ("Set 2") is placed just under the top bar, not the first exercise in it.
- **One row per day in the week list.** Workouts planned or done on the same day share one row ("Sunday · Cardio + Strength"). A day never appears twice.
- **"Why this?" says each fact once.** The type count and the favourite note are not repeated by later lines.

## 4t. Appearance (1.7.3)

- **Four choices:** Device (follows the phone, the default), Light, Dark, and By time (light from 7:00 to 19:00, dark otherwise). It is stored as `state.theme` and applied as `data-theme` on the page, so every `light-dark()` token follows it. The setting is applied before the first paint and rechecked every minute and when the app returns to the front.
- **First question.** "How should it look?" is the first onboarding question, drawn as a 2 × 2 grid of icon cards (half circle, sun, moon, clock) with a one-line description. Tapping a card changes the look at once, so the choice can be judged before moving on.
- **Editable in Account.** Account, Preferences has an Appearance row showing the current choice. It opens the same cards in a sheet; the change applies on tap and Save closes the sheet.

## 4u. Weights belong to the kind of workout (1.7.4)

- **Context.** A weight, its sets and the up, hold or down decision for an exercise are taken only from earlier workouts of the same kind (the workout's group: upper, lower, full body, core, and so on). Bench in a Core workout never sets the weight for Bench in an Upper workout. This applies on a workout page and in the Analysis page. Progress charts for one exercise show every workout by default and can be narrowed to one kind (4ab.8).
- **First time in a kind of workout.** The weight is worked out, not copied: (1) the best set of this exercise in the last 12 weeks, in other kinds of workout, gives an estimated one-rep max (weight x (1 + reps / 30)); (2) that becomes a weight for the reps this workout asks; (3) it is scaled by how this kind of workout loads the person, learned from other exercises done in both kinds (the median of lifted weight against predicted weight, kept between 0.4 and 1.15). With fewer than two such exercises, circuit kinds (core, functional, conditioning) are set at 80% of strength kinds. The note says where the number came from and asks the person to start there and adjust. If the exercise has no history anywhere, the older estimate from related exercises applies.
- No stored data changes: the kind is read from each logged workout, so older history works as before.

## 4v. Analysis page (1.7.4)

- After a workout, the Workouts page no longer lists "Next time" inline. A single row, "Analysis", says how many exercises change next time and opens the page of the same name.
- The Analysis page lists, for each workout done today, the exercises whose sets, reps or weight change next time and why.
- The week list after a workout starts the open sessions tomorrow, so today is never listed twice.
- On Sunday, once today has a workout or a rest day, the sessions still open are not listed: no day is left this week, and the new week starts on Monday.
- On Progress, the note under the range control has 10 px above it and 12 px below.

## 4w. Sign-in and sync (1.8.0)

People who use the app on more than one phone, or who change phones, sign in so their data follows them. Signing in is optional; without it the app works exactly as before.

1. **Off unless configured.** `SUPA_URL` and `SUPA_KEY` in `js/config.js` name a Supabase project (STORE.md). Both empty: no sign-in row, no Sync group, and the privacy page says nothing is sent to a server.
2. **Email and a code, no password.** "Sign in to sync" opens a sheet: Email, then "Send code"; then "Code from the email" and "Sign in", with "Use another email". Send code and Sign in stay disabled until the field holds an email or a 6 to 10 digit code. A failure is one plain sentence in the sheet (wrong code, too many codes, no connection). The code field uses `autocomplete="one-time-code"` so phones offer the code from the email.
3. **Where it is offered.** As the second row of Account's profile card, an action row with an accent + ("Sign in to sync", like "Add account" in other apps); when signed in that row shows the email and the sync line and opens Data and privacy. As "Already use the app? Sign in" under the first question, so a new phone can fetch the data instead of answering again. Opened from the first questions, the sheet has no close button but a "Back to the questions" button; after signing in, the questions close if the account already holds answers, and start again if it does not.
4. **Data and privacy, signed in.** A Sync group first: the email with the sync line ("Synced today at 14:05", or "Not synced yet. Saved on this phone."), Sync now, Sign out. A note says the data is on this phone and in the account. "Delete my account" sits alone in the last group with a note that the data on the phone stays. Sign out and Delete my account both ask first (4o).
5. **The phone is the source of truth.** Every save writes to the phone first; the server copy follows 4 seconds after the last change (so a workout in progress does not send every tap), at once when the app is hidden or shown again, and when the connection returns. Nothing waits on the network: the page draws from the phone's data at once and is redrawn if the server brought something new, but never under a sheet, a dialog or a field being typed in.
6. **Nothing is lost when two phones change things.** The server holds one row per person with a revision number. A write names the revision it is based on; if another phone wrote first, the app fetches, merges, and writes again. The merge is the one the app always used: workouts, body records, soreness, custom workouts and exercises are joined record by record and the newest edit wins; a deletion travels as a tombstone; every other field (settings, answers, gender, appearance, text size) takes the server's value, so a new phone gets all of them, and a setting changed on two phones before either synced keeps the value from the phone that synced first. Delete all my data, signed in, clears every phone.
7. **Signing out never deletes.** A refused or expired sign-in signs out and keeps the data on the phone. Sign out keeps it on the phone and in the account. Delete my account removes the account and its copy only.
8. **Not synced:** the workout in progress (`wm-active`), the reminder settings (4x) and the sign-in itself. Synced and backed up: everything in `state`, including the text size and the appearance (4t).
9. **Also offered in About you (1.8.1).** The last first question has "Sync, optional" with a "Sign in to sync" row, so a new person can turn sync on from the very start. After signing in, a new account returns to the same question with every answer kept; an account that already has data skips the rest of the questions and opens Workouts. "Back to the questions" also returns to the question it left, not to question 1.
10. **Errors say what to do (1.8.1).** Supabase's `error_code` picks the message: an address its email sender will not mail ("Sign-in emails cannot be sent to this address yet. The app's email sender still needs to be set up"), too many codes ("Wait a minute"), sign-ups or email turned off, a bad address, an expired or wrong code ("Go back and ask for a new one"). "Check the email address and your connection" is only for a failure with no reason given.
11. **A sign-in link works too (1.8.1).** If the email holds a link instead of a code (Supabase's default templates), opening it signs the web app in: `#access_token=…` is read before the first page is drawn, removed from the address bar, and the data syncs. An expired link shows a toast and the app opens normally.

## 4x. Store app, iPhone and Android (1.8.0)

The store app is the web app wrapped with Capacitor (STORE.md): the same files, copied into `www/` by `scripts/copy-web.mjs`, with Capacitor's runtime added to the copy. `js/native.js` holds everything that only applies there; on the web `isNative()` is false and none of it shows.

1. **Reminders.** (Since 1.8.5 the schedule follows the plan: 4aa.4.) Settings, Reminders (store app only): a "Workout reminders" switch, then Days (seven segments, Monday first, each with its full day name for screen readers) and Time (a stepper in 30-minute steps; no typing). Default Monday, Wednesday and Friday at 6 pm. The summary line reads "Mon, Wed and Fri at 6:00 PM". Reminders are local notifications scheduled on the phone, one per chosen weekday, so they work without a connection and without a server. Title "Workout Menu", text "Time for your workout. Open the app to see what is suggested for today." If the phone blocks notifications, the switch turns back off and a toast says where to allow them. They are kept per phone and are neither synced nor backed up.
2. **The web app has no reminder row,** because a web page cannot schedule a notification while it is closed.
3. **Android back button.** Closes an open sheet first (never the first questions), then goes back a page, and on Workouts leaves the app.
4. **Backups** are written to a file and offered to the phone's share sheet (Files, Drive, email), because a web view cannot download files.
5. **No service worker** in the store app; it is updated through the store. The version shown on About is the same `APP_VER`.

## 4y. Account and the pages under it (1.8.2)

Account and every page reached from it look like a phone's settings, so they read as one place.

1. **Account.** The large title, then a profile card (the profile icon in a circle, the name and "age · gender", a chevron to Preferences) with the sync row under it. Then the sections Activity, Preferences, Help, Data and about. Each row is one line: an outline icon in the ink colour (no tile), the title, the value on the right in grey when there is one, a chevron. The version sits under the last card in grey ("Workout Menu 1.8.2").
2. **Pages under Account** (any depth: Body, Preferences, Settings and its categories, Data and privacy, Privacy and safety, About, History, Tips): a round 44 back button on the left of the top bar (white, soft shadow, a chevron; its accessible name is "Back to …") and the page title centred in the top bar from the start. The large title is not shown; it stays in the page for screen readers. Other pages keep the text back link and the large title.
3. **Action rows that add something** (Add measurements, Sign in to sync) show an accent + in the icon slot and the title in the accent colour, with no chevron.
4. **Controls belong on the page they change.** Body shows its weight unit as a kg and lb switch in a Settings card with the weekly check-in, not in the top bar.
5. **Sheets opened from these pages** have a round close button on the left, the title centred, and white cards on the grey sheet. They expand to full height when pushed up and return or close when pulled down (4l).

## 4z. During a workout, sharing and calls to action (1.8.3)

1. **Superset rounds.** A back-to-back group shows its rounds as a button ("3 rounds" and a pencil). It opens a Rounds sheet with a stepper (1 to 8) and Save. The change is a change to the workout, like a swap or a reorder: "Reset to original" undoes it. Anything else on the group line (such as "2 min rest") moves under the group's title, so the button holds only the rounds. Each exercise in the group gets that many sets.
2. **Swap or remove during a workout, for today only.** Swipe an exercise left for Swap and Remove (hold to reorder is off during a workout). The exercise sheet offers the same as "Swap for today" and "Remove for today", for people who do not swipe. A swap shows "Swapped in for today" with Undo swap. A removed exercise leaves the list; a note under it reads "Removed for today: Name Put back". The last exercise cannot be removed. The workout itself does not change; the saved entry records the swap and the removal, and a removed exercise is not counted as done.
3. **Share workout.** Every workout page, when no workout is running, has a Share workout row. It makes a link holding the workout's name, its exercises with sets and reps (a superset's rounds become sets, "3x10"), and any exercises the person made for it, never anything about the person. The phone's share sheet sends it; without one the link is copied ("Link copied. Paste it in a message."), and if that is refused the link is shown to copy by hand. Opening a link shows "Add this workout?" with the exercises; Add workout saves it as the person's own workout and opens it. The same name gets " (2)". A link that cannot be read says so in plain words. Links are read strictly: known fields only, limited sizes, text shown as text. On a new phone the offer waits until the first questions are done. (Since 1.8.6 the row carries the phone's share icon and links open in the app: 4z.7.)
4. **Clock and level picker are on by default.** The workout clock and the level picker show unless the person turned them off. At Larger text the level picker takes its own line and its labels use 13px × the text scale, so "Moderate" fits at 320 wide with every system font.
5. **Sore or in pain is a call to action.** It follows the call-to-action rules in 4ab.2 (safety intent).
6. **Icons fit their row.** Appearance has a sun, Settings has sliders, General (in Settings) has a cog, Tips has a light bulb, How to choose a workout has a dumbbell, Suggestions has the info circle and Privacy and safety has a shield. No two rows on one page share an icon.
7. **A shared link opens in the app (1.8.6).** The Share workout row is an accent action row with the phone's own share icon in the icon slot: three linked dots on Android, a box with an up arrow elsewhere. A link opens where the phone sends it, and the browser and the app on the home screen keep separate data, so the link is steered to the app wherever the phone allows it: the manifest asks an installed web app on Android to handle links to it and to reuse its open window (`handle_links`, `launch_handler`, read through `launchQueue`), and the Android store app claims the same links (App Links, STORE.md). iPhone always opens a link in Safari. So when the offer opens in a browser tab, a note under it says the browser keeps its data apart from the home-screen app, and Copy link sits under Add workout. Library has "Add a shared workout", a sheet with one field where a pasted link (or a message holding one) shows the same offer. A paste with no readable workout gets the same plain sentence as a broken link.
## 4aa. Data safety, rest and the moderate additions (1.8.5)

1. **The timer while the phone is locked (store app).** When the app goes to the background with a timer running, every coming step is scheduled as a notification, in order: "Go: set 2 of 3.", "Rest 15s. Next: set 2 of 3.", "Done. 3 sets complete." (a rest countdown: "Rest over. Next: …"). They are cancelled when the app comes back, so nothing doubles up on screen. The timer itself counts each step from the end of the one before, so it is right after the phone was locked, and steps that ended while away pass without a sound. Notification permission is asked once, when the first timer starts. Haptics go through the phone's own engine in the store app (iPhone included); the web keeps `navigator.vibrate`.
2. **Saves the phone refuses.** When storage is full, a save that fails shows a toast once a minute: "This phone has no room left for the app, so recent changes are not saved. Save a backup now." with a Back up button that opens the backup sheet. A toast may carry one action button instead of Undo; it then stays 10 seconds. Sync never sends a copy the account cannot hold; the Data page then says so.
3. **Plate calculator.** The weight sheet of a barbell exercise (logged as a total) shows the plates for each side of a 20 kg (45 lb) bar under the weight, updated as it changes: "Each side of a 20 kg bar: 25 + 15 kg". Plates are 25, 20, 15, 10, 5, 2.5 and 1.25 kg, or 45, 35, 25, 10, 5 and 2.5 lb. A weight the plates cannot make says what is left. Shown, never stored.
4. **Reminders follow the plan.** One notification on each chosen day for the next 4 weeks, rebuilt at each launch, after a sync and whenever the app goes to the background. In the coming week it names the next workout: "Next in your plan: Upper Body. Open the app to start." None is sent today once today is trained, and none for the rest of a week whose target is done. Never "you missed".
5. **Rest after a set.** Marking a set done starts a rest countdown in the small timer bar ("Next: …"), which closes itself 5 seconds after it ends. Settings, Workouts: "Rest after a set" (on by default) and "Rest between sets" (15 s steps, default 1:30). The full timer's Rest buttons change the same setting. It does not start while a timed exercise's timer runs. Per-set ticks on single exercises (EPIC-8, STORY-20) call the same `restAfterSet`.
6. **Export sets as a spreadsheet.** Data and privacy offers a CSV file with one row per logged set: date, workout, exercise, set, reps, time or distance as written, weight and unit as shown, per hand, cardio distance, effort and note. Sample history is left out. Cells that a spreadsheet would read as a formula are quoted. This is also the way to bring the data to another app or an AI assistant of the person's choosing; the app sends nothing itself.
7. **Warm-up sets.** The weight sheet of a loaded exercise shows a short ramp under the weight when the weight allows one: "Warm-up first: 8 × 20 · 5 × 40 · 5 × 60 · 3 × 80 kg. Not logged." Barbell: the empty bar, then 40, 60 and 80 %; dumbbells and kettlebells 50 and 75 %; machines 50 %; rounded to the weight step. Never logged, never counted as hard sets, never used by progression. Hidden when the warm-up setting is Never.
8. **Equipment.** The equipment question offers A gym, Some dumbbells at home, A kettlebell, A pull-up bar and No equipment. A workout fits when its tag allows the answers, or when every exercise in it can be done with them: a kettlebell does single-weight moves, a pull-up bar does pull-ups, chin-ups and hanging knee raises. Bands and a bench are not asked, because no exercise needs them.
9. **Balance from 65.** A plan for someone 65 or over always holds Balance and Steadiness, whatever the goal.
10. **Areas worked.** Replaced in 1.9.0 by Muscles worked (4ab.7).
11. **Monthly backup file (store app).** Data and privacy, "Monthly backup file" (on by default): once a month the full backup is written to the app's Documents folder (Files, On My iPhone, Workout Menu; Documents on Android). The two newest files are kept. Not while signed in, since the account keeps a copy. Per phone, not synced.
12. **Cardio distance.** The reps or time sheet of a cardio exercise has an optional Distance field, in km, or mi when weights are in lb, during a workout and when editing a past one. Progress lists the last distance and the pace (from the logged time in minutes) for each cardio exercise.
## 4ab. Library, calls to action, progress and stages (1.9.0)

1. **The Library is the one place to find things.** The Library tab is titled "Library" and its search reads "Search exercises and workouts". With nothing typed and the All chip on, it lists every workout section (Strength, Cardio and the rest) under "Workouts", then the exercises. A query finds workouts by name, and by the name of an exercise they hold ("Includes Face Pull"). Workouts are listed under "Workouts" (before the exercises when a workout's name matches, after them otherwise), and exercises under "Exercises · <area>". The person's own workouts show "Yours"; a hidden workout still shows, marked "Hidden from suggestions". Area chips filter exercises only, so workouts show only with the All chip. The Workouts page has no Browse section at any stage.
2. **Calls to action.** A call to action is a card that asks the person to do one thing now. It never replaces a list row, a tip or a section. Every one is built from `ctaH` and the `.cta` style; a new one adds a line to the table below.
   - **Anatomy.** A card at full content width, 24 px above it, 12 px radius, 1 px border in the intent colour at 35 %, fill the intent colour at 10 % over `--grp` (16 % on hover, 18 % pressed). Inside, the tap area is the whole card except the dismiss button: 14 px top and bottom, 16 px left and right, 14 px gap, at least 56 px tall. From left: a 36 px round icon (solid intent colour, a 20 px line icon in `--on-acc` for teal or `--grp` for coral); a title (17 px × text scale, semibold, `--ink`); a subtitle of one sentence (15 px × text scale, `--ink` at 85 %); an 8 px chevron in the intent colour. A dismissable one ends with a × button: 44 × 44 tap area, a 14 px × in `--mute`, labelled with what it does ("Not this week").
   - **Intents.** Two, one per hue (section 2): **safety** in coral (`--alt`) for pain and soreness, and **reminder** in teal (`--acc`) for everything else the person chose to be reminded of. No other colours.
   - **Behaviour.** Safety calls to action are never dismissable and show whenever they apply. A reminder is dismissable, and says for how long in its × label; dismissing never turns the feature off (that stays in Settings). At most two on a screen: one reminder (the first of the one-card order in 4r) and the safety one. They sit on Workouts below today's pick and tips, reminder first, safety last.
   - **Wording.** The title is a short question or verb phrase ("Sore or in pain?", "Log your weight"). The subtitle says what happens or what is known ("Last: 80 kg on Oct 1"). Never guilt or streak language ("You missed", "Don't break it").
   - **Contrast.** Title, subtitle and × meet 4.5:1 on the card fill in light and dark; the icon disc meets 3:1 against the card. The gate checks both intents.

   | Call to action | Intent | Tap opens | × |
   |---|---|---|---|
   | Sore or in pain? | Safety | The sore question | None |
   | Log your weight | Reminder | The weight sheet | Not this week (until the next check-in is due) |
   | Your training review | Reminder | The review on Progress | Until the next review (4ab.9) |
3. **The weekly weight check-in is a reminder call to action.** "Log your weight" with the last weight and date, or "Start tracking how it changes". It replaces the "Weekly check-in" section. Logging a weight removes it at once; × hides it until next week's check-in is due; the "Weekly weight check-in" setting still turns it off. It keeps its place in the one-card order (graduation, check-in, backup).
4. **Cardio days.** A day whose only workouts are cardio (the Cardio and Intervals groups, the same as "Cardio" on Progress) is a cardio day: in the calendar a 2 px teal ring inside the 32 px circle with the number in teal, semibold; in the 7-day row and the This week ticks a teal ring with a teal tick. The palette stays two hues, so cardio is told apart by shape (ring, not fill). A day with a workout and cardio keeps the workout fill and carries a 10 px teal ring at the bottom right (the sore dot sits top right). The legend lists Workout, Cardio, Stretching, Rest day and Sore. "This month so far" adds "Cardio days" (days with any cardio, so a day can count in Workouts and Cardio days); "Workouts" counts days with a non-cardio workout. The day sheet names the day's kinds ("Workout and cardio · 2 sessions") and so do the day buttons' labels. Old months recolour from history; nothing stored changes.
5. **Rest days weigh how hard the days were.** A light entry is one rated Easy in "How hard was it?", or not rated and done at the gentle level (1), or stretching; a day is light when all its entries are. Only demanding (not light) days count toward rest: 5 demanding days in the run of training days suggest a rest day ("A rest day is the best choice"), 6 make it come first. A run of 5 or more days with fewer than 5 demanding ones gets a recovery day instead ("6 days in a row, only 3 of them demanding. A recovery day keeps you fresh."), unless easier days are turned off. "Take it easier" after 3 days in a row also counts demanding days only. Strong pain always means rest, the rest-day limits (4d) are unchanged, and the next pick still avoids the areas trained last time. "How hard was it?" stays optional; answering Easy after a light workout is how the person tells the app.
6. **What opens and when.** Before the first workout, the unlock tip on Workouts lists every stage under "What opens as you train" (one line each, the 3rd-workout line with how many are left, and "Settings, General lists it again"), with Got it. This is the one place a tip holds a list; it is not a screen, because Start my plan opens Workouts directly (4g). After the first workout the tips go back to one sentence about the next stage. Settings, General has "What opens and when" under Show everything: a page with a row per stage (From the start, then each stage from `stageList`), each with a check and "Open" when reached, or how many workouts are left. With Show everything on it says everything is already showing. Thresholds follow the level (10 workouts at New, 6 or a week otherwise).
7. **Muscles worked.** Progress shows "Muscles worked": an anatomical front and back outline with a region for each of 18 muscles (chest; front, side and rear delts; biceps; triceps; forearms; abs; obliques; traps; lats; upper back; lower back; glutes; quads; hamstrings; adductors; calves). Every built-in exercise lists its main and helping muscles (`MUSD`); each logged set counts 1 for a main muscle and ½ for a helping one, so the shade is hard sets in the period (darker for more, the lightest worked shade at 25 %). Cardio and mobility exercises count for none. Every region has a 0.6 px `--mute` outline, so unworked muscles (`--track`) still read at 3:1 on the card. Tapping a region puts "Chest: 15 hard sets since Sun, Dec 13. Most from …" in the note under the figure, which otherwise says "Tap a muscle for details." and names the muscles not worked. The figure is an image whose text alternative lists every worked muscle with its sets, most first. The exercise sheet says "Works: Chest. Helped by: Triceps, Front delts." Add your own exercise has optional "Main muscles" chips; a custom exercise without them counts for its body area's muscles.
8. **Exercise trends compare like with like.** Each session with a weight gets an estimated one-rep max from its best set of 12 reps or fewer (weight × (1 + reps / 30)). A session is lighter when it was a deload, a swap, an easier level, a sore day or rated Easy. The change on a Progress row and on the exercise page compares the median of the last (up to) 3 sessions that were not lighter with the median of the first (up to) 3 in the range, as a percentage: "Strength up 4% over 4 weeks", "Strength down 3% over 6 weeks", "Strength the same over 2 weeks". When no reps were logged it uses the top weight ("Top weight up 9% …"); with fewer than 2 comparable sessions it says "Not enough similar sessions yet". The row still shows the last weight, and its sparkline draws only comparable sessions. On the exercise page the third tile is the change ("+4%", labelled Strength), a note says what is compared, lighter sessions are hollow points left out of the change and never marked best, and tapping a point shows the date, the workout, weight × reps for each set and "A lighter session, left out of the change." When the exercise was done in more than one kind of workout, chips (All, Upper, Full body, …) narrow the page to one kind; All is the default.
9. **The training review.** The first review comes once there are 14 days since the first workout and 6 workouts, then every 2 weeks. It is a section on Progress, "Your training review", with at most 3 findings from the last 2 weeks, chosen in this order: a workout rated Easy the last 3 times (action: Make it harder, which raises that workout's level by one and opens it, or a harder workout of the same kind when it is already at the top); muscle groups below the weekly range for the goal two weeks running (Find exercises for …, the Library filtered to that area); the exercise that moved least over comparable sessions (See …); how the weekly plan was kept over the last 2 full weeks (See this week); the exercise that moved most. Each finding is one sentence, a line saying what it is based on, and one action. When nothing applies it says "Nothing to change: keep going as you are." A note under it says it was made on this phone and when the next one comes. Nothing leaves the phone. Before the first review, Progress shows the section with when it comes (or how many workouts are left). On Workouts, from stage 2, a due review is a reminder call to action ("Your training review", "3 things from the last 2 weeks") in the one-card order after the graduation card; × hides it until the next review. What opens and when lists it after the stages.

