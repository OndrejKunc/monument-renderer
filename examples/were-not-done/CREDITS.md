# We’re Not Done II

The original recording and lyric sheet are external inputs. See [the build guide](README.md).

## Geometry and data

- [Oliver Laric, Three D Scans](https://threedscans.com/) provided the original surface geometry for the [Minerva of Arezzo](https://threedscans.com/museo-archeologico-nazionale/athena/) in the opening, [Penelope](https://threedscans.com/vienna/penelope/) and the [Seated Sphinx with Griffin Head](https://threedscans.com/uncategorized/seated-sphinx-with-griffin-head/) at the Greek temple. The meshes in this project are simplified and have new materials and precomputed occlusion. The source manifest in [assets/origins.json](assets/origins.json) identifies the individual objects, including unused tests. See [Three D Scans on Hugging Face](https://huggingface.co/datasets/alecjacobson/threedscans).
- Made with [Natural Earth](https://www.naturalearthdata.com/). Its [public domain vectors](https://www.naturalearthdata.com/about/terms-of-use/) were projected, simplified and extruded for the bronze medallion. The medallion is a geographical motif with no internal political boundaries.
- The [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) dataset by Mapzen was accessed on 26 December 2026 for the Mont Blanc sequence, the Glenfinnan crossing, the Norwegian fjord and the topographic relief on the medallion. Norway terrain data © Kartverket under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The fjord has adjusted scale and snow cover. Europe terrain data produced using Copernicus data and information funded by the European Union - EU-DEM layers. Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. See [source acknowledgments](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). The height field was resampled and its relief enhanced for the camera.
- The Paris street plan, water, elevations and building outlines are based on [BD TOPO®](https://www.data.gouv.fr/datasets/bd-topo-r), © IGN France, accessed 26 December 2026 via the [Géoplateforme](https://cartes.gouv.fr/rechercher-une-donnee/dataset/IGNF_BD-TOPO) under the [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/). The extract was simplified and reprojected. Roofs, architectural ornament, windows, individual lights and vehicles are artistic interpretations.
- A [Milanese or Brescian fluted close-helmet](https://www.metmuseum.org/art/collection/search/26432) in the Metropolitan Museum of Art informed the sculpted visor, comb and engraved steel. The ranks and their heraldry are imaginary. The proportions of the ship hulls and yards draw on the [Viking Ship Museum’s Skuldelev 2 reconstruction](https://www.vikingeskibsmuseet.dk/en/professions/boatyard/experimental-archaeological-research/ship-reconstruction/skuldelev-2/).
- The [UK Parliament description of the Great Clock](https://www.parliament.uk/about/living-heritage/building/palace/big-ben/facts-figures/) informed the dial proportions. Architecture, vehicles and events throughout the film are artistic interpretations.

The Berlin sequence takes the overall proportions of the [Brandenburg Gate](https://www.visitberlin.de/en/brandenburg-gate) and [Grenzmauer 75 sections](https://www.berlin.de/landesdenkmalamt/denkmale/highlight-berliner-mauer/aufbau-und-entwicklung/) from the city’s historical descriptions. The horse heads on the quadriga adapt a Three D Scans study in the source manifest. The breach, falling concrete and street celebration compress events into a visual metaphor. The rose and the three square-riggers are original designs.

Locomotive 103 is a fictional later express with running gear inspired by the 4-6-2 [Pacific](https://collection.sciencemuseumgroup.org.uk/objects/co8052657/london-north-eastern-railway-steam-locomotive-flying-scotsman). The film evokes the steam era.

The Venetian set uses the [two frontages of the Palazzo Ducale](https://www.venice-travel-guide.com/tourist-attractions/monuments-museums/palazzo-ducale) and the [height of the Campanile](https://en.wikipedia.org/wiki/St_Mark%27s_Campanile) as references. The city layout uses Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The [planar extract](assets/lagoon-plan.npz) is available under the same license. See [the data notice, distribution checklist and methods](assets/lagoon-credits.md). Elevation, facades and the skyline are artistic interpretations. A [photograph from the basin](https://www.cruisecritic.com/articles/top-10-ancient-historic-sites-in-the-eastern-mediterranean) informed the camera position. All pixels in these shots come from geometry, shading, atmosphere and light computed for each frame.

The dimensions of the [Arc de Triomphe](https://www.paris-arc-de-triomphe.fr/var/cmn_inter/storage/original/application/8b8758daa9afa0ce5606f26088e0b928.pdf) and the [twelve avenues](https://parisjetaime.com/eng/article/mythical-paris-a894) inform the Place de l’Étoile sequence. The avenue plan is adapted from the IGN survey above. The rally, projection and lighting are original choreography.

The wafer scene uses the wafer diameter and motion described in the [ASML TWINSCAN overview](https://www.asml.com/en/news/press-releases/2001/new-asml-twinscan-at850b-joins-family-of-high-resolution-lithography-systems) as starting points. The equipment design is original. The lit exposure, chip and coloured paths visualize invisible processes.

The [ESA historical archive](https://historicalarchives.esa.int/hermes) and [ESA's account of the Hermes programme](https://www.esa.int/articles/about-us/who-we-are/history/history-hermes-spaceplane-1987) supplied the historical idea behind the hangar sequence. The programme ended in 1992. Hermes II is our fictional spaceplane, from its original wing profile to the cockpit and orbital sequences.

## Type

- [Cinzel](https://github.com/google/fonts/tree/main/ofl/cinzel) for dimensional lettering and clock numerals, distributed under the [SIL Open Font License](assets/type/cinzel-OFL.txt).
- [Barlow Condensed](https://github.com/google/fonts/tree/main/ofl/barlowcondensed) for the video lyrics, distributed under the [SIL Open Font License](assets/type/barlowcondensed-OFL.txt).

## Surfaces and lighting

Powered by [Poly Haven](https://polyhaven.com/). Its [CC0 assets](https://polyhaven.com/license) supply relief, roughness, reflectance variation and directional HDR lighting for the renderer. The original source files are cached locally. Run `python src/optics.py fetch` to prepare them.

### Materials

- [Marble Rock 02](https://polyhaven.com/a/marble_rock_02) by Amal Kumar
- [Sandstone Cracks](https://polyhaven.com/a/sandstone_cracks) by Rob Tuytel
- [Concrete Wall 005](https://polyhaven.com/a/concrete_wall_005) by Dario Barresi, Dimitrios Savva
- [Old Sandstone 02](https://polyhaven.com/a/old_sandstone_02) by Dimitrios Savva
- [Rusty Metal 04](https://polyhaven.com/a/rusty_metal_04) by Amal Kumar
- [Metal Plate 02](https://polyhaven.com/a/metal_plate_02) by Rob Tuytel
- [Rusty Metal 03](https://polyhaven.com/a/rusty_metal_03) by Amal Kumar
- [Weathered Brown Planks](https://polyhaven.com/a/weathered_brown_planks) by Dimitrios Savva, Rico Cilliers
- [Knitted Fleece](https://polyhaven.com/a/knitted_fleece) by Rico Cilliers, colormass
- [Poly Wool Herringbone](https://polyhaven.com/a/poly_wool_herringbone) by Rico Cilliers, colormass
- [Leather White](https://polyhaven.com/a/leather_white) by Rob Tuytel
- [Asphalt Track](https://polyhaven.com/a/asphalt_track) by Dimitrios Savva
- [Mossy Rock](https://polyhaven.com/a/mossy_rock) by Rob Tuytel
- [Rock Face 03](https://polyhaven.com/a/rock_face_03) by Dario Barresi, Rico Cilliers
- [White Plaster Rough 01](https://polyhaven.com/a/white_plaster_rough_01) by Rob Tuytel
- [Polar Fleece](https://polyhaven.com/a/polar_fleece) by Rico Cilliers, colormass

### Light probes

- [Studio Kontrast 03](https://polyhaven.com/a/studio_kontrast_03) by Grzegorz Wronkowski
- [Industrial Workshop Foundry](https://polyhaven.com/a/industrial_workshop_foundry) by Dimitrios Savva, Jarod Guest
- [Venice Sunrise](https://polyhaven.com/a/venice_sunrise) by Greg Zaal, Rico Cilliers
- [Hangar Interior](https://polyhaven.com/a/hangar_interior) by Dimitrios Savva, Jarod Guest
- [Zwartkops Curve Sunset](https://polyhaven.com/a/zwartkops_curve_sunset) by Dimitrios Savva, Jarod Guest
- [Qwantani Sunset (Pure Sky)](https://polyhaven.com/a/qwantani_sunset_puresky) by Greg Zaal, Jarod Guest
- [Qwantani Dusk 1 (Pure Sky)](https://polyhaven.com/a/qwantani_dusk_1_puresky) by Greg Zaal, Jarod Guest
- [Kloofendal Overcast (Pure Sky)](https://polyhaven.com/a/kloofendal_overcast_puresky) by Greg Zaal
- [Kiara 9 Dusk](https://polyhaven.com/a/kiara_9_dusk) by Greg Zaal
- [Monochrome Studio 02](https://polyhaven.com/a/monochrome_studio_02) by Grzegorz Wronkowski

### Architecture and vessels

- The monuments by the Colosseum are modelled from the proportions in [Platner & Ashby, A Topographical Dictionary of Ancient Rome, 1929](https://penelope.uchicago.edu/Thayer/E/Gazetteer/Places/Europe/Italy/Lazio/Roma/Rome/_Texts/PLATOP%2A/Arcus_Constantini.html). The [Parco archeologico del Colosseo](https://colosseo.it/en/southern-ambulatories/) documents the gaps and restorations of the outer ring. Both monuments are freely staged in a compressed park landscape. Inscriptions, reliefs and lettering are artistic reconstructions.
- The [replica of L’Hermione](https://fregate-hermione.com/en/lhermione/) informed the three-masted vessel. All rigging, sails and fittings are drawn in 3D.
- The London sequence draws on the [Great Clock facts](https://www.parliament.uk/about/living-heritage/building/palace/big-ben/facts-figures/great-clock-facts/) from the UK Parliament and the [Wren office drawings](https://www.stpauls.co.uk/wren-office-drawings) from St Paul’s Cathedral. The cityscape, clock time, light and events are staged for the music.
- The west rose and the celestial compass are original designs. The stars and compass are a visual transition between the Gothic and maritime sequences.
- The Breton lighthouse silhouette borrows proportions from [Phare des Pierres Noires](https://www.dirm.nord-atlantique-manche-ouest.developpement-durable.gouv.fr/phare-des-pierres-noires-a94.html). The structures, optics, shore rock, costume, ships and spray are procedural.
- The horizontal engine is an original compound of period designs, with reference to the [Power Hall in Manchester](https://blog.scienceandindustrymuseum.org.uk/power-hall-we-need-your-help/) and the [National Trust engine record](https://heritagerecords.nationaltrust.org.uk/HBSMR/MonRecord.aspx?uid=MNA118560). All mechanical motion follows the crank geometry.
- The viaduct geometry uses the 21 spans in the [Highland Historic Environment Record](https://her.highland.gov.uk/monument/MHG17226), the [Historic Environment Scotland listing](https://portal.historicenvironment.scot/apex/f?p=1505%3A300%3A%3A%3A%3A%3AVIEWTYPE%2CVIEWREF%3Adesignation%2CLB310) and the [RailScot technical notes](https://www.railscot.co.uk/locations/G/Glenfinnan_Viaduct/). The river, grade, alignments and forest are staged. No. 103 is an invented Pacific and the engine is a symbol of the steam era.
- Berlin 1989 is a compressed symbolic sequence. The gate, crowd and painted wall were built for this film. The quadriga adapts the [Medici Riccardi horse head](https://threedscans.com/museo-archeologico-nazionale/horse/) from the Museo Archeologico Nazionale, via Three D Scans. The motion of individual falling segments was calculated in Blender with Bullet and saved for playback in Monument.
- The motor race uses five unbranded designs and a fictional circuit with its own grandstands. The starting lights on the visor are reflected from the same scene through a six-face radiance and depth probe.
- The civic rotunda uses a rearranged section of the same IGN Paris street plan. The building, shutters and control sequence are fictional.
- The shipboard display uses the [Natural Earth 1:10m land polygons](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/) clipped to the Strait of Dover. Ranges, contacts and the two vessels are staged. This display has no navigational use.

### Orbital photography

Earth rendered from modified NASA Earth Observatory Blue Marble, Black Marble and GEBCO_08 data (British Oceanographic Data Centre), with geography from [Natural Earth](https://www.naturalearthdata.com/). Urban lighting uses adapted [ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221), Zanaga et al. (2022), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. Atmospheric, cloud and light effects are artistic simulations. No endorsement implied.

See [source layers and transformations](assets/terra-credits.md) for all credits.

### Place Charles de Gaulle

The monument, processions, friezes and concert staging are interpretations. The [Centre des monuments nationaux](https://www.paris-arc-de-triomphe.fr/en/discover/the-sculpted-groups) and [IREM Nantes](https://irem.univ-nantes.fr/wp-content/uploads/2022/07/arc-de-triomphe-demarche.pdf) informed the sculptural programme and arch geometry. Small details adapt the Athena and Horse studies credited above. Street footprints and avenue bearings use the credited IGN data.

### Flight

The European spaceplane is a fictional successor to [Hermes](https://historicalarchives.esa.int/hermes), built for this film. Doors, equipment, vehicle geometry, launch and orbital flight are imagined. The doors move at an accelerated rate for the cut.

### Launch and station

The four-booster staging draws on the arrangement described by [ESA at Europe’s Spaceport](https://www.esa.int/Enabling_Support/Space_Transportation/Ariane/Assembling_the_first_Ariane_6_with_four_boosters_at_Europe_s_Spaceport). The launch vehicle, spaceplane, gantry, island landscape, Aurora satellite, station and pressure suit were designed for the song. The ascent condenses multiple phases of flight into seconds. The lights on Earth, the reflected view in the astronaut’s visor and the orbital encounter are simulated in Monument.

### Delivery

The 30-second cut uses the same recording and a shorter instrumental ending. Its selection of shots omits the Venice set. The longer film includes Venice. See the [map notice](assets/lagoon-credits.md) and the separate planar extract in this directory before sharing it.
