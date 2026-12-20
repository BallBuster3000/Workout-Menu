/* Workout Menu: version and settings. Loaded first. */
/* Raise APP_VER and VERSION in sw.js together for every release (CLAUDE.md). */
const APP_VER='1.12.0';
/* Sign-in and sync (DESIGN.md 4w, STORE.md). Both empty: sign-in is not offered and data stays on the phone.
   SUPA_URL is the Supabase project URL; SUPA_KEY is its publishable (anon) key, which is meant to be public:
   row level security in supabase/schema.sql is what keeps each person's data to themselves. */
const SUPA_URL='https://hmxxkyaymysjthprpbju.supabase.co';
/* Sign-in providers offered on the first screen besides email, once each is set up in Supabase (STORE.md, step 10): 'google', 'azure' (Microsoft). Empty: email only. */
const SUPA_OAUTH=['google'];
const SUPA_KEY='sb_publishable_egIG2xi2pD-IqhPkXsZJrQ_bByORZyR';
