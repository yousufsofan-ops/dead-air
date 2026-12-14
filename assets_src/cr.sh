#!/bin/bash
# usage: ./cr.sh <kind> [ao] [export]   -> builds cr_<kind>.py, prints the log, sheet at previews/cr_<kind>.png
cd "$(dirname "$0")"; ./run_bl.sh build_cr.py "cr_$1_log.txt" "$@"
