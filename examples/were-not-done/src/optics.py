"""Monument II. PBR cross-polarised materials and radiance probes from Poly Haven.
No background image is mapped to a camera. The HDR fields are functions of direction.
"""

from space import *
from library import PBR, file
import cv2, json, hashlib, os

SURFACES = "marble_rock_02 sandstone_cracks concrete_wall_005 old_sandstone_02 rusty_metal_04 metal_plate_02 rusty_metal_03 weathered_brown_planks knitted_fleece poly_wool_herringbone leather_white asphalt_track mossy_rock rock_face_03 white_plaster_rough_01 polar_fleece".split()
PROBES = "studio_kontrast_03 industrial_workshop_foundry venice_sunrise hangar_interior zwartkops_curve_sunset qwantani_sunset_puresky qwantani_dusk_1_puresky kloofendal_overcast_puresky kiara_9_dusk monochrome_studio_02".split()
CATEGORIES = (
    ("mark strike continent coasts gaze wisdom antique courser armour", 0, 0.21, 0.173),
    (
        "spark steel drive gauge grate rod feed axle cog jam turn flywheel torque2 press weld die switched try keylock automat pulse line current helmet visor shields",
        1,
        0.32,
        0.201,
    ),
    (
        "terrace morning gondola lagoon basilica bell sails order athens via rome lantern tower rail passover",
        2,
        0.51,
        0.193,
    ),
    ("wafer scanner slit die hermes dream threshold grounded hangar bay", 3, 0.63, 0.104),
    ("lights helmet torque dash pass draft bend hub", 4, 0.53, 0.2),
    ("border gate liberty breach freedom block wall open", 8, 0.37, 0.11),
    (
        "supporters anthem chorus scarves circle flags hoist vault voices avenue standards pride chorale radial unity return stand roar crown",
        9,
        0.126,
        0.074,
    ),
    (
        "iron arches standard london contact target sweep watch beacon ministry code window floors",
        8,
        0.31,
        0.116,
    ),
)
SOURCES = {name: (p, e, i) for s, p, e, i in CATEGORIES for name in s.split()}
# Brightest azimuth in cycle coordinates of the HDR fields.
SPOT = [0.875, 0.357, 0.60, 0.593, 0.60, 0.60, 0.594, 0.582, 0.609, 0.388]


def profile(c):
    name = getattr(c, "name", "")
    dark = c.sky[2] < 0.067 or c.interior > 0.5
    probe, energy, ambient = SOURCES.get(name, (1, 0.217, 0.071) if dark else (2, 0.447, 0.217))
    if hasattr(c, "probe"):
        probe, energy, ambient = c.probe
    u = SPOT[probe] - 0.5 - atan2(c.sun[0], c.sun[2]) / tau
    if hasattr(c, "yaw"):
        u = c.yaw
    return (probe, u, energy, ambient)


def path(name, layer, s="2k"):
    return PBR / (name + "_" + layer + "_" + s + (".hdr" if layer == "hdri" else ".jpg"))


