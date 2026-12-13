#!/bin/bash
# usage: run_bl.sh <script.py> <log> [args...]  -- runs Store Blender headless, waits for DONE/FAIL in the log
s="$1"; lg="$2"; shift 2; rm -f "$lg"
a=""; for x in "$@"; do a="$a,'$x'"; done
powershell.exe -NoProfile -Command "Start-Process 'shell:AppsFolder\BlenderFoundation.Blender_ppwjx1n5r4v9t!BLENDER' -ArgumentList '--background','--python','\"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\\$s\"','--'$a"
n=0; until grep -q "DONE\|FAIL" "$lg" 2>/dev/null || [ $n -gt 100 ]; do sleep 3; n=$((n+1)); done; cat "$lg"
