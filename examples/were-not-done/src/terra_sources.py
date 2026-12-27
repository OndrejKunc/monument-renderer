"""Input manifest for the orbital Earth atlas. No network during rendering.

Run .venv/Scripts/python.exe src/terra_sources.py --fetch once to populate the
shared project cache. Files with unexpected content are never overwritten.
See assets/terra-credits.md for the creators, provenance and usage notes.
"""

from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
from os import getpid
from pathlib import Path
from urllib.request import Request, urlopen

from space import CACHE

NASA = "https://assets.science.nasa.gov/content/dam/science/esd/eo/"
NE = "https://naturalearth.s3.amazonaws.com/"
ESA = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"


@dataclass(frozen=True)
class Source:
    url: str
    size: int
    digest: str
    prefix: str = ""
    overview: bool = False

    @property
    def path(self) -> Path:
        name = self.prefix + self.url.rsplit("/", 1)[1]
        return CACHE / (name + (".overview" if self.overview else ""))

    def check(self, path: Path):
        if not path.is_file():
            raise FileNotFoundError(f"Missing {path}. Run src/terra_sources.py --fetch first")
        if path.stat().st_size != self.size:
            raise ValueError(f"{path} size differs from the Terra source manifest")
        digest = sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1048576), b""):
                digest.update(chunk)
        if digest.hexdigest() != self.digest:
            raise ValueError(f"Unexpected data for {path}. SHA-256 {digest.hexdigest()}")

    def get(self):
        path = self.path
        if not path.exists():
            part = path.with_suffix(path.suffix + f".{getpid()}.part")
            try:
                req = Request(
                    self.url, headers={"User-Agent": "Terra/1.0 (Earth atlas, data preparation)"}
                )
                if self.overview:
                    req.add_header("Range", f"bytes=0-{self.size - 1}")
                with urlopen(req, timeout=90) as response, part.open("wb") as f:
                    if self.overview and response.status != 206:
                        raise ValueError(f"{path.name} requires HTTP byte-range support")
                    if response.geturl().split(":")[0] != "https":
                        raise ValueError(f"Unexpected redirect while fetching {path.name}")
                    for chunk in iter(lambda: response.read(1048576), b""):
                        f.write(chunk)
                        if f.tell() > self.size:
                            raise ValueError(f"Unexpected length for {path.name}")
                self.check(part)
                if not path.exists():
                    part.replace(path)
            finally:
                part.unlink(missing_ok=True)
        self.check(path)


SOURCES = (
    Source(
        NASA + "images/imagerecords/144000/144897/BlackMarble_2016_3km_gray.jpg",
        3064569,
        "3fbc8aae3529dc1ebfcf3aa9361bd3dfc11d19950a6af6d8ed2df61bd8b0134d",
        "terra_",
    ),
    Source(
        NASA + "images/imagerecords/144000/144897/BlackMarble_2016_C1_gray.jpg",
        19084287,
        "95c448f32e5c42bd4017d1c0394a56a93b77abb449cc1666573495df00f89a58",
        "terra_",
    ),
    Source(
        NASA + "images/imagerecords/144000/144897/BlackMarble_2016_B1_gray.jpg",
        8388924,
        "19a3e114e0a3970577813ff54e81e60fe5f32b6c38148468625a8a02f594a33c",
        "terra_",
    ),
    Source(
        NASA + "images/bmng/bmng-base/august/world.200408.3x21600x10800.jpg",
        21206743,
        "926be7253be90a1fd57071a33afbfe7a712a2dfe0d5b5b4602bc5dfbcfdc2c89",
        "terra_",
    ),
    Source(
        NASA + "images/bmng/topography/gebco_08_rev_elev_21600x10800.jpg",
        14107764,
        "aeecb1d0ae367f836e95f5fec8edcacf37df423f07f9ecaa1739debab8985b58",
        "terra_",
    ),
    Source(
        NASA + "content-feature/bluemarble/images/cloud_combined_2048.jpg",
        829367,
        "daddaad84d7a33bbbc86cdda3f591099f57cee8607b7bcf3b67eb7e4f7a1c793",
        "terra_",
    ),
    Source(
        NASA + "images/bmng/topography/gebco_08_rev_elev_B1_grey_geo.tif",
        14653312,
        "ff5016288d32c927d008432dc7c124cfacef767fe0e89efa21ac987916a94ee9",
        "terra_",
    ),
    Source(
        NASA + "images/bmng/topography/gebco_08_rev_elev_C1_grey_geo.tif",
        27457040,
        "bff26fedae356d08290f15e5e8d455e6c0f830dd20006ebc9ee05a0f22761cce",
        "terra_",
    ),
    Source(
        NE + "10m_physical/ne_10m_land.zip",
        3269070,
        "e547d749445eaa0964aba76738090ec88f5e63c4585122170f98c67a7ea922dc",
    ),
    Source(
        NE + "10m_physical/ne_10m_lakes.zip",
        2349685,
        "0803a06f9c3cb4671d89b68c48b142aad9366ba40f665245e12a913fbc61722a",
    ),
    Source(
        NE + "10m_physical/ne_10m_rivers_lake_centerlines.zip",
        2079507,
        "ded71b01870855ccfe19b51f2ec14c9bb48fae23c0e9f3c11974d426433b5c38",
    ),
    Source(
        NE + "10m_cultural/ne_10m_populated_places_simple.zip",
        652145,
        "2963ee08f7743f13f37d5243acd77a2f7a510e26a36c7e04b920f1b381f2b251",
    ),
)

