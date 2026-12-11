# Sign-in, sync and the store apps

This is the one-time setup for the parts of Workout Menu that need accounts outside this repository: the sync server (Supabase), Google Play and the Apple App Store. The web app on GitHub Pages keeps working without any of it.

## 1. Sync server (Supabase)

The free plan is enough for family and friends; check its current limits on supabase.com/pricing.

1. Create an account at supabase.com and a new project. Choose the region closest to the people using the app (for example Frankfurt or London for Europe). Keep the database password somewhere safe; the app never uses it.
2. **Create the table.** In the project: SQL Editor, New query, paste all of `supabase/schema.sql`, Run. It creates one table, `app_state`, with row level security so each person can read and change only their own row, and the `delete_my_account` function used by "Delete my account".
3. **Send a code instead of a link.** Authentication, Emails (Templates), "Magic Link": replace the body with a line that shows the code, for example:
   `<p>Your Workout Menu code is <strong>{{ .Token }}</strong>. It expires in one hour.</p>`
   Change the subject to "Your Workout Menu code". Do the same for "Confirm signup" so a first sign-in also gets a code.
4. **Email sending.** At the time of writing, Supabase's built-in email is limited to a few emails an hour and is meant for testing. Before you share the app, add your own SMTP server: Authentication, Emails, SMTP Settings (for example Resend, Postmark, Brevo or your email provider's SMTP).
5. **Sign-in settings.** Authentication, Sign In / Providers: Email on, "Confirm email" on. Authentication, URL Configuration: Site URL `https://ballbuster3000.github.io/Workout-Menu/`.
6. **Connect the app.** Project Settings, API (or Connect): copy the Project URL and the publishable (anon) key into `js/config.js`:
   ```js
   const SUPA_URL='https://abcdefgh.supabase.co';
   const SUPA_KEY='sb_publishable_...';
   ```
   The publishable key is meant to be public; row level security is what protects the data. Never put the `service_role` or secret key in the app.
7. Release as usual (CLAUDE.md). Sign-in then appears under Account and on the first question.

**Check it once:** sign in on two phones with the same email, log a workout on one, open the app on the other.

**Where the data is:** Table Editor, `app_state`, one row per person (`data` holds what the backup file holds). Authentication, Users lists the email addresses. Deleting a user there also deletes their row.

**Free projects pause after a week with no use.** A paused project only stops sync; the phones keep working and send their changes once it is restored (Dashboard, Restore). Daily use by anyone keeps it awake.

## 2. Store apps (Capacitor)

The store app is the same web app inside a native shell, with on-device workout reminders, the Android back button and backups through the share sheet (DESIGN.md 4u). The native projects are in `android/` and `ios/`.

Needs Node 24 or later. After any change to the web app:

```
npm install            # once
npm run android        # copies the web app to www/ and into android/
npm run ios            # the same for ios/ (on a Mac)
```

Before each store release raise `versionCode` and `versionName` in `android/app/build.gradle`, and the version and build in Xcode, as well as `APP_VER`.

### Android (Google Play)

1. **Try it first.** GitHub, Actions, "Android test build", Run workflow. When it finishes, download `workout-menu-debug-apk` from the run, copy the APK to an Android phone and open it (allow installing from your files app). Or install Android Studio, run `npm run android && npx cap open android`, and press Run with a phone plugged in.
2. **Developer account.** play.google.com/console, one-time 25 US dollars, identity check. A new personal account must run a closed test with at least 12 testers for 14 days before it can publish to everyone; family and friends can be those testers.
3. **Signing key.** In Android Studio: Build, Generate Signed App Bundle, create a new key store. Keep the key store file and its passwords safe and backed up: without them you can never update the app. Choose Play App Signing when asked.
4. **Create the app** in Play Console, then fill in: the privacy policy URL (PRIVACY.md on GitHub works: `https://github.com/BallBuster3000/Workout-Menu/blob/main/PRIVACY.md`), Data safety (health and fitness data, email address, stored on a server only when the person signs in, encrypted in transit, can be deleted in the app), Health apps declaration, content rating, target audience (adults).
5. Upload the `.aab` to Closed testing, add testers by email, and after 14 days apply for production.

### iPhone (App Store)

1. **Needs a Mac** with Xcode, and an Apple Developer Program membership (99 US dollars a year).
2. On the Mac: `npm install && npm run ios && npx cap open ios`. In Xcode, select the App target, Signing and Capabilities, choose your team. The bundle ID is `io.github.ballbuster3000.workoutmenu` (change it in `capacitor.config.json` before the first upload if you want another; it cannot change later).
3. Run on your own iPhone from Xcode to test. Then Product, Archive, Distribute App, App Store Connect.
4. In App Store Connect create the app and add testers in TestFlight; family and friends can install through TestFlight before release.
5. For review: privacy policy URL as above; App Privacy answers (Health and fitness, email address, linked to the person, not used for tracking); "Delete my account" exists under Account, Data and privacy, as Apple requires. Guideline 4.2 (minimum functionality) is the usual risk for wrapped web apps; offline use, on-device reminders and sync are the native-quality features to mention in the review notes.

### Things to check on a real phone before release

These cannot be checked in this repository's automated tests, which use a stand-in for the native layer:
- Reminders arrive at the chosen time with the app closed, after a restart of the phone, and on Android 14 or later.
- The first launch asks for notification permission only when reminders are turned on.
- Back up my data opens the share sheet and the saved file restores on another phone.
- The page sits clear of the status bar and the home indicator (safe areas) on both systems.
