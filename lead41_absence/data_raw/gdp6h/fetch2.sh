#!/bin/bash
# Sequential (one request at a time, as the AOML ERDDAP asks) fetch of:
# 1) per-drifter death type (typedeath) for all GDP drifters; 2) daily positions north of 5N in the western/central IO.
cd "$(dirname "$0")"
B="https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv"
[ -s gdp_typedeath.csv ] || curl -sS -g --retry 2 --max-time 3000 -o gdp_typedeath.csv "$B?ID,typedeath&distinct()"
for y0 in 2005 2010 2015 2020; do y1=$((y0+5)); f=gdp_north_${y0}_${y1}.csv
  [ -s $f ] && grep -q Z $f && continue
  curl -sS -g --retry 2 --max-time 3000 -o $f "$B?ID,time,latitude,longitude,drogue_lost_date&latitude%3E=4.5&latitude%3C=30&longitude%3E=38&longitude%3C=100&time%3E=${y0}-01-01&time%3C${y1}-01-01&orderByClosest(%22ID,time/1day%22)"
done
echo finished
