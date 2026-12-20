# Sign-in, sync and the store apps

This is the one-time setup for the parts of Workout Menu that need accounts outside this repository: the sync server (Supabase), Google Play and the Apple App Store. The web app on GitHub Pages keeps working without any of it.

## 1. Sync server (Supabase)

About 20 minutes. Works on a phone; a computer is easier for step 3 (pasting the SQL). The free plan is enough for family and friends; check its current limits on supabase.com/pricing. On a phone the dashboard's side menu is behind the menu button at the top left.

**Step 1. Organization.** Your organizations, New organization. Name: anything (for example "Workout Menu"). Type: Personal. Plan: Free. Create organization.

**Step 2. Project.** New project.
- Name: `workout-menu`.
- Database password: Generate a password, and save it in your password manager. The app never uses it, but you need it to recover the database.
- Region: the one closest to the people using the app (for example West EU (London) or Central EU (Frankfurt)).
- If the form shows security options, keep the Data API on and use the public schema.
- Create new project, then wait until the project page says it is ready (a few minutes).

**Step 3. Create the table.** Side menu, SQL Editor, New query (or +). Paste all of `supabase/schema.sql`, then Run. If it warns about a destructive operation (the `drop policy` lines, which only matter when the file is run a second time), confirm. Expected result: "Success. No rows returned". Check: Table Editor lists `app_state`, with "RLS enabled".

**Step 4. Sign-in settings.** Side menu, Authentication.
- Sign In / Providers: Email is on; "Allow new users to sign up" is on; "Confirm email" is on. Note the "Email OTP Expiration" (3600 seconds is one hour). Set "Email OTP Length" to 6, the length the email (step 6) is laid out for; the app takes 6 to 10 digits.
- URL Configuration: Site URL `https://ballbuster3000.github.io/Workout-Menu/`. Save.

**Step 5. Your own email sender.** Supabase only lets you edit the email templates (step 6) once a custom sender is set up, and its built-in sender only delivers a few emails an hour to members of your Supabase organization. A Gmail account works without owning a domain:
1. In the Google account to send from: Security, turn on 2-Step Verification, then search the account settings for "App passwords" and create one named "Supabase". Copy the 16-letter password.
2. In Supabase: Authentication, Emails, SMTP Settings, (or Templates, Set up SMTP) turn on custom SMTP. Sender email: the Gmail address. Sender name: `Workout Menu`. Host: `smtp.gmail.com`. Port: `587`. Username: the Gmail address. Password: the app password. Save.
3. Authentication, Rate Limits: emails per hour can stay at the default.
Other providers (Brevo, Resend, Postmark) work the same way with their own host and password; Resend needs a domain of your own.