def down(data, w):
    if data.shape[1] == w:
        return data
    return cv2.resize(data, (w, data.shape[0] * w // data.shape[1]), interpolation=cv2.INTER_AREA)


def data_map(name, w):
    def layer(k, grey=True):
        f = path(name, k)
        if not f.exists():
            raise FileNotFoundError(f"Run src/optics.py fetch. Missing {f.name}")
        return cv2.resize(
            cv2.imread(str(f), 0 if grey else 1), (w, w), interpolation=cv2.INTER_AREA
        )

    rgb = layer("Diffuse")
    norm = layer("nor_gl", False)
    rough = layer("Rough")
    height = layer("Displacement")

    def balance(x, f):
        g = np.float32(x)
        return (g - g.mean()) * f / max(2.17, float(g.std()))

    # Gently flatten very low-frequency illumination while keeping broad stains intact.
    detail = cv2.resize(
        cv2.resize(rgb, (34, 34), interpolation=cv2.INTER_AREA),
        (w, w),
        interpolation=cv2.INTER_CUBIC,
    )
    albedo = (
        balance(rgb, 34.0)
        + balance(height, 12.4)
        + np.float32(rgb) * 0.561
        - np.float32(detail) * 0.561
    )
    nrm = norm[:, :, 2:0:-1].astype("f") - 127.5
    deriv = np.dstack([cv2.Sobel(height, cv2.CV_32F, 1, 0), -cv2.Sobel(height, cv2.CV_32F, 0, 1)])
    nrm = nrm * 0.967 - deriv * 0.093
    nrm = nrm * min(4.5, max(0.382, 29.4 / max(0.1, nrm.std())))
    gloss = balance(rough, 32.33)
    return np.clip(np.dstack((nrm, albedo, gloss)) + 127.5, 0, 255).astype("uint8")


def radiance(name, w):
    f = path(name, "hdri")
    pic = down(cv2.imread(str(f), -1), w)[:, :, ::-1].astype("f")
    luma = pic @ v([0.2126, 0.7152, 0.0722])
    gain = 0.37 / max(0.067, np.percentile(luma, 67))
    pic *= gain
    brightness = np.maximum(0.00001, pic.max(axis=2))
    peak = 298.0
    clamped = np.minimum(brightness, 11.0) + peak * (
        1.0 - np.exp(-np.maximum(0.0, brightness - 11.0) / peak)
    )
    pic *= (clamped / brightness)[:, :, None]
    return np.concatenate([pic, np.ones(pic.shape[:2] + (1,), "f")], axis=-1).astype("float16")


def sheet(w, light=False):
    maps = PROBES if light else SURFACES
    cache = PBR / (
        "table_%s_%d_%s.bin"
        % (
            "light" if light else "surface",
            w,
            hashlib.sha1(" ".join(maps).encode()).hexdigest()[:10],
        )
    )
    # Mips are laid out in order, and layers in one contiguous block within each mip.
    h = w // 2 if light else w
    bpp = 8 if light else 4
    expected = sum((w >> i) * (h >> i) * bpp * len(maps) for i in range(int(log2(h)) + 1))
    if cache.exists() and cache.stat().st_size == expected:
        return cache
    tmp = cache.with_suffix(".%d.tmp" % os.getpid())
    with tmp.open("wb") as out:
        for i, k in enumerate(maps):
            a = radiance(k, w) if light else data_map(k, w)
            a.tofile(out)
            if light:
                a = a.astype("f")
            offset = 0
            W, H = w, h
            for j in range(int(log2(h))):
                offset += W * H * bpp * len(maps)
                W //= 2
                H //= 2
                a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
                if light and W >= 12:
                    sigma = 0.273 + 0.084 * j
                    ext = cv2.copyMakeBorder(a, 0, 0, 3, 3, cv2.BORDER_WRAP)
                    a = cv2.GaussianBlur(ext, (7, 5), sigma, sigmaY=sigma * 0.73)[:, 3:-3]
                out.seek(offset + W * H * bpp * i)
                a.astype("float16" if light else "uint8", copy=False).tofile(out)
            out.seek(w * h * bpp * (i + 1))
    assert tmp.stat().st_size == expected, (tmp.stat().st_size, expected)
    tmp.replace(cache)
    return cache


def material_library(r, light=False):
    import wgpu as g

    w = 2048 if light or max(r.width, r.height) > 960 else 1024
    w = int(os.environ.get("PBR_SIZE", w))
    h = w // 2 if light else w
    bpp = 8 if light else 4
    d = r.device
    levels = 1 + int(log2(h))
    layers = len(PROBES if light else SURFACES)
    tex = d.create_texture(
        size=(w, h, layers),
        format="rgba16float" if light else "rgba8unorm",
        usage=g.TextureUsage.TEXTURE_BINDING | g.TextureUsage.COPY_DST,
        mip_level_count=levels,
    )
    with sheet(w, light).open("rb") as f:
        for j in range(levels):
            for i in range(layers):
                slab = f.read(w * h * bpp)
                r.queue.write_texture(
                    dict(texture=tex, mip_level=j, origin=(0, 0, i)),
                    slab,
                    dict(bytes_per_row=w * bpp, rows_per_image=h),
                    (w, h, 1),
                )
            w //= 2
            h //= 2
    return tex.create_view(dimension="2d-array")


def fetch():
    from concurrent.futures import ThreadPoolExecutor
    from library import sphere, scan

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(scan, SURFACES))
        list(pool.map(sphere, PROBES))


if __name__ == "__main__":
    import sys

    if "fetch" in sys.argv:
        fetch()
    for w in [1024, 2048]:
        for light in (False, True):
            print(sheet(w, light), flush=True)