# Only the initial portion of each cloud-optimized TIFF is needed. It
# contains the 4500 by 4500 classification and its smaller overviews.
# The complete 36000 by 36000 raster is not fetched or used.
WORLD_COVER = (
    ("N39E000", 1874638, "8f3708fa47cdf6bebd60ba3c9cd108504a9d96792618458ba837a664f4035f76"),
    ("N39E003", 290890, "fd9d434480aff97acf732c01fdf5758e0e85474400246e790f088c29f8f378f1"),
    ("N39E006", 867358, "b33008b63989e96c0ff1d6907aa2875161984d88b352f824d7eb4ef211c50041"),
    ("N39E009", 915772, "ed4bd4ee1b2811c31b0b85bca068d29aa3691de47e89b55cbe79b31976cc7a92"),
    ("N39E012", 1400209, "5b826f343bdb3ce59b85f6139e24ab324450d49e8771ecad65505db58613e252"),
    ("N39E015", 2311641, "1ca022407ccee1bf875b0ddd9c44fe7d14d69f2ec4cfa14dc0258ad86b9595d3"),
    ("N39W003", 4357306, "636b82d928f88ac4219938b4bfd21172adaa1d736b092dea8cd1c5a4968e691b"),
    ("N39W006", 3825314, "0ebfec99200b9dfc92e97e6e93c5ef87d476018b3d19d6fb90e8f8a63148a38b"),
    ("N42E000", 4365801, "40e53eaaee286272b195cf051c8c2f2ff581edf90ee4acbcc28fd88d625bb289"),
    ("N42E003", 2515291, "1220a07e8aef2af8dae582363d02ab97cf36887bb537f09bd0959bccddba1fb6"),
    ("N42E006", 1787957, "3f3d45317bd11e9d5bf93a7550987d7692d17a517247719e59ae44d590f64224"),
    ("N42E009", 2659746, "0202aec01c63e004e23082cc5a3f584bc05466e0e0d70d83c2a59809692f28fa"),
    ("N42E012", 2343619, "2efc38e45bf88bfdc282ceaa5dbf9f2df500bae82780faf7c369e7b5f1b97438"),
    ("N42E015", 1977734, "55c197becfa8ac408cd454179362f36eb8f637c60cb1e3ff498b40b08e58e99c"),
    ("N42W003", 2979881, "08d673dc38a27f353e92f79a02d717d9b16a71d0c8a6f01e49949d87fb986005"),
    ("N42W006", 1803567, "5f59c3f083d3a72ea937236425979808f833c14d02431b008b05f6092828f8e2"),
    ("N45E000", 4266548, "b002f506f16a395dc23492c67e97fbe6ee1b2845a4e556bd0104f347761b3f04"),
    ("N45E003", 4202640, "8170c2e45fdcd83c18b78fbf20f9755027a27f277b88b6b4ecd37d3c13739665"),
    ("N45E006", 3996924, "2295ebd366394dd77880b47008af52d4f09666e28ef2e5b3c99f95aed1bf5180"),
    ("N45E009", 3919035, "5b070a8587198d87f9e8bcbaab4461babd27ecc60d2e9e1a94c84cbf87d8063f"),
    ("N45E012", 3164121, "03ccedc2e7c5c037e68b689f935d6d9283bc6e9df2236c3d39efcb98720963c9"),
    ("N45E015", 3642725, "c120d72eddc2442d5a1d9f5df346decf022ce42ed65886bfd8486f272e021d24"),
    ("N45W003", 3084796, "0e79fe4436426338f0a3084a0c2557af299566d6371f1dfb275b5d2a4ab3a21f"),
    ("N45W006", 327002, "5cfd53aa91f65500db3297d31dcb239938a7b180badb00742487c9605dafc96f"),
    ("N48E000", 3135740, "e9fdc457678445ad53307cdb4e05d0c63adda3c3bb1d240d8d0f3b6d517036f5"),
    ("N48E003", 3742413, "8e219b5d07f8f5ce7aba264e094757d8aa1f3df04a7bd7d5b29f22ab20b61de9"),
    ("N48E006", 3905577, "d5cb33b5def4ee9683f3958b5187f1560c211edfbf3c07b7803e094945fd194c"),
    ("N48E009", 4057762, "5504478cd2ec3714b1a52f96e197d334d3962a51618edfd082c0633f5f111ac3"),
    ("N48E012", 4086699, "cf3006da24c3939d8b9fcc8d2c39fd98340f65138c6855fa2621a94f4f3fef12"),
    ("N48E015", 3692888, "3125db0dd62481094276b4a8d57d9d960448a8c45c4581d27742c423b582baff"),
    ("N48W003", 2423732, "164acd456c85c1d497faad97af9ecd083687ef2a9de07c6a532c90d49259c6c2"),
    ("N48W006", 1427780, "ba467449e82ca343541e0b0c6955a66eda6b92d535d29124e9be8258b52beda9"),
    ("N51E000", 1515734, "2d087031241d33ed3c5d7592d66ac05ab24122322a10f7d34083e14c6eef62ca"),
    ("N51E003", 2182442, "28087e4c2ec09e2e3ed8c2b569d2a7a570cc6142d5320baf6bddedaf290100ff"),
    ("N51E006", 4081598, "d9a3c3b57897e3c8e7e2c531280c395443315ecd65f525799e45e4abaacdee12"),
    ("N51E009", 3719822, "d0796aaab04c4598425baada84de41cdacc965c2a7f3c41f73043b49827787fc"),
    ("N51E012", 3407199, "7418250420ed19ad9879ab4e7652be4f4fe40120dd78614d9548125589f86fac"),
    ("N51E015", 3384257, "661f89e2ba99a1d590477f2fc2c8d12edfe909bd0a374441bc5afcc400077aa2"),
    ("N51W003", 4310829, "137e4886aac2f6f3c5e09a3285533d5fccc76b694c834d97327c2cbab3c34279"),
    ("N51W006", 1273610, "b06c9b67480ae78450b65a837aae951d5c1d4f31fcaedcb59a86e51839b88c5f"),
)
SOURCES += tuple(
    Source(ESA + f"ESA_WorldCover_10m_2021_v200_{tile}_Map.tif", size, digest, "terra_", True)
    for tile, size, digest in WORLD_COVER
)


def check(fetch=False, verbose=False):
    if fetch:
        CACHE.mkdir(exist_ok=True)
    for s in SOURCES:
        if fetch:
            s.get()
        else:
            s.check(s.path)
        if verbose:
            print(s.path.name, s.digest, flush=True)


if __name__ == "__main__":
    args = ArgumentParser(description=__doc__)
    args.add_argument(
        "--fetch", action="store_true", help="Download missing files before verification"
    )
    check(args.parse_args().fetch, verbose=True)
