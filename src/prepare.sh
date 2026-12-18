#!/usr/bin/env bash
set -euo pipefail
mkdir -p data/relief demo/cache media checks
fetch(){
    test -s "$1" && return 0
    curl -fsSL --max-time 150 --retry 4 "$2" -o "$1.tmp" && mv "$1.tmp" "$1"
}
fetch data/land.zip https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip
fetch data/Asia.zip https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_as_shp.zip
for x in 100 110 120; do
    for y in 30 40; do
        fetch "data/o${x}_$y.tif" "https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_${x}E_${y}Nv1_4_2021.tif" &
    done
    wait
done
if ! test -f data/rivers.geojson; then
 ogr2ogr -f GeoJSON -select HYRIV_ID,NEXT_DOWN,MAIN_RIV,DIS_AV_CMS,DIST_DN_KM,UPLAND_SKM -spat 101 26 123.9 34.5 -where 'UPLAND_SKM>4000' data/rivers.geojson /vsizip/$PWD/data/Asia.zip/HydroRIVERS_v10_as_shp/HydroRIVERS_v10_as.shp
fi
# Geographic raster: 1 unit = 250 m at 30 degrees north
export GDAL_CACHEMAX=256
crs='+proj=eqc +lon_0=113.33 +lat_0=30.2 +lat_ts=30 +datum=WGS84 +units=m +no_defs'
warp=(-t_srs "$crs" -te -976125 -320125 976125 320125 -tr 250 250 -overwrite)
relief(){
  for x in $(seq 402 431); do
    for y in $(seq 205 215); do
        fetch data/relief/${x}_$y.tif "https://s3.amazonaws.com/elevation-tiles-prod/geotiff/9/$x/$y.tif" &
        while test "$(jobs -rp|wc -l)" -ge 7; do wait -n; done
    done
  done
  wait
  test "$(ls data/relief/*.tif|wc -l)" = 330
  gdalbuildvrt -q -overwrite data/h.vrt data/relief/*.tif
  gdalwarp -q "${warp[@]}" -ot Float32 -r average data/h.vrt data/d.tif
}
relief &
pid=$!
gdalbuildvrt -q -overwrite -srcnodata 255 data/o.vrt data/o*.tif
gdalwarp -q "${warp[@]}" -r average -srcnodata 255 -dstnodata 0 -ot Byte data/o.vrt data/w.tif
ogr2ogr -overwrite -f GPKG -t_srs "$crs" -clipsrc 103 27 124 34 data/coast.gpkg /vsizip/$PWD/data/land.zip
gdal_rasterize -q -burn 0 -init 1 -ot Byte -te -976125 -320125 976125 320125 -tr 250 250 data/coast.gpkg data/sea.tif
wait "$pid"
if test -f src/inputs.sha256;then sha256sum --check --quiet src/inputs.sha256;else sha256sum data/{Asia,land}.zip data/o*.tif data/relief/*.tif > data/inputs.sha256;fi
