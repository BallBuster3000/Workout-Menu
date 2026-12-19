"""Release gate for Workout Menu. Run from the repository root:  python3 tests/run_ci.py
Exits 0 only when every check passes. GitHub Actions runs this before each deploy.
Use --quick to run only the static checks (seconds, no browser). The browser scripts run in parallel; --serial runs them one at a time."""
import json, os, re, subprocess, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(ROOT, 'tests')
APP = os.path.join(ROOT, 'app')  # the web app: what GitHub Pages serves and the store app wraps
PORT = 8765
failures = []

def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f' | {detail}' if detail and not ok else ''), flush=True)
    if not ok:
        failures.append(name)

def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()

# Static checks
html, sw, cfg = read('app/index.html'), read('app/sw.js'), read('app/js/config.js')
js_files = re.findall(r'<script src="(js/[a-z0-9-]+\.js)"></script>', html)
code = '\n'.join(read('app/' + f) for f in js_files)
css = read('app/css/app.css')
app_ver = re.search(r"const APP_VER='([^']+)'", cfg)
sw_ver = re.search(r"const VERSION = 'wm-([^']+)'", sw)
check('APP_VER and sw.js VERSION match', bool(app_ver and sw_ver and app_ver.group(1) == sw_ver.group(1)),
      f'js/config.js {app_ver and app_ver.group(1)} vs sw.js {sw_ver and sw_ver.group(1)}')
# one version everywhere (scripts/set_version.py sets them all; Android reads APP_VER itself)
av = app_ver and app_ver.group(1)
other_vers = {'package.json': (re.search(r'"version": "([^"]+)"', read('package.json')) or [None, None])[1],
              'README.md': (re.search(r'(?m)^Version (\d+\.\d+\.\d+)\.', read('README.md')) or [None, None])[1],
              'PRIVACY.md': (re.search(r'(?m)^Version (\d+\.\d+\.\d+)\.', read('PRIVACY.md')) or [None, None])[1]}
mvs = sorted(set(re.findall(r'MARKETING_VERSION = ([^;]+);', read('ios/App/App.xcodeproj/project.pbxproj'))))
other_vers['iOS MARKETING_VERSION'] = mvs[0] if len(mvs) == 1 else str(mvs)
check('one version everywhere: package.json, README, PRIVACY.md and iOS match APP_VER', all(x == av for x in other_vers.values()),
      f'APP_VER {av}: ' + ', '.join(f'{k} {x}' for k, x in other_vers.items() if x != av) + ' (run python3 scripts/set_version.py)')
check('Android takes its version from APP_VER', 'const APP_VER=' in read('android/app/build.gradle') and 'versionCode 1\n' not in read('android/app/build.gradle'))
# the Content-Security-Policy (DESIGN.md 4r): the inline theme script's hash is current and the sync server may be reached
csp = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', html)
inline = re.search(r'<script>(.*?)</script>', html, re.S)
import hashlib, base64
check('Content-Security-Policy: present, with the hash of the inline theme script', bool(csp and inline) and ("'sha256-" + base64.b64encode(hashlib.sha256(inline.group(1).encode()).digest()).decode() + "'") in csp.group(1),
      'recompute the sha256 of the <script> in index.html' if csp else 'no CSP meta tag')
check('Content-Security-Policy: connect-src allows the sync server in js/config.js', bool(csp) and (not (supa_url_early := re.search(r"const SUPA_URL='([^']*)';", cfg).group(1)) or supa_url_early.rstrip('/') in csp.group(1)))
check('pinch zoom is allowed (WCAG 1.4.4)', 'user-scalable=no' not in html and 'maximum-scale=1' not in html)
listed = set(json.loads(re.search(r'const IMAGES = (\[.*?\]);', sw, re.S).group(1)))
on_disk = {'./img/' + f for f in os.listdir(os.path.join(APP, 'img'))}
check('sw.js IMAGES matches img/', listed == on_disk,
      f'missing from sw.js: {sorted(on_disk - listed)[:5]}, not on disk: {sorted(listed - on_disk)[:5]}')
app_files = {'./css/app.css'} | {'./' + f for f in js_files}
on_disk_app = {'./css/' + f for f in os.listdir(os.path.join(APP, 'css'))} | {'./js/' + f for f in os.listdir(os.path.join(APP, 'js'))}
listed_app = set(json.loads(re.search(r'const APP = (\[.*?\]);', sw, re.S).group(1)))
check('every app file is loaded by index.html and saved for offline use by sw.js', app_files == on_disk_app == listed_app,
      f'index.html: {sorted(app_files)}, on disk: {sorted(on_disk_app)}, sw.js: {sorted(listed_app)}')
used = set(re.findall(r"img/[a-z0-9-]+\.svg", html + code))
check('every illustration the app uses exists', all(os.path.exists(os.path.join(APP, u)) for u in used),
      str([u for u in used if not os.path.exists(os.path.join(APP, u))][:5]))
