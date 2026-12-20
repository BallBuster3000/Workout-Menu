"""Sign-in and sync, the store app (reminders, back button, backup sharing) and text sizes.
Sync runs against a small stand-in for Supabase on port 8767 (the same endpoints and rules: one row per
person, readable only with that person's token, writes that name the revision they are based on).
The store app is a stand-in Capacitor object with the four plugins the app uses.
Needs the app served on 8765 (run_ci.py does this). Prints PASS/FAIL lines and 'cases N fails M'."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); from onb import finish_onb, skip_wc
import json, os, re, threading, http.server, urllib.parse, itertools
from playwright.sync_api import sync_playwright
os.makedirs('out', exist_ok=True)
U = 'http://localhost:8765/index.html'
SB = 'http://localhost:8767'
R = []
def res(name, ok, detail=''):
    R.append(dict(case=name, ok=bool(ok), detail=str(detail)[:300])); print(('PASS ' if ok else 'FAIL ') + name, '|', str(detail)[:300], flush=True)

# ---------- a stand-in for Supabase auth and the app_state table ----------
class DB:
    users = {}; rows = {}; at = {}; rt = {}; n = itertools.count(1); down = False; refuse_refresh = False; codes = []; writes = 0; refuse_email = False; smtp_fail = False
    @classmethod
    def reset(c):
        c.users, c.rows, c.at, c.rt, c.down, c.refuse_refresh, c.codes, c.writes, c.refuse_email, c.smtp_fail = {}, {}, {}, {}, False, False, [], 0, False, False; c.meta = {}
    @classmethod
    def session(c, uid):
        k = next(c.n); a, r = f'at-{uid}-{k}', f'rt-{uid}-{k}'; c.at[a] = uid; c.rt[r] = uid
        return dict(access_token=a, refresh_token=r, expires_in=3600, token_type='bearer', user=dict(id=uid, email=c.users[uid]))

def jsonb(v):
    # Postgres stores jsonb with object keys re-sorted (shorter first, then bytewise) and hands them back that way
    if isinstance(v, dict): return {k: jsonb(v[k]) for k in sorted(v, key=lambda k: (len(k.encode()), k.encode()))}
    if isinstance(v, list): return [jsonb(x) for x in v]
    return v

class SBH(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def cors(self):
        self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Access-Control-Allow-Headers', '*'); self.send_header('Access-Control-Allow-Methods', 'GET,POST,PATCH,DELETE,OPTIONS')
    def out(self, code, obj=None):
        body = b'' if obj is None else json.dumps(obj).encode()
        self.send_response(code); self.cors(); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self):
        self.send_response(204); self.cors(); self.end_headers()
    def body(self):
        n = int(self.headers.get('Content-Length') or 0); return json.loads(self.rfile.read(n) or b'null') if n else None
    def uid(self):
        a = (self.headers.get('Authorization') or '').replace('Bearer ', ''); return DB.at.get(a)
    def route(self, method):
        if DB.down: return self.out(503, dict(message='down'))
        if self.headers.get('apikey') != 'test-anon-key': return self.out(401, dict(message='no api key'))
        u = urllib.parse.urlparse(self.path); q = dict(urllib.parse.parse_qsl(u.query)); p = u.path; b = self.body() if method in ('POST', 'PATCH') else None
        if p == '/auth/v1/otp' and method == 'POST':
            # Supabase's built-in sender only mails members of the project's organisation
            # a custom email sender whose mail provider refuses its login (Gmail 535)
            if DB.smtp_fail: return self.out(500, dict(code=500, error_code='unexpected_failure', msg='Error sending confirmation email'))
            if DB.refuse_email: return self.out(400, dict(code=400, error_code='email_address_not_authorized', msg=f'Email address "{b["email"]}" cannot be used as it is not authorized'))
            DB.codes.append(b['email']); return self.out(200, {})
        if p == '/auth/v1/verify' and method == 'POST':
            if b.get('token') != '123456' or b.get('type') != 'email': return self.out(403, dict(code=403, error_code='otp_expired', msg='Token has expired or is invalid'))
            uid = next((k for k, v in DB.users.items() if v == b['email']), None) or f'u{len(DB.users) + 1}'
            DB.users[uid] = b['email']; return self.out(200, DB.session(uid))
        if p == '/auth/v1/token' and q.get('grant_type') == 'refresh_token':
            uid = DB.rt.pop(b.get('refresh_token'), None)
            if not uid or DB.refuse_refresh or uid not in DB.users: return self.out(400, dict(msg='Invalid Refresh Token'))
            return self.out(200, DB.session(uid))
        if p == '/auth/v1/logout': return self.out(204)
        uid = self.uid()
        if p == '/auth/v1/user' and method == 'GET':
            return self.out(200, dict(id=uid, email=DB.users[uid], user_metadata=DB.meta.get(uid, {}))) if uid in DB.users else self.out(401, dict(msg='invalid JWT'))
        if not uid or uid not in DB.users: return self.out(401, dict(message='JWT expired'))
        if p == '/rest/v1/rpc/delete_my_account':
            DB.users.pop(uid, None); DB.rows.pop(uid, None); return self.out(204)
        if p != '/rest/v1/app_state': return self.out(404, {})
        want = q.get('user_id', 'eq.' + uid)[3:]
        if want != uid: return self.out(200, [])   # row level security: other people's rows are invisible
        row = DB.rows.get(uid)
        if method == 'GET': return self.out(200, [dict(data=row['data'], rev=row['rev'])] if row else [])
        if method == 'POST':
            if b.get('user_id') != uid: return self.out(403, dict(message='row-level security'))
            if row: return self.out(409, dict(message='duplicate key'))
            DB.rows[uid] = dict(data=jsonb(b['data']), rev=b.get('rev', 1)); DB.writes += 1; return self.out(201, [DB.rows[uid]])
        if method == 'PATCH':
            if not row or str(row['rev']) != q.get('rev', '')[3:]: return self.out(200, [])
            row.update(data=jsonb(b['data']), rev=b['rev']); DB.writes += 1; return self.out(200, [row])
        return self.out(405, {})
    def do_GET(self): self.route('GET')
    def do_POST(self): self.route('POST')
    def do_PATCH(self): self.route('PATCH')

srv = http.server.ThreadingHTTPServer(('', 8767), SBH); threading.Thread(target=srv.serve_forever, daemon=True).start()
CFG_ON = "const APP_VER=%r;const SUPA_URL='http://localhost:8767';const SUPA_KEY='test-anon-key';"
CFG_OFF = "const APP_VER=%r;const SUPA_URL='';const SUPA_KEY='';"
APPV = re.search(r"const APP_VER='([^']+)'", open('../app/js/config.js').read()).group(1)

def page(b, sync=True, native=None, w=390, fs=None, fresh=True):
    # bypass_csp: the page's Content-Security-Policy names the real server, and these pages talk to the stand-in on 8767
    ctx = b.new_context(viewport={'width': w, 'height': 844}, bypass_csp=True)
    # every page here talks to the stand-in server, or to none: never to the real project named in js/config.js
    ctx.route('**/js/config.js', lambda r: r.fulfill(status=200, content_type='text/javascript', body=(CFG_ON if sync else CFG_OFF) % APPV))
    if native: ctx.add_init_script(native)
    pg = ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)[:300]))
    pg.goto(U); pg.wait_for_timeout(300)
    return pg

def go(pg, h, wait=300): pg.evaluate("h=>location.hash=h", h); pg.wait_for_timeout(wait)
def txt(pg): return pg.inner_text('#app')
def hist(pg): return pg.evaluate("state.hist.filter(e=>!e.sample).map(e=>e.ts).sort()")
def add_workout(pg, ts):
    pg.evaluate("ts=>{const sid=Object.keys(S).find(k=>!S[k].cw);state.hist=state.hist.concat([{ts,d:ymd(new Date(ts)),s:sid,w:{},done:{},eff:1}]);persist()}", ts)
def sign_in(pg, email, from_onb=False):
    pg.click('[data-signin]'); pg.wait_for_timeout(200)
    pg.fill('#siemail', email); pg.click('[data-sisend]'); pg.wait_for_timeout(400)
    pg.fill('#sicode', '123456'); pg.click('[data-siverify]'); pg.wait_for_timeout(1200)
def sync(pg):
    pg.evaluate("syncNow()"); pg.wait_for_timeout(600)
def reload(pg):
    pg.reload(); pg.wait_for_timeout(600)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])

    # ---- off by default: the build without a server says nothing about accounts ----
    pg = page(b, sync=False); finish_onb(pg); go(pg, 'account'); t = txt(pg)
    res('sync off: Account has no sign-in row', 'Sign in to sync' not in t and not pg.locator('[data-signin]').count(), t[:200])
    go(pg, 'data'); t = txt(pg)
    res('sync off: Data has no Sync group and says nothing is sent', 'Sign in' not in t and 'Nothing is sent anywhere' in t, t[:300])
    go(pg, 'privacy'); t = txt(pg)
    res('sync off: privacy says nothing is sent to a server', 'Nothing is sent to a server. There is no account' in t and 'Supabase' not in t, '')
    res('no Claude storage left in the app', not pg.evaluate("typeof onClaude!=='undefined'||typeof ref!=='undefined'") and 'Claude' not in pg.inner_text('body'), '')
    res('sync off: no script errors', not pg.errs, pg.errs); pg.context.close()

    # ---- phone A signs in with history already on it ----
    DB.reset()
    A = page(b); finish_onb(A); go(A, 'account')
    res('sync on: Account offers sign-in', 'Sign in to sync' in txt(A), txt(A)[:200])
    add_workout(A, 1781000000000); add_workout(A, 1781100000000)
    A.click('[data-signin]'); A.wait_for_timeout(200)
    res('sign-in sheet: Send code is disabled until an email is typed', A.locator('[data-sisend]').is_disabled(), '')
    A.fill('#siemail', 'not-an-email'); res('sign-in sheet: a malformed email keeps Send code disabled', A.locator('[data-sisend]').is_disabled(), '')
    A.fill('#siemail', 'Pat@Example.com'); A.click('[data-sisend]'); A.wait_for_timeout(400)
    res('sign-in: the code is asked for, for the lower-case email', DB.codes == ['pat@example.com'] and A.locator('#sicode').count() == 1, DB.codes)
    A.fill('#sicode', '999999'); A.click('[data-siverify]'); A.wait_for_timeout(500)
    res('sign-in: a wrong code is explained and nothing is signed in', ('did not work' in A.inner_text('#panel') or 'not right' in A.inner_text('#panel')) and not A.evaluate('signedIn()'), A.inner_text('#panel')[:200])
    A.fill('#sicode', '123456'); A.click('[data-siverify]'); A.wait_for_timeout(1200)
    row = DB.rows.get('u1')
    res('sign-in: phone A uploads its history', A.evaluate('signedIn()') and row and len([e for e in row['data']['hist'] if not e.get('sample')]) == 2, row and row['rev'])
    go(A, 'data'); t = txt(A)
    res('Data page: signed in shows the email, Synced, Sync now, Sign out and Delete my account', all(x in t for x in ('pat@example.com', 'Synced today', 'Sync now', 'Sign out', 'Delete my account')), t[:400])
    res('backup reminder is not shown while signed in', not A.evaluate('backupDue()'), '')
    go(A, 'privacy'); t = txt(A)
    res('sync on: privacy names the sign-in, the server and deleting the account', 'Sign-in and sync' in t and 'Supabase' in t and 'Delete my account' in t, '')
    owner = 'The person who runs the app can see it on the server and does not share it.'
    res('sync on: privacy says who can see the data on the server, in the app and in PRIVACY.md', owner in t and owner in open('../PRIVACY.md').read() and 'Only you can read' not in t and 'private to you' not in t, '')

    # ---- phone B: a new phone signs in from the first questions and gets the history ----
    B = page(b)
    t = B.inner_text('#panel')
    res('first launch with sync on opens the first screen, before question 1 (DESIGN.md 4w.12)', B.locator('#panel .onbn.wcb').count() == 1 and 'Keep your workouts on every device' in t and 'Question 1' not in t, t[:200])
    res('first screen: Continue with email and Skip for now, and no provider buttons when the config names none', B.locator('#panel [data-signin]').count() == 1 and B.locator('#panel [data-ob="1"]').inner_text() == 'Skip for now' and B.locator('#panel [data-oauth]').count() == 0, t[:200])
    res('js/config.js offers Google sign-in (set up in Supabase, STORE.md step 10)', "const SUPA_OAUTH=['google'];" in open('../app/js/config.js').read(), '')
    res('privacy says Google confirms who you are and gives the app your email, in the app and in PRIVACY.md', all('Google confirms who you are and gives the app your email address and name' in open(f).read() for f in ('../PRIVACY.md', '../app/js/views.js')), '')
    res('first screen: says to use the same sign-in on each device', 'same sign-in on each device' in t, t[-160:])
    B.click('#panel [data-ob="1"]'); B.wait_for_timeout(200)
    res('Skip for now opens question 1, which has a Back button', 'Question 1' in B.inner_text('#panel') and B.locator('#panel [data-ob="-1"]').count() == 1, B.inner_text('#panel')[:80])
    B.click('#panel [data-ob="-1"]'); B.wait_for_timeout(200)
    res('Back on question 1 returns to the first screen', B.locator('#panel .onbn.wcb').count() == 1, B.inner_text('#panel')[:80])
    B.click('#panel [data-signin]'); B.wait_for_timeout(200)
    res('sign-in from the first screen has a Back button and no close button', B.locator('[data-sionb]').count() == 1 and B.inner_text('[data-sionb]') == 'Back' and B.locator('#panel [data-close]').count() == 0, '')
    B.click('[data-sionb]'); B.wait_for_timeout(200)
    res('Back returns to the first screen', B.locator('#panel .onbn.wcb').count() == 1, B.inner_text('#panel')[:80])
    sign_in(B, 'pat@example.com')
    res('new phone: after sign-in the first questions close and the history is there', B.locator('#ov').is_hidden() and hist(B) == hist(A) and len(hist(B)) == 2, (hist(B), B.locator('#ov').is_hidden()))
    res('new phone: answers came from the account', B.evaluate('!!state.onb||!!state.ans'), '')

    # ---- both phones change things before either syncs: nothing is lost ----
    add_workout(A, 1781200000000); add_workout(B, 1781300000000)
    sync(B); sync(A); sync(B)
    want = sorted([1781000000000, 1781100000000, 1781200000000, 1781300000000])
    res('two phones edit at once: both workouts end up on both phones and the server', hist(A) == want and hist(B) == want and sorted(e['ts'] for e in DB.rows['u1']['data']['hist'] if not e.get('sample')) == want, (hist(A), hist(B)))
    A.evaluate("state.theme='dark';state.sex='f';state.small=true;state.fs=1;persist()"); sync(A); sync(B)
    res('settings not merged one by one still travel: appearance, gender, small plates and text size reach the other phone', B.evaluate("[state.theme,state.sex,state.small,state.fs]") == ['dark', 'f', True, 1], B.evaluate("[state.theme,state.sex,state.small,state.fs]"))
    res('the other phone takes on the synced appearance and text size at once', B.evaluate("[document.documentElement.dataset.theme,document.documentElement.dataset.fs]") == ['dark', '1'], B.evaluate("[document.documentElement.dataset.theme,document.documentElement.dataset.fs]"))
    w0 = DB.writes; sync(A)
    res('nothing changed: a sync does not write', DB.writes == w0, (w0, DB.writes))

    # ---- deleting a workout travels as a tombstone ----
    A.evaluate("ts=>{state.gone=(state.gone||[]).concat(ts);state.hist=state.hist.filter(e=>e.ts!==ts);persist()}", 1781000000000); sync(A); sync(B)
    res('a workout deleted on one phone is deleted on the other', 1781000000000 not in hist(B) and len(hist(B)) == 3, hist(B))

    # ---- a reload keeps the sign-in; an expired access token is refreshed ----
    reload(A); A.evaluate("auth.exp=0;setAuth(auth)"); add_workout(A, 1781400000000); sync(A)
    res('after a reload and an expired token, sync still works', A.evaluate('signedIn()') and 1781400000000 in [e['ts'] for e in DB.rows['u1']['data']['hist']], A.evaluate('syncLine()'))

    # ---- offline: saved on the phone, sent later ----
    DB.down = True; add_workout(A, 1781500000000); sync(A)
    res('offline: the workout stays on the phone and the line says so', 1781500000000 in hist(A) and 'Not synced yet' in A.evaluate('syncLine()'), A.evaluate('syncLine()'))
    DB.down = False; sync(A)
    res('back online: it is sent', 1781500000000 in [e['ts'] for e in DB.rows['u1']['data']['hist']] and A.evaluate('syncLine()').startswith('Synced'), A.evaluate('syncLine()'))

    # ---- the server refuses the refresh token: signed out, data stays ----
    DB.refuse_refresh = True; B.evaluate("auth.exp=0;setAuth(auth)"); n0 = len(hist(B)); sync(B)
    res('a refused sign-in signs out and keeps the data on the phone', not B.evaluate('signedIn()') and len(hist(B)) == n0, B.evaluate('syncLine()'))
    DB.refuse_refresh = False; go(B, 'account'); sign_in(B, 'pat@example.com')
    res('signing in again merges, nothing lost', B.evaluate('signedIn()') and len(hist(B)) == len(hist(A)), (hist(A), hist(B)))

    # ---- sign out keeps the data ----
    go(B, 'data'); B.click('[data-signout]'); B.wait_for_timeout(200)
    res('sign out asks first and says the data stays', 'stays on this phone' in B.inner_text('#panel'), B.inner_text('#panel')[:200])
    B.click('[data-signoutok]'); B.wait_for_timeout(600)
    res('signed out: data stays on this phone', not B.evaluate('signedIn()') and len(hist(B)) == len(hist(A)), '')
    reload(B); res('signed out stays signed out after a reload', not B.evaluate('signedIn()'), '')

    # ---- delete all my data while signed in: gone everywhere ----
    go(B, 'account'); sign_in(B, 'pat@example.com'); go(A, 'data'); A.click('[data-reset]'); A.wait_for_timeout(200)
    res('delete all, signed in: the dialog says every phone', 'every phone you are signed in on' in A.inner_text('#panel'), A.inner_text('#panel')[:200])
    A.click('[data-resetok]'); A.wait_for_timeout(300); A.evaluate("closeOv&&closeOv(true)"); sync(A); sync(B)
    res('delete all, signed in: the other phone has no workouts either', hist(A) == [] and hist(B) == [], (hist(A), hist(B)))
    res('delete all, signed in: settings such as gender are cleared on the other phone too', B.evaluate("state.sex") in (None, '') and B.evaluate("state.theme") in (None, 'auto'), B.evaluate("[state.sex,state.theme]"))

    # ---- delete my account ----
    add_workout(A, 1781600000000); sync(A); go(A, 'data'); A.click('[data-delacct]'); A.wait_for_timeout(200)
    res('delete account asks first and says the phone keeps its data', 'data on this phone stays' in A.inner_text('#panel'), A.inner_text('#panel')[:200])
    A.click('[data-delacctok]'); A.wait_for_timeout(800)
    res('delete account: the server row and the account are gone, the phone keeps its workout, signed out', 'u1' not in DB.rows and 'u1' not in DB.users and not A.evaluate('signedIn()') and 1781600000000 in hist(A), (list(DB.rows), hist(A)))
    res('sync: no script errors', not A.errs and not B.errs, A.errs + B.errs)
    A.context.close(); B.context.close()

    # ---- the store app ----
    NATIVE = """window.__n={sched:[],cancel:[],perm:'granted',files:[],shared:[],back:null,min:0};
    window.Capacitor={isNativePlatform:()=>true,Plugins:{
     LocalNotifications:{getPending:async()=>({notifications:__n.sched.map(n=>({id:n.id}))}),cancel:async o=>{__n.cancel.push(o);__n.sched=[]},
      checkPermissions:async()=>({display:__n.perm==='granted'?'granted':'prompt'}),requestPermissions:async()=>({display:__n.perm}),schedule:async o=>{__n.sched=__n.sched.concat(o.notifications)}},
     App:{addListener:(e,f)=>{if(e==='backButton')__n.back=f;if(e==='appUrlOpen')__n.url=f},getLaunchUrl:async()=>({}),minimizeApp:()=>{__n.min++}},
     Filesystem:{writeFile:async o=>{__n.files.push(o);return{uri:'file:///cache/'+o.path}}},
     Share:{share:async o=>{__n.shared.push(o)}},
     Haptics:{impact:o=>{__n.hap=(__n.hap||[]).concat('impact:'+o.style)},notification:o=>{__n.hap=(__n.hap||[]).concat('note:'+o.type)}}}};"""
    pg = page(b, sync=False, native=NATIVE); finish_onb(pg)
    res('store app: no service worker is registered', pg.evaluate("navigator.serviceWorker.getRegistrations().then(r=>r.length)") == 0, '')
    go(pg, 'settings'); t = txt(pg)
    res('store app: Settings lists Reminders', 'Reminders' in t, t[:300])
    go(pg, 'settings-reminders'); t = txt(pg)
    res('reminders are off at first, and say what they do', 'A notification on the days you choose' in t and pg.get_attribute('[data-rem]', 'aria-checked') == 'false', t[:200])
    pg.click('[data-rem]'); pg.wait_for_timeout(400); n = pg.evaluate('__n.sched')
    WHEN = "__n.sched.map(x=>{const d=new Date(x.schedule.at);return[d.getDay(),d.getHours(),d.getMinutes(),Math.round((d-Date.now())/864e5)]})"
    w = pg.evaluate(WHEN)
    res('turning reminders on schedules Monday, Wednesday and Friday at 6 pm for the next 4 weeks', sorted({x[0] for x in w}) == [1, 3, 5] and all(x[1] == 18 and x[2] == 0 and 0 <= x[3] <= 28 for x in w) and 11 <= len(w) <= 13, w)
    res('the reminder line states the days and the time', re.search(r'Mon, Wed and Fri at 6:00\s?PM', txt(pg), re.I) is not None, txt(pg)[:200])
    res('each day button names its day for screen readers', pg.get_attribute('[data-remd="0"]', 'aria-label') == 'Sunday', '')
    pg.click('[data-remd="0"]'); pg.wait_for_timeout(300); pg.click('[data-remt="30"]'); pg.wait_for_timeout(300); n = pg.evaluate('__n.sched')
    w = pg.evaluate(WHEN)
    res('adding Sunday and a later time reschedules: 4 days a week at 6:30 pm', sorted({x[0] for x in w}) == [0, 1, 3, 5] and all(x[2] == 30 for x in w), w)
    res('reminders in the coming week name the next workout in the plan', all(x['body'].startswith('Next in your plan: ') for x, d in zip(n, w) if d[3] < 7), [x['body'] for x in n[:2]])
    nrem = len(n)
    res('reminder wording is plain', all(x['title'] == 'Workout Menu' and '!' not in x['body'] for x in n), n[:1])
    reload(pg); res('reminders are kept on the phone after a restart', pg.evaluate('rem.on&&rem.days.length===4&&rem.t===1110') and len(pg.evaluate('__n.sched')) == nrem, pg.evaluate('rem'))
    pg.evaluate("()=>{const sid=Object.keys(S).find(k=>!S[k].cw);state.hist=state.hist.concat([{ts:Date.now(),d:ymd(),s:sid,w:{},done:{},eff:1}]);persist();rem.days=[0,1,2,3,4,5,6];rem.t=23*60+59;remSave()}")
    pg.evaluate('remSchedule()'); pg.wait_for_timeout(300)
    res('no reminder today once today is trained', not any(x[3] == 0 and x[0] == pg.evaluate('new Date().getDay()') for x in pg.evaluate(WHEN)), pg.evaluate(WHEN)[:3])
    pg.evaluate("()=>{rem.days=[1,3,5,0];rem.t=1110;remSave()}"); pg.evaluate('remSchedule()'); pg.wait_for_timeout(300)
    res('reminders are not part of the synced or backed-up data', 'rem' not in pg.evaluate('Object.keys(state)'), '')
    go(pg, 'settings-reminders'); pg.click('[data-rem]'); pg.wait_for_timeout(300)
    res('turning reminders off cancels them all', pg.evaluate('__n.sched.length') == 0, pg.evaluate('__n.sched'))
    pg.evaluate("__n.perm='denied'"); pg.click('[data-rem]'); pg.wait_for_timeout(500)
    res('notifications blocked by the phone: reminders stay off and the person is told where to change it', not pg.evaluate('rem.on') and "phone's settings" in pg.inner_text('body'), pg.inner_text('#toast') if pg.locator('#toast').count() else '')
    # the timer while the phone is locked (DESIGN.md 4y.1)
    pg.evaluate("__n.perm='granted'"); go(pg, 'menu')
    pg.evaluate("startTimer({n:'Plank',sets:3,sec:30,rest:15})"); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{Object.defineProperty(document,'visibilityState',{value:'hidden',configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"); pg.wait_for_timeout(400)
    tn = pg.evaluate("__n.sched.filter(x=>x.id>=300&&x.id<400).map(x=>[x.body,new Date(x.schedule.at)-Date.now()])")
    res('timer: going to the background schedules each coming step as a notification, in order', len(tn) == 6 and tn[0][0].startswith('Go: set 1 of 3') and tn[-1][0].startswith('Done. 3 sets complete') and all(tn[i][1] < tn[i + 1][1] for i in range(len(tn) - 1)), tn)
    pg.evaluate("()=>{Object.defineProperty(document,'visibilityState',{value:'visible',configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"); pg.wait_for_timeout(400)
    res('timer: coming back cancels the timer notifications', not pg.evaluate("__n.sched.some(x=>x.id>=300&&x.id<400)"), '')
    res('haptics: the store app uses the phone\'s haptics for timer steps', any(h.startswith('impact:') for h in (pg.evaluate('__n.hap') or [])), pg.evaluate('__n.hap'))
    pg.evaluate('tmClose()')
    # back button
    go(pg, 'account'); pg.click('[data-fb]'); pg.wait_for_timeout(300); pg.evaluate('__n.back()'); pg.wait_for_timeout(300)
    res('Android back closes an open sheet first', pg.locator('#ov').is_hidden() and pg.evaluate('location.hash') == '#account', pg.evaluate('location.hash'))
    go(pg, 'data'); pg.evaluate('__n.back()'); pg.wait_for_timeout(400)
    res('Android back then goes back a page', pg.evaluate('location.hash') == '#account', pg.evaluate('location.hash'))
    go(pg, 'menu'); pg.evaluate('__n.back()'); pg.wait_for_timeout(200)
    res('Android back on Workouts leaves the app', pg.evaluate('__n.min') == 1, '')
    # a shared workout link opened on the phone comes to the store app (DESIGN.md 4z.7)
    go(pg, 'menu'); sid0 = pg.evaluate("Object.keys(S).find(id=>!S[id].cw)"); lk = pg.evaluate("id=>wkUrl(id)", sid0)
    pg.evaluate("u=>__n.url({url:u})", lk); pg.wait_for_timeout(700)
    res('store app: a shared workout link opened on the phone shows Add this workout, with no browser note', pg.locator('#ov [data-impok]').count() == 1 and pg.locator('#ov #imptab').count() == 0 and pg.evaluate('location.hash') == '#menu', pg.evaluate('location.hash'))
    pg.evaluate('closeOv(true)'); pg.evaluate("__n.url({url:'https://example.com/other'})"); pg.wait_for_timeout(300)
    res('store app: other links opened in the app change nothing', pg.locator('#ov').is_hidden() and pg.evaluate('location.hash') == '#menu', '')
    # backup through the share sheet
    go(pg, 'data'); pg.click('[data-export]'); pg.wait_for_timeout(300)
    btn = pg.locator('#panel button.btn').first; btn.click(); pg.wait_for_timeout(500)
    f = [x for x in pg.evaluate('__n.files') if x.get('directory') != 'DOCUMENTS']; s = pg.evaluate('__n.shared')  # the monthly backup file goes to Documents (DESIGN.md 4aa.11)
    ok = bool(f) and f[0]['path'].endswith('.json') and json.loads(f[0]['data']).get('app') == 'workout-menu' and s and s[0]['files'] == ['file:///cache/' + f[0]['path']]
    res('store app: a backup is written as a file and offered to the share sheet', ok, (f[:1] and f[0]['path'], s))
    res('store app: no script errors', not pg.errs, pg.errs); pg.context.close()

    pg = page(b, sync=False); finish_onb(pg); go(pg, 'settings'); t = txt(pg)
    res('web app: no Reminders, because a web page cannot schedule them', 'Reminders' not in t, '')
    pg.context.close()

    # ---- text size ----
    MIN = """()=>{let m=99,at='';const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.textContent.trim())continue;const e=n.parentElement;if(!e||!e.getClientRects().length)continue;const s=getComputedStyle(e);if(s.visibility==='hidden'||s.display==='none')continue;const f=parseFloat(s.fontSize);if(f<m){m=f;at=(e.className&&e.className.baseVal!==undefined?e.className.baseVal:e.className)+': '+n.textContent.trim().slice(0,30)}}return[m,at]}"""
    pg = page(b, sync=False, w=320); finish_onb(pg)
    go(pg, 'data'); pg.click('[data-seedyes]'); pg.wait_for_timeout(400)
    small = []
    for h in ('menu', 'prog', 'lib', 'cal', 'account', 'settings-general', 'history', 'p-dbbench', 'body'):
        go(pg, h, 500); m, at = pg.evaluate(MIN)
        if m < 13: small.append((h, m, at))
    sid = pg.evaluate("Object.keys(S).find(k=>!S[k].cw)"); go(pg, 's-' + sid, 500); m, at = pg.evaluate(MIN)
    if m < 13: small.append(('workout', m, at))
    res('no text smaller than 13px on the main pages, a workout, charts and the tab bar', not small, small)
    go(pg, 'settings-general')
    res('Settings, General: Text size comes first, Standard selected', txt(pg).split('\n')[1:2] == ['Text size'] or 'Text size' in txt(pg).split('\n')[:3], txt(pg)[:120])
    f0 = pg.evaluate("parseFloat(getComputedStyle(document.body).fontSize)")
    pg.click('[data-fs="2"]'); pg.wait_for_timeout(300)
    f2 = pg.evaluate("parseFloat(getComputedStyle(document.body).fontSize)")
    res('Larger text makes body text 30% bigger', abs(f2 - f0 * 1.3) < .2, (f0, f2))
    res('the tab labels stay 13px at every text size', pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.tabs a')).fontSize)") == 13, '')
    reload(pg); res('the text size is kept after a restart', pg.evaluate("document.documentElement.dataset.fs") == '2', '')
    wide = []
    for h in ('menu', 'prog', 'lib', 'cal', 'account', 'settings-general', 'settings-workouts', 'settings-progression', 'data', 'privacy', 'p-dbbench', 's-' + sid):
        go(pg, h, 500)
        if pg.evaluate('document.documentElement.scrollWidth') > 320: wide.append(h)
    res('Larger text at 320 wide: no page scrolls sideways', not wide, wide)
    ov = pg.evaluate("""()=>{const o=[];for(const s of document.querySelectorAll('.choice')){const bs=[...s.querySelectorAll('button')];for(const b of bs)if(b.scrollWidth>b.clientWidth+1)o.push(b.textContent)}return o}""")
    go(pg, 'prog', 500); ov += pg.evaluate("""()=>{const o=[];for(const b of document.querySelectorAll('.choice button'))if(b.scrollWidth>b.clientWidth+1)o.push(b.textContent);return o}""")
    res('Larger text: no segment label runs past its button', not ov, ov)
    old = pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('wm-state'));delete s.fs;localStorage.setItem('wm-state',JSON.stringify(s))}"); reload(pg)
    res('older data without a text size opens at Standard', pg.evaluate("document.documentElement.dataset.fs") is None, '')
    res('text size: no script errors', not pg.errs, pg.errs); pg.context.close()
    b.close()

# 1.8.1: why sign-in failed for family and friends, and the ways in (DESIGN.md 4w)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    DB.reset(); DB.refuse_email = True
    A = page(b); finish_onb(A); go(A, 'account'); A.click('[data-signin]'); A.wait_for_timeout(200)
    A.fill('#siemail', 'friend@example.com'); A.click('[data-sisend]'); A.wait_for_timeout(500)
    m = A.inner_text('#simsg')
    res('sign-in: an address Supabase will not mail says the email sender needs setting up, not "check your connection"', 'email sender' in m and 'connection' not in m, m)
    DB.refuse_email = False; DB.smtp_fail = True; A.click('[data-sisend]'); A.wait_for_timeout(500)
    m = A.inner_text('#simsg')
    res('sign-in: the email sender failing on the server says so and to try later, not "check the email address"', 'could not send the email' in m and 'later' in m and 'Check the email address' not in m, m)
    DB.smtp_fail = False; A.click('[data-sisend]'); A.wait_for_timeout(500); A.fill('#sicode', '000000'); A.click('[data-siverify]'); A.wait_for_timeout(500)
    m = A.inner_text('#simsg'); res('sign-in: a wrong or old code says so and how to get a new one', 'expired' in m and 'new one' in m, m)
    A.context.close()
    # 1.11.0: signed in, the backup rows fold into one row on Data and privacy (DESIGN.md 4r)
    Z = page(b); finish_onb(Z); go(Z, 'data')
    res('signed out: Back up and Restore are shown on Data and privacy', Z.locator('#app [data-export]').is_visible() and Z.locator('#app [data-restore]').is_visible() and Z.locator('#app details.bkf').count() == 0, '')
    go(Z, 'account'); sign_in(Z, 'fold@example.com'); go(Z, 'data')
    res('signed in: the backup rows sit folded under "Backup files"', Z.locator('#app details.bkf').count() == 1 and not Z.locator('#app [data-export]').is_visible() and 'Not needed while signed in' in Z.inner_text('#app details.bkf summary'), Z.inner_text('#app')[:300])
    Z.click('#app details.bkf summary'); Z.wait_for_timeout(200)
    res('signed in: opening "Backup files" shows Back up and Restore', Z.locator('#app [data-export]').is_visible() and Z.locator('#app [data-restore]').is_visible(), '')
    res('backup fold: no script errors', not Z.errs, Z.errs); Z.context.close()
    # 1.11.0: an open device fetches what another device saved, every 30 seconds, without being reopened (DESIGN.md 4w.5)
    DB.reset(); X = page(b); finish_onb(X); go(X, 'account'); sign_in(X, 'live@example.com'); X.clock.install(); X.reload(); X.wait_for_timeout(1000)
    Y = page(b); finish_onb(Y); go(Y, 'account'); sign_in(Y, 'live@example.com'); add_workout(Y, 1782000000000); sync(Y)
    before = 1782000000000 in hist(X)
    X.clock.fast_forward(31000); X.wait_for_timeout(1500)
    res('an open device shows a workout saved on another device within 30 seconds', not before and 1782000000000 in hist(X), [before, hist(X)])
    res('sync every 30 seconds: no script errors', not X.errs and not Y.errs, X.errs + Y.errs); X.context.close(); Y.context.close()
    # a sign-in link (Supabase's default email) signs the web app in
    DB.reset(); DB.users['u9'] = 'link@example.com'; s = DB.session('u9')
    L = page(b); finish_onb(L)
    L.goto('about:blank'); L.goto(U + f"#access_token={s['access_token']}&refresh_token={s['refresh_token']}&expires_in=3600&token_type=bearer&type=magiclink"); L.wait_for_timeout(1500)
    res('sign-in link: signs in, syncs, and the token leaves the address bar', L.evaluate('signedIn()') and 'access_token' not in L.url and 'u9' in DB.rows, [L.url, L.evaluate('signedIn()'), list(DB.rows)])
    L.goto('about:blank'); L.goto(U + '#error=access_denied&error_code=otp_expired&error_description=Email+link+is+invalid+or+has+expired'); L.wait_for_timeout(800)
    res('sign-in link: an expired link says so, and the page still opens', 'did not work' in (L.inner_text('#toast') if L.locator('#toast').count() else '') and L.locator('#app h1').count() == 1, L.url)
    res('sign-in link: no script errors', not L.errs, L.errs); L.context.close()
    # Continue with Google: the first name Google gives fills an empty Name, never one typed or synced (DESIGN.md 4w.13)
    def google_back(pg, uid):
        t = DB.session(uid); pg.goto('about:blank')
        pg.goto(U + f"#access_token={t['access_token']}&refresh_token={t['refresh_token']}&expires_in=3600&token_type=bearer"); pg.wait_for_timeout(1500)
    DB.reset(); DB.users['g1'] = 'sam@example.com'; DB.meta['g1'] = {'given_name': 'Sam', 'full_name': 'Sam Lee', 'name': 'Sam Lee'}
    G = page(b); finish_onb(G); G.evaluate("delete state.name;persist()"); google_back(G, 'g1')
    sync(G)
    res('Google sign-in fills an empty Name with the first name, and it syncs', G.evaluate('state.name') == 'Sam' and (DB.rows.get('g1', {}).get('data') or {}).get('name') == 'Sam', [G.evaluate('state.name'), DB.rows.get('g1', {}).get('data', {}).get('name')])
    G.context.close()
    DB.reset(); DB.users['g2'] = 'alex@example.com'; DB.meta['g2'] = {'full_name': '  Alex   Morgan '}
    G = page(b); finish_onb(G); G.evaluate("delete state.name;persist()"); google_back(G, 'g2')
    res('Google sign-in without given_name takes the first word of the full name', G.evaluate('state.name') == 'Alex', G.evaluate('state.name')); G.context.close()
    DB.reset(); DB.users['g3'] = 'kim@example.com'; DB.meta['g3'] = {'given_name': 'Kimberly'}
    G = page(b); finish_onb(G); G.evaluate("state.name='Kim';persist()"); google_back(G, 'g3')
    res('Google sign-in keeps a name already typed on this phone', G.evaluate('state.name') == 'Kim', G.evaluate('state.name')); G.context.close()
    DB.reset(); P0 = page(b); finish_onb(P0); P0.evaluate("state.name='Pat';persist()"); go(P0, 'account'); sign_in(P0, 'pat@example.com'); sync(P0); P0.context.close()
    gid = next(k for k, v in DB.users.items() if v == 'pat@example.com'); DB.meta[gid] = {'given_name': 'Patricia'}
    G = page(b); finish_onb(G); G.evaluate("delete state.name;persist()"); google_back(G, gid)
    res('Google sign-in keeps the name the account already has from another device', G.evaluate('state.name') == 'Pat', G.evaluate('state.name'))
    res('Google name: no script errors', not G.errs, G.errs); G.context.close()
    # About you no longer offers sign-in: the first screen does (DESIGN.md 4w.9)
    DB.reset(); B = page(b); skip_wc(B)
    for i in range(9):
        if B.locator('#ov .panel [data-oa]').count(): B.click('#ov .panel [data-oa]')
        B.wait_for_timeout(60); B.click('#ov .panel [data-ob="1"]'); B.wait_for_timeout(120)
    res('About you: no Sign in to sync, because the first screen offers it', 'About you' in B.inner_text('#ov h2') and B.locator('#ov .panel [data-signin]').count() == 0 and 'Sync, optional' not in B.inner_text('#ov .panel'), B.inner_text('#ov h2'))
    res('About you: no script errors', not B.errs, B.errs); B.context.close()
    DB.reset(); C0 = page(b); finish_onb(C0); go(C0, 'account'); sign_in(C0, 'old@example.com'); add_workout(C0, 1781000000000); sync(C0); C0.context.close()
    # a phone that used Delete all before ever signing in must not wipe the account it then signs in to
    D = page(b); finish_onb(D); D.evaluate("state.rsAt=Date.now();state.gone=[];persist()"); go(D, 'account'); sign_in(D, 'old@example.com'); sync(D)
    res('Delete all before signing in: the account keeps its workouts, on the server and on this phone', 1781000000000 in hist(D) and 1781000000000 in [e['ts'] for e in DB.rows[next(iter(DB.rows))]['data']['hist']], [hist(D), D.evaluate('state.rsAt')])
    D.context.close()

    # ---- record by record: custom workouts, custom exercises and period entries (DESIGN.md 4w.6) ----
    DB.reset()
    A = page(b); finish_onb(A); go(A, 'account'); sign_in(A, 'rec@example.com')
    A.evaluate("""()=>{const sid=Object.keys(S).find(k=>!S[k].cw);state.cw['111']={t:'Mine',sec:'m-strength',items:[[S[sid].items[0][0],'3x10']],u:Date.now()};state.cex['x-1']=['My move','Legs','','3x10',[],0,Date.now()];state.per={on:true,log:[{s:'2026-06-01',u:Date.now()}]};regCW();persist()}""")
    sync(A)
    B = page(b); finish_onb(B); go(B, 'account'); sign_in(B, 'rec@example.com'); sync(B)
    res('records: the second phone gets the custom workout, exercise and period entry', B.evaluate("!!(state.cw['111']&&!state.cw['111'].del&&state.cex['x-1']&&(state.per.log||[]).length===1)"), B.evaluate('JSON.stringify([state.cw,state.per])')[:300])
    # A deletes the workout and the exercise and adds a period entry while B adds its own entry and writes first
    A.evaluate("()=>{clearTimeout(syncT);state.cw['111'].del=1;state.cw['111'].u=Date.now();state.cex['x-1'][5]=1;state.cex['x-1'][6]=Date.now();state.per.log=state.per.log.concat({s:'2026-07-01',u:Date.now()});LS.set('wm-state',state)}")
    B.evaluate("()=>{state.per.log=state.per.log.concat({s:'2026-06-29',u:Date.now()});persist()}"); sync(B)
    sync(A); sync(B)
    for nm, ph in (('A', A), ('B', B)):
        st = ph.evaluate("({cw:!!(state.cw['111']&&state.cw['111'].del),cex:!!(state.cex['x-1']&&state.cex['x-1'][5]),per:(state.per.log||[]).map(x=>x.s).sort()})")
        res(f'records: on phone {nm} the deleted custom workout and exercise stay deleted', st['cw'] and st['cex'], st)
        res(f'records: on phone {nm} period entries from both phones are kept', st['per'] == ['2026-06-01', '2026-06-29', '2026-07-01'], st)
    # a period entry deleted on B is gone on A too, and does not come back
    B.evaluate("()=>{const x=state.per.log.find(x=>x.s==='2026-06-01');state.gone=(state.gone||[]).concat('per:'+x.s+':'+(x.u||0));state.per.log=state.per.log.filter(y=>y!==x);persist()}"); sync(B); sync(A); sync(B)
    res('records: a deleted period entry stays deleted on both phones', A.evaluate("(state.per.log||[]).map(x=>x.s).sort().join()") == '2026-06-29,2026-07-01' and B.evaluate("(state.per.log||[]).map(x=>x.s).sort().join()") == '2026-06-29,2026-07-01', A.evaluate('JSON.stringify(state.per)'))
    res('records: no script errors', not A.errs and not B.errs, A.errs + B.errs)
    A.context.close(); B.context.close(); b.close()

srv.shutdown()
json.dump(R, open('out/sync_native_a11y.json', 'w'), indent=1)
print('cases', len(R), 'fails', sum(not r['ok'] for r in R))
