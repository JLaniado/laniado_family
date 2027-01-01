#!/bin/bash
# Rebuild every page of the site from these sources.
#   ./_build/build.sh          pages, family data and the search index
#   ./_build/build.sh --map    also regenerate assets/js/map-data.js (needs Node and
#                              npm install world-atlas@2.0.2 topojson-client@3.1.0
#                              topojson-simplify@3.0.3 d3-geo@3.1.1 in a folder passed as MAPDEPS)
set -e
B="$(cd "$(dirname "$0")" && pwd)"
python3 "$B/patterns.py"
for f in bios1 bios2 pages1 pages2 pages3 pages4 home treepage contribute archive hospital archives stories names search; do
  python3 "$B/$f.py" "$B"
done
if [ "$1" = "--map" ]; then node "$B/mapbuild.mjs" "${MAPDEPS:?set MAPDEPS}" "$B/.."; fi
python3 "$B/stamp.py"   # last: version tags on every page's css and js links
