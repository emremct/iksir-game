#!/bin/zsh
# Runs every test file at the same time, about 75 seconds in all. Logs go to the folder given, or to a new one.
cd ${0:A:h}/..; G=${GODOT:-/Applications/Godot.app/Contents/MacOS/Godot}; L=${1:-$(mktemp -d)}
for f in test/test_*.gd; do n=${f:t:r}; $G --path . --resolution 1280x720 --audio-driver Dummy -s addons/gut/gut_cmdln.gd -gselect=$n.gd -gexit > $L/$n.log 2>&1 & done; wait
for f in test/test_*.gd; do n=${f:t:r}; echo "$n: $(grep -E 'passed\.|All tests passed' $L/$n.log | sed 's/\x1b\[[0-9;]*m//g' | tr '\n' ' ')"; grep -E "\[Failed\]|SCRIPT ERROR|Parse Error" $L/$n.log; done; echo "logs: $L"
