"""Set the app version everywhere it is written:  python3 scripts/set_version.py 1.9.0
app/js/config.js (APP_VER), app/sw.js (VERSION), package.json, README.md, PRIVACY.md and the iOS project
(MARKETING_VERSION, and CURRENT_PROJECT_VERSION as the build number). Android reads APP_VER itself
(android/app/build.gradle). The release gate (tests/run_ci.py) fails when any of them differ."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
v = sys.argv[1] if len(sys.argv) > 1 else ''
if not re.fullmatch(r'\d+\.\d+\.\d+', v):
    sys.exit('Usage: python3 scripts/set_version.py MAJOR.MINOR.PATCH')
major, minor, patch = map(int, v.split('.'))
code = major * 10000 + minor * 100 + patch  # the store build number; it only ever grows

def sub(path, pattern, repl, count=1):
    p = os.path.join(ROOT, path)
    s = open(p, encoding='utf-8').read()
    s2, n = re.subn(pattern, repl, s, count=count)
    if n == 0:
        sys.exit(f'{path}: version not found ({pattern})')
    open(p, 'w', encoding='utf-8').write(s2)

sub('app/js/config.js', r"const APP_VER='[^']+'", f"const APP_VER='{v}'")
sub('app/sw.js', r"const VERSION = 'wm-[^']+'", f"const VERSION = 'wm-{v}'")
sub('package.json', r'"version": "[^"]+"', f'"version": "{v}"')
sub('README.md', r'(?m)^Version \d+\.\d+\.\d+\.', f'Version {v}.')
sub('PRIVACY.md', r'(?m)^Version \d+\.\d+\.\d+\.', f'Version {v}.')
sub('ios/App/App.xcodeproj/project.pbxproj', r'MARKETING_VERSION = [^;]+;', f'MARKETING_VERSION = {v};', count=0)
sub('ios/App/App.xcodeproj/project.pbxproj', r'CURRENT_PROJECT_VERSION = [^;]+;', f'CURRENT_PROJECT_VERSION = {code};', count=0)
print(f'Version {v} (build {code}) set. Android reads it from app/js/config.js.')
