# Venice survey

[Map data © OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
The [planar extract](lagoon-plan.npz) is available under the
[Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The film uses this extract to position scenery. The modeled facades,
roofs, sculptures, boats, wakes and atmospheric effects are artistic interpretations.

## Before publishing the video

Use the following credit in the video description or end credits. Include
the full copyright URL. Offer a free, accessible download of this notice
and the accompanying planar extract under ODbL 1.0. Add the actual download
link at publication. The local project does not upload these files.

> Venice map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright
> Local planar extract under ODbL 1.0, https://opendatacommons.org/licenses/odbl/1-0/

See the [OSMF film and video attribution guidance](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines#TV,_film,_or_video_productions)
and sections 4.3–4.6 of [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Source and reproducibility

The [Overpass API](https://overpass-api.de/api/interpreter) supplied
building footprints, island outlines, waterways, plantings, piers and
footbridges around the historic center on 26 December 2026. The three
data timestamps are 12:21:35, 12:22:35 and 12:23:36 UTC.
[lagoon_map.py](../src/lagoon_map.py) contains the complete queries,
area of interest, tag selection, ring assembly and projection. Run
`python src/lagoon_map.py --fetch` with NumPy and Shapely to request
those timestamps, subject to server history availability. Without a flag,
the command uses the three cached JSON responses. The optional
`--latest` flag deliberately requests updated data.

`lagoon-plan.npz` contains arrays readable with `numpy.load` and
`allow_pickle=False`. All 123,382 vertices are pairs of signed integer
millimetres in a local rotated frame near the Piazzetta. Positive Z faces
out to the lagoon from the Doge's Palace. The 11,207 entries in
`records` store the feature ID (negative for a relation), category as
defined in the script, ring role (+1 for exterior, −1 for interior, 0
for open lines), vertex offset, count, height in centimetres and number
of floors in tenths. A zero in either optional measurement means
unspecified. These coordinates are a stage layout, with no surveyed
elevation datum or navigational precision.

SHA-256 of the supplied file
`043e29b8bf39ae2f0ffc452bb4d1cfc2b84ef13e9fb48ec290e8798e7d576ce3`

## Architectural study

The sculpted figures and skyline were modeled by hand from geometric
primitives. [The basilica's tower account](https://www.basilicasanmarco.it/en/bell-tower/),
[Images of Venice](https://imagesofvenice.com/st-marks-campanile/)
and [views of the gilded vane](https://life-globe.com/en/campanile-st-marks-venice/)
served as visual references. No photographs are mapped onto the buildings
or used as backgrounds.
