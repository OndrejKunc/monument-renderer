# Orbit and Earth

## Suggested credit in the video description

Earth rendered from modified NASA Earth Observatory Blue Marble, Black Marble and GEBCO_08 data (British Oceanographic Data Centre), with geography from [Natural Earth](https://www.naturalearthdata.com/). Urban lighting uses adapted [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221), Zanaga et al. (2022), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. Atmospheric, cloud and light effects are artistic simulations. No endorsement implied.

## Source layers

* [NASA Earth Observatory, Earth at Night](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/). The 2016 Black Marble greyscale composites use Suomi NPP VIIRS night observations. Credit Joshua Stevens and Miguel Román, NASA Goddard. The simulation changes intensity, colour, apparent spread and fine structure. The nominal 500 m tiles repeat some samples on that grid.
* [NASA Earth Observatory, Blue Marble Next Generation](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/). The August 2004 MODIS base layer supplies the approximate surface colour. [Blue Marble cloud composite](https://science.nasa.gov/earth/earth-observatory/the-blue-marble-true-color-global-imagery-at-1km-resolution/) by Reto Stöckli, with enhancements by Robert Simmon, supplies a large-scale humidity pattern. We distort that field through a simulated wind field before integrating the cloud volumes. The data cover different dates.
* [NASA Earth Observatory, Jesse Allen, GEBCO_08](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/topography-bathymetry-maps/) from the British Oceanographic Data Centre. The elevation grids were resampled and converted from display levels to approximate heights. [GEBCO conditions](https://www.gebco.net/data-products/gridded-bathymetry/terms-of-use) apply. This artistic model is unsuitable for navigation.
* [NASA media guidance](https://www.nasa.gov/nasa-brand-center/images-and-media/) applies to the NASA sources above. Credit the source and avoid suggesting official sponsorship. The geographic data layers contribute to a new three-dimensional simulation.
* [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) public domain land, lakes, rivers and populated places at 1:10 million. Population and position modulate the broad city glow. Shores and river widths are approximated at the resolution of the atlas.
* [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221), Zanaga et al. (2022), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [WorldCover data access](https://esa-worldcover.org/en/data-access) and [the project's attribution instructions](https://github.com/ESA-WorldCover/esa-worldcover-datasets). We use class 50, built-up areas, from the 1/8-scale overviews of 40 classification tiles. These are filtered, resampled, combined with radiance and modified procedurally. Individual simulated street lights are illustrative.

## Rendering

The renderer samples these arrays on a 6,371 km sphere with elevation relief. Solar transmission and diffuse atmospheric lighting are precomputed numerically for an exponential Rayleigh and aerosol profile with ozone absorption. The diffuse closure draws on [S. Hillaire, A Scalable and Production Ready Sky and Atmosphere Rendering Technique (2020)](https://diglib.eg.org/server/api/core/bitstreams/f17c98cb-60c8-4a58-b459-181dd009ef4e/content). The programme integrates the view ray at render time. Night airglow uses approximate [sodium and oxygen emission heights](https://science.nasa.gov/earth/earth-observatory/airglow-over-the-indian-ocean-147367/). These references provide physical context. Illumination, star positions, clouds and camera effects were composed for the film.

## Rebuild

Activate the film’s virtual environment and run these commands from the film directory. Source files and the 256 MiB atlas stay in the local cache.

```sh
python src/terra_sources.py --fetch
python src/terra_map.py
```

The first command checks source lengths and SHA-256 digests, fetching only missing files. For ESA it requests the exact byte ranges spanning the relevant TIFF directories and compressed overviews. The second command reuses the versioned atlas when present. To force a fresh verification and rebuild, choose a new VERSION in terra_map.py before starting a fresh process. Rendering requires no network access.