for f in re.findall(r'"src": "([^"]+)"', read('app/manifest.webmanifest')) + ['icons/apple-touch-icon.png']:
    check(f'icon present: {f}', os.path.exists(os.path.join(APP, f)))
for f in js_files:
    r = subprocess.run(['node', '--check', os.path.join(APP, f)], capture_output=True, text=True)
    check(f'{f} parses', r.returncode == 0, r.stderr[-300:])
# the files share one scope: a name declared twice across files stops the later file from loading
import tempfile
with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as tf:
    tf.write('\n'.join(read('app/' + f) for f in js_files))
r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True); os.unlink(tf.name)
check('the app files load together: no name declared twice across js/ files', r.returncode == 0, r.stderr[-300:])
r = subprocess.run(['node', '--check', os.path.join(APP, 'sw.js')], capture_output=True, text=True)
check('sw.js parses', r.returncode == 0, r.stderr[-300:])
deploy = re.search(r'upload-pages-artifact@\S+\s+with:\s+path: (\S+)', read('.github/workflows/test-and-deploy.yml'))
check('the Pages deploy publishes the app/ folder', bool(deploy) and deploy.group(1).rstrip('/') == 'app', f'publishes: {deploy and deploy.group(1)}')
check('no storage mode for running inside Claude is left', not re.search(r'claude\.use|onClaude|Signed in with Claude', code))
supa_url, supa_key = re.search(r"const SUPA_URL='([^']*)';", cfg), re.search(r"const SUPA_KEY='([^']*)';", cfg)
check('sync settings: both set or both empty, an https Supabase URL', bool(supa_url and supa_key) and bool(supa_url.group(1)) == bool(supa_key.group(1)) and (not supa_url.group(1) or re.fullmatch(r'https://[a-z0-9]+\.supabase\.co', supa_url.group(1)) is not None))
check('sync settings: only the public key, never a secret or service_role key', bool(supa_key) and not supa_key.group(1).startswith('sb_secret_') and 'service_role' not in cfg and (not supa_key.group(1).startswith('eyJ') or '"role":"anon"' in __import__('base64').urlsafe_b64decode(supa_key.group(1).split('.')[1] + '==').decode('utf-8', 'replace')))
check('no absolute paths that would break on GitHub Pages', not re.search(r'(?:src|href)="/(?!/)', html + code) and not re.search(r'url\(/(?!/)', css))
# docs/DESIGN.md: the Contents list matches the headings and the sections are in order (CLAUDE.md, Where to look)
r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'design_toc.py'), '--check'], capture_output=True, text=True)
check('DESIGN.md Contents is current and its sections are in order', r.returncode == 0, (r.stdout + r.stderr).strip()[-300:])
r = subprocess.run(['node', os.path.join(TESTS, 'engine_test.js')], capture_output=True, text=True)
check('progression engine unit tests (tests/engine_test.js)', r.returncode == 0, ' '.join(l for l in r.stdout.splitlines() if l.startswith('FAIL'))[:300] or r.stderr[-300:])

if '--quick' in sys.argv:
    print('\nRESULT', 'FAILED: ' + ', '.join(failures) if failures else 'ALL PASSED')
    sys.exit(1 if failures else 0)

# Browser checks against a local server. Another copy of the app (a second checkout running its own gate)
# may already hold the ports; testing against it would check the wrong files, so stop instead.
import socket
for port in (PORT, 8767):
    with socket.socket() as sk:
        if sk.connect_ex(('127.0.0.1', port)) == 0:
            print(f'\nRESULT FAILED: port {port} is already in use (another server or test run?). Stop it and run the gate again.')
            sys.exit(1)
server = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=APP,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(50):
        try:
            urllib.request.urlopen(f'http://localhost:{PORT}/index.html', timeout=1); break
        except Exception:
            time.sleep(0.2)

    def run(script, timeout, env=None):
        p = subprocess.run([sys.executable, script], cwd=TESTS, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, **(env or {})})
        # a script that stops part way (an exception) must fail the gate, even if it printed a passing summary first
        return p.stdout + p.stderr + (f'\nEXIT {p.returncode}' if p.returncode else '')

    def summary(out):
        # scripts print a running summary more than once; only the last one covers every case
        m = re.findall(r'cases (\d+) fails (\d+)', out)
        return (int(m[-1][0]), int(m[-1][1])) if m and '\nEXIT ' not in out else None

    # The browser scripts share only the read-only app server, and each has its own ports (8767 the Supabase
    # stand-in; edge cases' update server takes a free one) and output files, so they run at the same time: the gate
    # takes as long as the slowest script, not the sum of all of them. --serial runs them one by one (for debugging).
    # edge_cases.py, by far the longest, runs as EDGE_SHARDS processes, each with its share of its blocks (WM_SHARD).
    import concurrent.futures
    EDGE_SHARDS = 3
    # (name, script, timeout in s, environment, rough length in s on the CI runner, for the order they start in)
    JOBS = [('regression.py', 'regression.py', 900, None, 310), ('personas.py', 'personas.py', 600, None, 185),
            ('sync_native_a11y.py', 'sync_native_a11y.py', 600, None, 110), ('backup_compat.py', 'backup_compat.py', 300, None, 22),
            ('install_offline_backup.py', 'install_offline_backup.py', 300, None, 12)]
    JOBS += [(f'edge_cases.py {k + 1}/{EDGE_SHARDS}', 'edge_cases.py', 900, {'WM_SHARD': f'{k}/{EDGE_SHARDS}'}, 620 // EDGE_SHARDS)
             for k in range(EDGE_SHARDS)]
    # A browser that crashes (SIGSEGV under memory pressure on a small CI runner) is not a test failure:
    # that one script is run again, once. A failed check is never retried.
    CRASH = re.compile(r'signal=SIGSEGV|signal=SIGBUS|Target crashed|Target page, context or browser has been closed')
    def timed(job):
        name, script, timeout, env, _ = job
        t0 = time.time(); o = run(script, timeout, env)
        if CRASH.search(o):
            print(f'{name}: the browser crashed, running it again once', flush=True); o = run(script, timeout, env)
        return o, round(time.time() - t0)
    # at most 3 at a time, and no more than the machine has cores: six browsers at once crashed one on a 4-core runner
    WORKERS = max(1, min(3, os.cpu_count() or 2))
    # longest first, so the long scripts start together and the short ones fill in behind
    JOBS.sort(key=lambda j: -j[4])
    if '--serial' in sys.argv:
        done = {j[0]: timed(j) for j in JOBS}
    else:
        with concurrent.futures.ThreadPoolExecutor(WORKERS) as ex:
            done = dict(zip([j[0] for j in JOBS], ex.map(timed, JOBS)))
    print('script times (s): ' + ', '.join(f'{k} {v[1]}' for k, v in sorted(done.items(), key=lambda kv: -kv[1][1])), flush=True)
    outs = {k: v[0] for k, v in done.items()}

    out = outs['regression.py']
    m = re.search(r'ISSUES (\[[\s\S]*)', out)
    check('regression: every page, sheet and workout', bool(m) and m.group(1).strip() == '[]' and '\nEXIT ' not in out,
          (m.group(1)[:600] if m else out[-600:]))

    # the shards together are one check: every shard must finish, and their cases add up to the whole file
    eo = [outs[f'edge_cases.py {k + 1}/{EDGE_SHARDS}'] for k in range(EDGE_SHARDS)]
    es = [summary(o) for o in eo]
    s = (sum(x[0] for x in es), sum(x[1] for x in es)) if all(es) else None
    check(f'edge cases ({s[0] if s else "?"})', bool(s) and s[1] == 0 and s[0] >= 250,
          '\n'.join(l for o in eo for l in o.splitlines() if l.startswith('FAIL'))[:600]
          or '\n'.join(f'shard {k + 1}: ' + o[-300:] for k, (o, x) in enumerate(zip(eo, es)) if not x)[:600])

    out = outs['personas.py']
    check('persona walk-through: five people, every main page, a workout done', 'RESULT ALL PASSED' in out,
          '\n'.join(l for l in out.splitlines() if l.startswith('FAIL'))[:600] or out[-600:])

    out = outs['sync_native_a11y.py']
    s = summary(out)
    check(f'sign-in and sync, the store app and text sizes ({s[0] if s else "?"})', bool(s) and s[1] == 0 and s[0] >= 60,
          '\n'.join(l for l in out.splitlines() if l.startswith('FAIL'))[:600] or out[-600:])

    out = outs['backup_compat.py']
    s = summary(out)
    check('backup and stored-data compatibility', bool(s) and s[1] == 0,
          '\n'.join(l for l in out.splitlines() if l.startswith('FAIL'))[:600] or out[-600:])

    out = outs['install_offline_backup.py']
    check('service worker active', 'sw True' in out, out[-400:])
    check('manifest loads', 'manifest ok Workouts 3' in out, out[-400:])
    check('works offline', 'offline title' in out and 'ERR' not in out, out[-400:])
    check('backup downloads', re.search(r'download \S+\.json', out) is not None, out[-400:])
    check('restore brings history back', 'restored hist 6' in out, out[-400:])
    check('bad backup file is explained', re.search(r'bad msg \S', out) is not None, out[-400:])
finally:
    server.terminate()

print('\nRESULT', 'FAILED: ' + ', '.join(failures) if failures else 'ALL PASSED')
sys.exit(1 if failures else 0)
