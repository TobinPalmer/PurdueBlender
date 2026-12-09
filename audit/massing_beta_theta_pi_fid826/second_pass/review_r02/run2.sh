#!/bin/bash
cd "$(dirname "$0")"
for g in int2 extra; do /Applications/Blender.app/Contents/MacOS/Blender -b -P render_probes_r02.py -- $g < /dev/null > render_$g.log 2>&1; done
echo DONE2 > render_done2.txt
