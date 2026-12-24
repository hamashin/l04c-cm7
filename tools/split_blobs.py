#!/usr/bin/env python3
"""Split vendor files out of a complete ROM zip.

usage: split_blobs.py FULL.zip LIST.txt NOBLOBS.zip blobs.json
LIST.txt: one path per line (system/...). blobs.json holds only paths and SHA-256 values.
"""
import hashlib, json, sys, zipfile
# files that live somewhere else on the stock system
MOVED = {'system/etc/firmware/BCM4325D1_004.002.004.0262.0279.hcd': 'system/bin/BCM4325D1_004.002.004.0262.0279.hcd'}
CAMERA = 'system/lib/liboemcamera.so'
CAMERA_URL = 'https://raw.githubusercontent.com/y10g/android_device_lge_elini/21faaafcd0c92867b7846b3720b5070015710f03/prebuilt/liboemcamera.so'
US = 'META-INF/com/google/android/updater-script'
GUARD = b'abort("Vendor files are missing. Run add_blobs.py on this zip first.");\n'
full, lst, out, js = sys.argv[1:5]
want = {l.strip() for l in open(lst) if l.strip()} | {CAMERA}
blobs = []
with zipfile.ZipFile(full) as a, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as b:
    for i in a.infolist():
        d = a.read(i.filename)
        if i.filename in want:
            e = {'path': i.filename, 'sha256': hashlib.sha256(d).hexdigest()}
            if i.filename == CAMERA: e['url'] = CAMERA_URL
            if i.filename in MOVED: e['from'] = MOVED[i.filename]
            blobs.append(e); continue
        if i.filename == US: d = GUARD + d
        z = zipfile.ZipInfo(i.filename, i.date_time); z.external_attr = i.external_attr; z.compress_type = i.compress_type
        b.writestr(z, d)
json.dump(sorted(blobs, key=lambda e: e['path']), open(js, 'w'), indent=1)
print('vendor files split out:', len(blobs))
