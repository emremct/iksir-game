#!/bin/zsh
# Builds the browser version into build/web.
cd ${0:A:h}/..; mkdir -p build/web; touch build/.gdignore
G=${GODOT:-/Applications/Godot.app/Contents/MacOS/Godot}
$G --headless --path . --import 2>&1 | grep -E "ERROR|Parse"
$G --headless --path . --export-release Web build/web/index.html 2>&1 | grep -E "ERROR"
ls -la build/web
