"""Release gate for Workout Menu. Run from the repository root:  python3 tests/run_ci.py
Exits 0 only when every check passes. GitHub Actions runs this before each deploy.
Use --quick to run only the static checks (seconds, no browser)."""
import json, os, re, subprocess, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(ROOT, 'tests')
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
html, sw = read('index.html'), read('sw.js')
app_ver = re.search(r"const APP_VER='([^']+)'", html)
sw_ver = re.search(r"const VERSION = 'wm-([^']+)'", sw)
check('APP_VER and sw.js VERSION match', bool(app_ver and sw_ver and app_ver.group(1) == sw_ver.group(1)),
      f'index.html {app_ver and app_ver.group(1)} vs sw.js {sw_ver and sw_ver.group(1)}')
listed = set(json.loads(re.search(r'const IMAGES = (\[.*?\]);', sw, re.S).group(1)))
on_disk = {'./img/' + f for f in os.listdir(os.path.join(ROOT, 'img'))}
check('sw.js IMAGES matches img/', listed == on_disk,
      f'missing from sw.js: {sorted(on_disk - listed)[:5]}, not on disk: {sorted(listed - on_disk)[:5]}')
used = set(re.findall(r"img/[a-z0-9-]+\.svg", html))
check('every illustration the app uses exists', all(os.path.exists(os.path.join(ROOT, u)) for u in used),
      str([u for u in used if not os.path.exists(os.path.join(ROOT, u))][:5]))
for f in re.findall(r'"src": "([^"]+)"', read('manifest.webmanifest')) + ['icons/apple-touch-icon.png']:
    check(f'icon present: {f}', os.path.exists(os.path.join(ROOT, f)))
script = re.search(r'<script>([\s\S]*?)</script>', html).group(1)
with open('/tmp/wm-script.js', 'w', encoding='utf-8') as f:
    f.write(script)
r = subprocess.run(['node', '--check', '/tmp/wm-script.js'], capture_output=True, text=True)
check('app script parses', r.returncode == 0, r.stderr[-300:])
r = subprocess.run(['node', '--check', os.path.join(ROOT, 'sw.js')], capture_output=True, text=True)
check('sw.js parses', r.returncode == 0, r.stderr[-300:])
check('no absolute paths that would break on GitHub Pages', not re.search(r'(?:src|href)="/(?!/)', html))
r = subprocess.run(['node', os.path.join(TESTS, 'engine_test.js')], capture_output=True, text=True)
check('progression engine unit tests (tests/engine_test.js)', r.returncode == 0, ' '.join(l for l in r.stdout.splitlines() if l.startswith('FAIL'))[:300] or r.stderr[-300:])

if '--quick' in sys.argv:
    print('\nRESULT', 'FAILED: ' + ', '.join(failures) if failures else 'ALL PASSED')
    sys.exit(1 if failures else 0)

# Browser checks against a local server
server = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT)], cwd=ROOT,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(50):
        try:
            urllib.request.urlopen(f'http://localhost:{PORT}/index.html', timeout=1); break
        except Exception:
            time.sleep(0.2)

    def run(script, timeout):
        p = subprocess.run([sys.executable, script], cwd=TESTS, capture_output=True, text=True, timeout=timeout)
        # a script that stops part way (an exception) must fail the gate, even if it printed a passing summary first
        return p.stdout + p.stderr + (f'\nEXIT {p.returncode}' if p.returncode else '')

    def summary(out):
        # scripts print a running summary more than once; only the last one covers every case
        m = re.findall(r'cases (\d+) fails (\d+)', out)
        return (int(m[-1][0]), int(m[-1][1])) if m and '\nEXIT ' not in out else None

    out = run('regression.py', 900)
    m = re.search(r'ISSUES (\[[\s\S]*)', out)
    check('regression: every page, sheet and workout', bool(m) and m.group(1).strip() == '[]' and '\nEXIT ' not in out,
          (m.group(1)[:600] if m else out[-600:]))

    out = run('edge_cases.py', 1200)
    s = summary(out)
    check(f'edge cases ({s[0] if s else "?"})', bool(s) and s[1] == 0 and s[0] >= 250,
          '\n'.join(l for l in out.splitlines() if l.startswith('FAIL'))[:600] or out[-600:])

    out = run('personas.py', 600)
    check('persona walk-through: five people, every main page, a workout done', 'RESULT ALL PASSED' in out,
          '\n'.join(l for l in out.splitlines() if l.startswith('FAIL'))[:600] or out[-600:])

    out = run('backup_compat.py', 300)
    s = summary(out)
    check('backup and stored-data compatibility', bool(s) and s[1] == 0,
          '\n'.join(l for l in out.splitlines() if l.startswith('FAIL'))[:600] or out[-600:])

    out = run('install_offline_backup.py', 300)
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
