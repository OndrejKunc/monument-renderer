# Shared film assets

These modules belong to the productions. The installed `monument` package has no dependency on this directory. Import `filmkit` from the parent directory when a new shot needs one of these looks. Each film owns its camera, clock, output and cache.

| Resource | Use |
| --- | --- |
| [galaxy.atlas(cache)](galaxy.py) | A procedural barred spiral. Pass the film’s own cache directory. The four channels encode two stellar populations, dust and nebulae. |
| [preview.material_library](preview.py) | A callback for `Program(material_library=...)` with 16 surface layers and 10 light probes. |
| [preview.earth_texture()](preview.py) | An equirectangular colour and cloud map, generated from coastlines with a fixed seed. |
| [preview.globe()](preview.py) | The packed orbital atlas for the Earth shaders in the first-contact film. It uses that production’s atmospheric scattering helper. |

The renderers use the checked-in [small arrays](assets) offline. [Poly Haven](https://polyhaven.com/license) supplies the CC0 materials and probes. The world and Europe masks use [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) coastlines and settlements. Colours, weather and terrain in the previews are procedural.

Maintainers can regenerate the arrays with [surfaces.py](tools/surfaces.py) and [coasts.py](tools/coasts.py) using the existing local source libraries from We’re Not Done. Install its production dependencies first. A change to a baked field also needs a fresh cache name or an explicit local rebuild.
