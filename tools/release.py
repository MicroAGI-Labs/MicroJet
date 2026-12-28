#!/usr/bin/env python3
"""Everything that is published.
  tools/release.py repo      copies the sources (and nothing private, licensed otherwise or large) to build/repo/MicroJet
  tools/release.py assets [part ...]   packs the download parts into build/release and writes parts.txt (name, size, sha256). The parts:
    planes  aircraft and packed pictures without loss (tools/squeeze.py)      land     the scenery most people get (tools/phone_world.py -m)
    small   aircraft and scenery for a phone or a small disk, in one          alps     the whole scenery in full detail
    core    models and pictures of the aircraft as they are, for changing them     starter  Zurich and Geneva in full detail
    app     the app that tools/setup.sh built in build/repo/MicroJet, so from exactly the published sources, with its shaders and texts, and the flight models of all aircraft: a change of these needs only this small part"""
import fnmatch, hashlib, os, shutil, subprocess, sys
ROOT = os.path.abspath(os.path.dirname(__file__) + '/..'); os.chdir(ROOT)
TEXT = ('.py', '.json', '.md', '.xml', '.csv', '.txt', '.sh', '.patch', '.cpp', '.c', '.mm', '.h', '.hpp', '.metal', '.swift', '.svg', '.plist', '.ttf', '.cmake', '.in', '.inc', '.lock', '')
NEVER = ('find_vehicles.py',   # uses Ultralytics (AGPL)
         '__pycache__', '.cache', 'refs', 'previews', 'trace', '.DS_Store', '*.pyc', '.tune.lock', '*.npz', '*.log', '.venv')
def bad(n): return any(fnmatch.fnmatch(n, p) for p in NEVER)
def walk(top):
    for d, ds, fs in os.walk(top):
        ds[:] = sorted(x for x in ds if not bad(x))
        for f in sorted(fs):
            if not bad(f): yield os.path.join(d, f)
def repo(out='build/repo/MicroJet'):
    want = {}
    for top in ('src', 'tools', 'tests', 'pipeline'):
        for f in walk(top):
            if os.path.splitext(f)[1] in TEXT and os.path.getsize(f) < 3e6: want[f] = f
    for f in walk('docs'): want[f] = f
    for f in walk('assets'): want[f] = f
    for f in walk('aircraft'):                                              # sources and numbers; models, pictures and sounds are in the download
        if os.path.splitext(f)[1] in TEXT and os.path.getsize(f) < 3e6: want[f] = f
    j = 'third_party/jsbsim/'
    for t in ('src', 'admin', 'utils'):
        for f in walk(j + t): want[f] = f
    for f in ('AUTHORS', 'CITATION.cff', 'CMakeLists.txt', 'COPYING', 'README.md', 'JSBSim.xsd', 'JSBSim.xsl', 'JSBSimCommon.xsd', 'JSBSimScript.xsd', 'JSBSimScript.xsl', 'JSBSimSystem.xsd', 'JSBSim.iss.in'): want[j + f] = j + f
    a = 'third_party/astc-encoder/'
    for f in walk(a + 'Source'): want[f] = f
    for f in ('LICENSE.txt', 'README.md', 'CMakeLists.txt'):
        if os.path.exists(a + f): want[a + f] = a + f
    for f in walk('third_party/single'): want[f] = f
    for f in ('CMakeLists.txt', 'CLAUDE.md', 'README.md', 'LICENSE', 'NOTICE.md', 'install.sh', '.gitignore'): want[f] = f
    have = set()
    for d, ds, fs in os.walk(out):
        if d == out: ds[:] = [x for x in ds if x not in ('.git', '.venv', 'build', 'data', 'MicroJet.app', '.download')]   # what was built or loaded there stays
        have |= {os.path.relpath(os.path.join(d, x), out) for x in fs}
    for f in have - set(want):
        if f.endswith(TEXT[:-1]) or '.' not in os.path.basename(f): os.remove(f'{out}/{f}')
    for f in want: os.makedirs(os.path.dirname(f'{out}/{f}') or '.', exist_ok=True); subprocess.check_call(['cp', '-cp', f, f'{out}/{f}'])
    n = sum(os.path.getsize(f) for f in want); print(f'{len(want)} files, {n / 1e6:.1f} MB; largest:', sorted(((round(os.path.getsize(f) / 1e6, 1), f) for f in want), reverse=True)[:5])
