# The family archive's catalog

One JSON file per item, named by its id (`sefer-zikaron-1932.json`). The archive review writes these
once an item passes; an editor can also add or fix one by hand. `_build/archive.py` reads them and
builds `family-archive.html` and `assets/js/archive-data.js`. The format is described at the top of
`_build/archive.py`. This folder is not published; only the catalog the build makes from it is.
