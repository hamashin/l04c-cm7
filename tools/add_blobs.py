#!/usr/bin/env python3
"""Put the vendor files of your own L-04C into the ROM zip.

usage:
  python add_blobs.py ROM-noblobs.zip OUT.zip                 (pull from the connected phone with adb)
  python add_blobs.py ROM-noblobs.zip OUT.zip --system DIR    (use a copy of the stock /system made earlier)

Needs Python 3.8+ only. The phone is read, never written to.
"""
import argparse, hashlib, json, os, subprocess, sys, tempfile, urllib.request, zipfile

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('rom'); ap.add_argument('out')
ap.add_argument('--system', help='folder that holds bin, lib, etc of the stock /system')
ap.add_argument('--adb', default='adb')
ap.add_argument('--blobs', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blobs.json'))
ap.add_argument('--allow-mismatch', action='store_true', help='accept files that differ from the tested version')
a = ap.parse_args()
US = 'META-INF/com/google/android/updater-script'
GUARD = b'abort("Vendor files are missing. Run add_blobs.py on this zip first.");\n'

def adb(*args):
    return subprocess.run([a.adb, *args], stdin=subprocess.DEVNULL, capture_output=True, text=True)

if os.path.abspath(a.rom) == os.path.abspath(a.out): sys.exit('ROM and OUT must be different files')
if not a.system:
    try: dev = adb('shell', 'getprop', 'ro.product.device').stdout.strip()
    except FileNotFoundError: sys.exit('adb was not found. Use --adb PATH or --system DIR')
    if dev != 'elini': sys.exit(f'No L-04C (elini) found with adb. Got: {dev!r}')

with zipfile.ZipFile(a.rom) as z:
    if not z.read(US).startswith(GUARD): sys.exit('This is not a "noblobs" zip')
blobs = json.load(open(a.blobs)); got = {}; bad = []
with tempfile.TemporaryDirectory() as tmp:
    for n, e in enumerate(blobs, 1):
        p = e['path']; q = e.get('from', p)
        try:
            if 'url' in e:
                d = urllib.request.urlopen(e['url'], timeout=60).read()
            elif a.system:
                d = open(os.path.join(a.system, *q.split('/')[1:]), 'rb').read()
            else:
                t = os.path.join(tmp, 'f'); r = adb('pull', '/' + q, t)
                if r.returncode: raise OSError((r.stdout + r.stderr).strip())
                d = open(t, 'rb').read(); os.remove(t)
        except OSError as x:
            bad.append(f'{p}: missing ({x})'); continue
        if hashlib.sha256(d).hexdigest() != e['sha256']:
            if not a.allow_mismatch or 'url' in e: bad.append(f'{p}: differs from the tested version'); continue
            print('warning: differs from the tested version:', p)
        got[p] = d
        print(f'\r{n}/{len(blobs)}', end='', flush=True)
print()
if bad:
    print('\n'.join(bad)); sys.exit(f'{len(bad)} problem(s). No zip was written.')

part = a.out + '.part'
with zipfile.ZipFile(a.rom) as src, zipfile.ZipFile(part, 'w', zipfile.ZIP_DEFLATED) as dst:
    for i in src.infolist():
        d = src.read(i.filename)
        if i.filename == US: d = d[len(GUARD):]
        z = zipfile.ZipInfo(i.filename, i.date_time); z.external_attr = i.external_attr; z.compress_type = i.compress_type
        dst.writestr(z, d)
    for p, d in got.items():
        z = zipfile.ZipInfo(p, (2008, 2, 29, 0, 0, 0)); z.compress_type = zipfile.ZIP_DEFLATED; z.external_attr = 0o644 << 16
        dst.writestr(z, d)
os.replace(part, a.out)
print('OK:', a.out, 'SHA-256', hashlib.sha256(open(a.out, 'rb').read()).hexdigest())
