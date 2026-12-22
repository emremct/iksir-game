#!/bin/zsh
# bakes every zone one after another (they share the GPU)
setopt pipefail; cd "$(dirname $0)/.."; B=${BLENDER:-/opt/homebrew/bin/blender}
Z=(class hall kantin outside probe pano); [ $# -gt 0 ] && Z=($@)
for z in $Z; do s=${SPP:-1024}; [ $z = pano ] && s=64; $B -b -P art/school.py -- $z $s 2>&1 | grep -E "TILE|BAKED|PROBE|PANO|Error|Traceback" ; echo "$z done $(date +%T)"; done
