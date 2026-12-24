#!/usr/bin/env python3
"""CM7 (gingerbread) source fetcher. A small replacement for the old `repo` tool.

usage: sync.py MANIFEST DEST [jobs] [--only-github]
"""
import os, shutil, subprocess, sys, time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

args = [a for a in sys.argv[1:] if not a.startswith('--')]
only_gh = '--only-github' in sys.argv
man, dest = args[0], os.path.abspath(args[1])
jobs = int(args[2]) if len(args) > 2 else 6
root = ET.parse(man).getroot()
default = root.find('default').get('revision')
env = dict(os.environ, GIT_TERMINAL_PROMPT='0')

def url(p):
    n = p.get('name')
    if p.get('remote') == 'aosp':
        return 'https://android.googlesource.com/' + n
    return 'https://github.com/' + n.replace('CyanogenMod/', 'LineageOS/', 1) + '.git'

def one(p):
    path = os.path.join(dest, p.get('path')); rev = p.get('revision') or default
    ref = rev if rev.startswith('refs/') or len(rev) == 40 else 'refs/heads/' + rev
    stamp = os.path.join(path, '.git', 'sync_ok')
    if os.path.exists(stamp) and open(stamp).read() == ref:
        return p, True, 'cached'
    msg = ''
    for i in range(4):
        os.makedirs(path, exist_ok=True)
        def g(*a): return subprocess.run(('git', '-C', path) + a, env=env, capture_output=True, text=True)
        if not os.path.isdir(os.path.join(path, '.git')): g('init', '-q')
        r = g('fetch', '-q', '--depth', '1', url(p), ref)
        if r.returncode == 0:
            r = g('checkout', '-q', '-f', 'FETCH_HEAD')
            if r.returncode == 0:
                open(stamp, 'w').write(ref); return p, True, ''
        msg = (r.stderr or '').strip().replace('\n', ' ')[-200:]
        time.sleep(3 * (i + 1))
    return p, False, msg

todo = [p for p in root.findall('project') if not (only_gh and p.get('remote') == 'aosp')]
bad = []
# parents first, so nested projects (a/b inside a) are not disturbed
with ThreadPoolExecutor(jobs) as ex:
    for i, (p, ok, msg) in enumerate(ex.map(one, sorted(todo, key=lambda p: p.get('path').count('/'))), 1):
        if not ok: bad.append((p.get('path'), msg)); print('NG', p.get('path'), msg, flush=True)
        if i % 25 == 0: print(f'{i}/{len(todo)}', flush=True)
for p in todo:
    for c in p.findall('copyfile'):
        s = os.path.join(dest, p.get('path'), c.get('src'))
        if os.path.exists(s):
            d = os.path.join(dest, c.get('dest')); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy(s, d)
print(f'projects={len(todo)} failed={len(bad)}')
sys.exit(1 if bad else 0)
