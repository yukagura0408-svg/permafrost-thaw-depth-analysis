#!/bin/bash
set -e
cd "$(dirname "$0")"
for year in $(seq 2005 2015); do
    for var in t2m rsn sd swvl1 swvl2 swvl3 swvl4; do
        "${PYTHON:-python3}" -u 01_download_era5.py "$year" "$var"
        sleep 30
    done
done
