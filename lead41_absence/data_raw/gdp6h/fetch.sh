#!/bin/bash
# Fetch NOAA GDP 6-hourly QC positions (ERDDAP, AOML) for the Indian Ocean box, one year per file.
y=$1; D=$(dirname "$0"); f=$D/gdp6h_$y.csv
[ -s "$f" ] && tail -1 "$f" | grep -q Z && exit 0
curl -sS -g --retry 3 --max-time 1500 -o "$f.part" "https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude&latitude%3E=-50&latitude%3C=30&longitude%3E=15&longitude%3C=130&time%3E=${y}-01-01&time%3C$((y+1))-01-01" && mv "$f.part" "$f"
