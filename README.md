# The Long Road

A personal walking tracker: your Walking + Running Distance (km) from Apple Health, shown as Frodo's journey from Bag End to Mount Doom (63 stops, 2,863 km, following the books). All art and text are original.

- `index.html` is the app (served by GitHub Pages). An Apple Shortcut opens it as `https://audiolarx2.github.io/long-road/?km=<total>`.
- `source/` holds the editable parts: `route.js` (stops, km, descriptions, scenery) and `src.html`. Run `python3 build.py` inside `source/` to rebuild, then copy `site/index.html` up.
