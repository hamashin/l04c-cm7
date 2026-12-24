#!/usr/bin/env python3
"""Remove phone / GPS / leftover apps from a CM7 elini zip.

usage: make_lite.py IN.zip OUT.zip
"""
import sys, zipfile
APPS = """Phone Mms Stk VoiceDialer CMStats CMUpdateNotify Protips Pacman LiveWallpapers
LiveWallpapersPicker MagicSmokeWallpapers VisualizationWallpapers Androidian Cyanbread ThemeChooser""".split()
FILES = ['system/bin/' + b for b in 'rild qmuxd netmgrd port-bridge wiperiface rmt_storage tsdown'.split()]
GPS = ['system/lib/hw/gps.default.so', 'system/lib/hw/gps.goldfish.so', 'system/etc/gps.conf', 'system/etc/permissions/android.hardware.location.gps.xml']
DROP = {f'system/app/{a}.apk' for a in APPS} | set(FILES) | set(GPS)
src, dst = sys.argv[1:3]
n = 0
with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as b:
    for i in a.infolist():
        # the old signature no longer matches; CWM does not need it
        if i.filename in DROP or i.filename in ('META-INF/MANIFEST.MF', 'META-INF/CERT.SF', 'META-INF/CERT.RSA', 'META-INF/com/android/otacert'):
            n += 1; print('drop', i.filename); continue
        d = a.read(i.filename)
        z = zipfile.ZipInfo(i.filename, (2008, 2, 29, 0, 0, 0)); z.external_attr = i.external_attr
        z.compress_type = i.compress_type
        b.writestr(z, d)
print('dropped', n)