def parts(files, name, limit, xz):
    """one or more archives below the limit GitHub sets for one file (2 GB)"""
    out, cur, size = [], [], 0
    for f in files:
        s = os.path.getsize(f)
        if cur and size + s > limit: out.append(cur); cur, size = [], 0
        cur.append(f); size += s
    out.append(cur); names = []
    for i, l in enumerate(out):
        n = f'{name}-{i + 1}.tar' + ('.xz' if xz else ''); p = f'{ROOT}/build/release/{n}'; open(p + '.list', 'w').write('\n'.join(l) + '\n')
        subprocess.check_call(['nice', 'bsdtar', '--no-xattrs', '--no-mac-metadata', '--uid', '0', '--gid', '0', '--uname', '', '--gname', ''] + (['--options', 'xz:compression-level=3,xz:threads=6'] if xz else []) + ['-c' + ('J' if xz else '') + 'f', p, '-T', p + '.list']); os.remove(p + '.list'); names.append(n)
        print(n, len(l), 'files', round(os.path.getsize(p) / 1e6), 'MB', flush=True); assert os.path.getsize(p) < 2 ** 31 - 1
    return names
def assets(which):
    os.makedirs('build/release', exist_ok=True); ship = ROOT + '/build/release/tree'
    if 'app' in which:
        os.chdir('build/repo/MicroJet'); os.makedirs('build', exist_ok=True); subprocess.check_call(['codesign', '--verify', '--strict', 'MicroJet.app'])
        l = [f for d in ('MicroJet.app', 'src/render/shaders', 'docs') for f in walk(d)] + ['src/render/ShaderTypes.h', 'LICENSE', 'NOTICE.md', 'README.md', 'assets/brand/microjet-logo-white.svg', 'assets/brand/microjet-logo-dark.svg']
        l += [f for f in walk('aircraft') if f.endswith(('.xml', '.json', '.csv')) and os.path.exists(f'{ROOT}/build/ship/MicroJet/{f}')]
        parts(l, 'app', 1.9e9, True); os.chdir(ROOT)
    if 'core' in which:
        shutil.rmtree(ship, ignore_errors=True); subprocess.check_call(['tools/ship_pad.sh', ship, 'data/world_start'], env=dict(os.environ, RAW='1'), stdout=subprocess.DEVNULL); os.chdir(ship)
        core = [f for f in walk('aircraft')] + [f for f in walk('data/cache')]; parts(core, 'core', 3.2e9, True); os.chdir(ROOT); shutil.rmtree(ship)
    if 'planes' in which or 'land' in which:
        shutil.rmtree(ship, ignore_errors=True); subprocess.check_call(['tools/ship_pad.sh', ship], stdout=subprocess.DEVNULL); os.chdir(ship)
        if 'planes' in which: parts(list(walk('aircraft')) + list(walk('data/cache')), 'planes', .8e9, False)
        if 'land' in which: parts(list(walk('data/world')), 'land', 1.4e9, False)
        os.chdir(ROOT); shutil.rmtree(ship)
    if 'small' in which:                                                    # what tools/ship_pad.sh makes for a phone
        shutil.rmtree(ship, ignore_errors=True); subprocess.check_call(['tools/ship_pad.sh', ship], env=dict(os.environ, KIND='iphone'), stdout=subprocess.DEVNULL); os.chdir(ship)
        parts(list(walk('aircraft')) + list(walk('data')), 'small', 1.2e9, False); os.chdir(ROOT); shutil.rmtree(ship)
    for n, d in (('starter', 'data/world_start'), ('alps', 'data/world_pad')):
        if n in which:
            t = f'{ROOT}/build/release/w/data'; shutil.rmtree(os.path.dirname(t), ignore_errors=True); os.makedirs(t); subprocess.check_call(['cp', '-Rc', d, t + '/world']); os.chdir(os.path.dirname(t))
            parts(list(walk('data/world')), n, 1.95e9, False); os.chdir(ROOT); shutil.rmtree(os.path.dirname(t))
    lines = []
    for f in sorted(os.listdir('build/release')):
        if f.endswith(('.tar', '.xz', '.zip')):
            h = hashlib.sha256()
            with open('build/release/' + f, 'rb') as g:
                while b := g.read(1 << 24): h.update(b)
            lines.append(f'{f} {os.path.getsize("build/release/" + f)} {h.hexdigest()}')
    open('build/release/parts.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
if __name__ == '__main__': repo() if sys.argv[1] == 'repo' else assets(sys.argv[2:] or ['app', 'planes', 'land', 'small', 'core', 'starter', 'alps'])