**Step 6. Make the emails send a code.** Authentication, Emails, Templates (editable once step 5 is done); tap Source to edit the body. The app asks for the code from the email, so the email must show it.
- "Magic link": Subject `Your Workout Menu code: {{ .Token }}` (the code in the subject shows in the phone's notification, and Gmail and iOS offer to copy or fill it in). Body: all of `supabase/email/code.html`. Save.
- "Confirm signup" (sent the first time someone signs in): the same subject and body. Save.
The email shows only the code, not a sign-in link: a link opens the browser, which is not where the installed app keeps its data. If the one-hour expiry in step 4 changes, change "one hour" in the email to match.

**Step 7. Copy the two values the app needs.** Side menu, Project Settings.
- API Keys: copy the **publishable** key (starts `sb_publishable_`). If the page only shows legacy keys, copy the `anon` `public` key (starts `eyJ`).
- Data API (or the Connect button at the top): copy the Project URL (`https://<letters>.supabase.co`).
Never copy the **secret** key, the `service_role` key or the database password into the app or a chat: they bypass row level security.

**Step 8. Connect the app.** Put the two values in `app/js/config.js`:
```js
const SUPA_URL='https://abcdefgh.supabase.co';
const SUPA_KEY='sb_publishable_...';
```
The publishable key is meant to be public; row level security is what protects the data. Then release as usual (CLAUDE.md). Sign-in appears under Account and on the first question.

**Step 9. Check it.** On your phone: Account, Sign in to sync, your email, Send code, enter the code. Data and privacy should say "Synced today at …". In Supabase, Table Editor, `app_state` now has one row, and Authentication, Users lists your email. Then sign in on a second phone with the same email and check that your workouts appear.

**Step 10. Sign in with Google or Microsoft (optional).** The first screen shows a button for each provider named in `SUPA_OAUTH` in `app/js/config.js` (web app only). Set a provider up before naming it:
- Google: in Google Cloud Console, create an OAuth client (type Web application) with the redirect URI that Supabase shows under Authentication, Sign In / Providers, Google; paste the client ID and secret there and turn Google on.
- Microsoft: in Microsoft Entra, App registrations, register an app for personal and work accounts with the redirect URI that Supabase shows under Azure; paste the application ID and a client secret there and turn Azure on.
- Authentication, URL Configuration: add `https://ballbuster3000.github.io/Workout-Menu/` to the Redirect URLs.
- Then set `const SUPA_OAUTH=['google','azure'];`, add a sentence to `PRIVACY.md` and the in-app Privacy and safety page saying that the chosen company confirms the person's identity and gives the app their email address, and release.

**If something goes wrong.**
- No email arrives: check spam; Authentication, Logs (or Logs, Auth) shows the send error; before step 6 only your own address works.
- "That code did not work": the email shows a link instead of a code (step 5), or the code expired.
- Signed in but "Not synced yet": run step 3 again (it is safe to repeat) and check Table Editor shows `app_state`.

**Where the data is:** Table Editor, `app_state`, one row per person (`data` holds what the backup file holds). Authentication, Users lists the email addresses. Deleting a user there also deletes their row.

**Free projects pause after a week with no use.** A paused project only stops sync; the phones keep working and send their changes once it is restored (Dashboard, Restore). Daily use by anyone keeps it awake.

## 2. Store apps (Capacitor)

The store app is the same web app inside a native shell, with on-device workout reminders, the Android back button and backups through the share sheet (DESIGN.md 4x). The native projects are in `android/` and `ios/`.

Needs Node 24 or later. After any change to the web app (`app/`):

```
npm install            # once
npm run android        # copies app/ to www/ and into android/
npm run ios            # the same for ios/ (on a Mac)
```

Before each store release set the version with `python3 scripts/set_version.py X.Y.Z`. It writes `APP_VER`, `app/sw.js`, `package.json`, README, PRIVACY.md and the iOS version and build number; Android reads `APP_VER` itself (`android/app/build.gradle`, build number MAJOR×10000+MINOR×100+PATCH). The release gate fails when any of them differ. The iOS privacy manifest is `ios/App/App/PrivacyInfo.xcprivacy`: keep it in step with PRIVACY.md and the App Privacy answers. On Android, the app declares the notification and exact-alarm permissions; check reminders and the rest-end alert on an Android 14 phone before each store release.

### Android (Google Play)

1. **Try it first.** GitHub, Actions, "Android build", Run workflow with `test`. When it finishes, download `workout-menu-debug-apk` from the run, copy the APK to an Android phone and open it (allow installing from your files app). Or install Android Studio, run `npm run android && npx cap open android`, and press Run with a phone plugged in.
2. **Developer account.** play.google.com/console, one-time 25 US dollars, identity check. A new personal account must run a closed test with at least 12 testers for 14 days before it can publish to everyone; family and friends can be those testers.
3. **Signing key.** In Android Studio: Build, Generate Signed App Bundle, create a new key store. Keep the key store file and its passwords safe and backed up: without them you can never update the app. Choose Play App Signing when asked.
4. **Create the app** in Play Console, then fill in: the privacy policy URL (PRIVACY.md on GitHub works: `https://github.com/BallBuster3000/Workout-Menu/blob/main/PRIVACY.md`), Data safety (health and fitness data, email address, stored on a server only when the person signs in, encrypted in transit, can be deleted in the app), Health apps declaration, content rating, target audience (adults).
5. **Build the release from GitHub (optional, instead of Android Studio).** Settings, Environments, New environment `store-release`; add yourself under Required reviewers so every release waits for your approval. Add four environment secrets: `ANDROID_KEYSTORE_B64` (the key store file as base64: `base64 -i upload.jks | pbcopy` on a Mac), `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS` and `ANDROID_KEY_PASSWORD`. Then Actions, "Android build", Run workflow with `release`, approve it, and download `workout-menu-release-aab`. The version comes from `APP_VER`.
6. Upload the `.aab` to Closed testing, add testers by email, and after 14 days apply for production.
7. **Shared workout links open the app.** The app claims links to `https://ballbuster3000.github.io/Workout-Menu` (an App Links intent filter in `android/app/src/main/AndroidManifest.xml`). Android opens them in the app without asking only when the site names the app. Play Console, Test and release, App integrity, App signing, copy the Digital Asset Links JSON, and publish it as `.well-known/assetlinks.json` in the `BallBuster3000.github.io` repository (it must sit at the root of the domain, not under `/Workout-Menu/`). Until then the person can turn it on in the phone's Settings, Apps, Workout Menu, Open by default. Check it with `adb shell pm get-app-links io.github.ballbuster3000.workoutmenu` (it should say `verified`).

### iPhone (App Store)

1. **Needs a Mac** with Xcode, and an Apple Developer Program membership (99 US dollars a year).
2. On the Mac: `npm install && npm run ios && npx cap open ios`. In Xcode, select the App target, Signing and Capabilities, choose your team. The bundle ID is `io.github.ballbuster3000.workoutmenu` (change it in `capacitor.config.json` before the first upload if you want another; it cannot change later).
3. Run on your own iPhone from Xcode to test. Then Product, Archive, Distribute App, App Store Connect.
4. In App Store Connect create the app and add testers in TestFlight; family and friends can install through TestFlight before release.
5. For review: privacy policy URL as above; App Privacy answers (Health and fitness, email address, linked to the person, not used for tracking); "Delete my account" exists under Account, Data and privacy, as Apple requires. Guideline 4.2 (minimum functionality) is the usual risk for wrapped web apps; offline use, on-device reminders and sync are the native-quality features to mention in the review notes.

### Things to check on a real phone before release

These cannot be checked in this repository's automated tests, which use a stand-in for the native layer:
- Reminders arrive at the chosen time with the app closed, after a restart of the phone, and on Android 14 or later.
- The first launch asks for notification permission only when reminders are turned on, or when the first timer starts.
- With a timer running, lock the phone: each step (rest over, next set, done) arrives as a notification, on time on Android 14 when exact alarms are allowed, and nothing doubles up when the app is open.
- Haptics tap on timer steps and when dragging rows, on both systems.
- Back up my data opens the share sheet and the saved file restores on another phone.
- The page sits clear of the status bar and the home indicator (safe areas) on both systems.
