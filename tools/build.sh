#!/bin/bash
cd /cm7; export CC=gcc-4.4 HOST_CC=gcc-4.4; export USER=build LANG=C
. build/envsetup.sh >/dev/null 2>&1; lunch cyanogen_elini-eng || exit 9
[ -n "$1" ] && exec make "$@"
