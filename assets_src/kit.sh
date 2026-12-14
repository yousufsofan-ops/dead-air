#!/bin/bash
# usage: ./kit.sh <module> [more modules] [only=piece] [ao] [export]   -> log printed, sheets at previews/<module>.png
cd "$(dirname "$0")"; ./run_bl.sh build_kit.py "$1_log.txt" "$@"
