"""Kinetic English titles. Dry vocal cue sheet in seconds, sub-frame position on a baseline.
Typeface is rasterized once per phrase. No OCR, cloud captions or frame interpolation.
"""

from space import *
from dataclasses import dataclass
import csv, json
from PIL import Image, ImageDraw, ImageFont
import cv2


@dataclass(frozen=True)
class Phrase:
    text: str
    syllables: list
    release: float
    i: int

    @property
    def a(self):
        return self.syllables[0][0]

    @property
    def b(self):
        return self.release

    @property
    def ends(self):
        return [x[0] for x in self.syllables[1:]] + [self.b]


def read_score():
    sheet = INPUTS / "lyrics.tsv"
    words = [
        l
        for l in (SCORE / "words.txt").read_text(encoding="utf-8-sig").splitlines()
        if l.strip() and not l.startswith("#")
    ]
    if sheet.is_file():
        with sheet.open(encoding="utf-8-sig") as f:
            lines = list(csv.DictReader(f, delimiter="\t"))
    else:
        # Stand-in syllables let the timing and type tests run without a lyric sheet.
        lines = [
            {"English": " ".join("la" * (token.count("/") + 1) for token in row.split()[:-1])}
            for row in words
        ]
    assert len(lines) == len(words) == 53
    result = []
    prev = 0
    for i, (l, row) in enumerate(zip(lines, words)):
        marks = row.split()
        syll = [[float(t) for t in mark.split("/")] for mark in marks[:-1]]
        txt = l["English"]
        assert len(syll) == len(txt.split()), (i, txt, row)
        cue = Phrase(txt, syll, float(marks[-1]), i)
        ticks = [time for onset in syll for time in onset] + [cue.b]
        assert cue.a >= prev and min(np.diff(ticks)) >= 0.035, (i, ticks, prev)
        result.append(cue)
        prev = cue.b
    return result


CUES = read_score()


def timestamp(t):
    m, s = divmod(round(t * 1000), 60000)
    return f"00:{m:02}:{s // 1000:02},{s % 1000:03}"


def publish(folder=OUT, cues=CUES, stem="Were-Not-Done-V2-EN", offset=0.0):
    folder.mkdir(exist_ok=True, parents=True)
    name = folder / stem

    def local(value):
        return round(value - offset, 6)

    srt = ""
    entries = []
    for i, cue in enumerate(cues, 1):
        words = []
        for word, times, end in zip(cue.text.split(), cue.syllables, cue.ends):
            words.append(
                {
                    "word": word,
                    "start": local(times[0]),
                    "end": local(end),
                    "accents": [local(t) for t in times[1:]],
                }
            )
        entries.append(
            {"text": cue.text, "start": local(cue.a), "end": local(cue.b), "words": words}
        )
        srt += f"{i}\n{timestamp(local(cue.a))} --> {timestamp(local(cue.b))}\n{cue.text}\n\n"
    name.with_suffix(".json").write_text(
        json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf8"
    )
    name.with_suffix(".srt").write_text(srt, encoding="utf8")
    print(len(cues), "phrases /", sum(len(q.syllables) for q in cues), "words")


# For the vertical edition split at a musical breath or syntactic boundary.
BREAKS = {
    0: 4,
    1: 3,
    2: 3,
    6: 1,
    7: 2,
    9: 2,
    10: 3,
    11: 2,
    12: 5,
    14: 3,
    15: 2,
    16: 4,
    17: 3,
    18: 3,
    19: 3,
    20: 3,
    21: 3,
    22: 4,
    23: 3,
    24: 3,
    28: 1,
    29: 2,
    30: 3,
    31: 3,
    32: 4,
    33: 3,
    34: 4,
    35: 3,
    36: 3,
    37: 3,
    38: 2,
    39: 3,
    40: 4,
    42: 3,
    43: 3,
    44: 3,
    45: 2,
    48: 1,
    49: 2,
    52: 2,
}
ACCENTS = {
    "REVOLUTION": (3, 4, 6),
    "LONDON": (3,),
    "CITY": (2,),
    "BERLIN": (3,),
    "CATHEDRALS": (2, 5),
    "EUROPE": (2,),
    "MACHINES": (2,),
    "WINDOW": (3,),
    "ENGINE": (2,),
    "INVENTED": (2, 6),
    "THOUSAND": (4,),
    "ANOTHER": (1, 4),
    "SMUGGLERS": (4,),
    "CHILDREN": (4,),
    "ACROSS": (1,),
    "BEGUN": (2,),
    "ABOUT": (1,),
    "TELLING": (4,),
    "TEACHING": (5,),
    "STORIES": (3,),
    "HEARING": (4,),
}


def display_text(src):
    # Display punctuation with breaths, never a dangling comma.
    return src.upper().rstrip(",.…").replace("OH, OH, OH", "OH   OH   OH")


def spread(txt, font, tracking):
    x = 0.0
    offsets = []
    for letter in txt:
        offsets.append(x)
        x += font.getlength(letter) + tracking
    return offsets + [x - tracking]


def bt709(rgb):
    """Studio swing 8-bit Y'CbCr using the same BT.709 matrix as the plates."""
    r, g, b = rgb
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return v(
        (
            16.0 + 219.0 / 255.0 * y,
            128.0 + 224.0 / 255.0 * (b - y) / 1.8556,
            128.0 + 224.0 / 255.0 * (r - y) / 1.5748,
        )
    )


class Title:
    def __init__(
        self,
        cue,
        w,
        h,
        shorts=False,
        *,
        emphasis=None,
        chant=None,
        wrap=None,
        accents_by_word=ACCENTS,
    ):
        self.cue = cue
        tall = w < h
        boom = cue.i in (4, 5, 6, 26, 27, 28, 42, 43, 46, 47, 48) if emphasis is None else emphasis
        if chant is None:
            chant = cue.i in (8, 50, 51)
        src = display_text(cue.text).split()
        split = (BREAKS.get(cue.i, len(src)) if wrap is None else wrap) if tall else len(src)
        rows = [src[:split]] + ([src[split:]] if split < len(src) else [])
        size = h * (0.096 if boom else 0.082)
        if shorts and not tall:
            raise ValueError("Shorts framing requires a portrait gate")
        width = w * (0.754 if shorts else 0.82 if tall else 0.84)
        if tall:
            size = w * (0.121 if boom else 0.106)
        if chant:
            size *= 0.88
        face = (
            ASSETS
            / "type"
            / ("BarlowCondensed-ExtraBold.ttf" if boom else "BarlowCondensed-Bold.ttf")
        )
        for _ in range(3):
            font = ImageFont.truetype(str(face), round(size))
            tracking = size * (0.047 if boom else 0.039)
            gap = size * (0.58 if chant else 0.215)
            runs = [[spread(word, font, tracking) for word in t] for t in rows]
            lengths = [sum(x[-1] for x in row) + gap * (len(row) - 1) for row in runs]
            if max(lengths) <= width:
                break
            size *= 0.994 * width / max(lengths)
        fh = -font.getbbox("H", anchor="ls")[1]
        pad = round(fh * 0.8)
        line = round(fh * 1.28)
        a = round(max(lengths)) + pad * 2
        b = fh + pad * 2 + line * (len(rows) - 1)
        # Reserve the right action rail and lower information area on Shorts.
        self.x0 = round(w * (0.448 if shorts else 0.477 if tall else 0.5) - a * 0.5)
        self.y0 = round(h * (0.740 if shorts else 0.793 if tall else 0.888) - b + pad)
        # Keep a generous feather on any crop.
        self.x0 = max(0, min(self.x0, w - a))
        self.y0 = max(0, min(self.y0, h - b))
        box = Image.new("L", (a, b))
        ink = ImageDraw.Draw(box)
        self.runs = []
        k = 0
        for j, (row, pos, span) in enumerate(zip(rows, runs, lengths)):
            base = fh + pad + line * j
            x = (a - span) * 0.5
            ts = []
            xx = []
            for word, offset in zip(row, pos):
                for i, letter in enumerate(word):
                    ink.text((round(x + offset[i]), base), letter, font=font, fill=255, anchor="ls")
                onsets = cue.syllables[k]
                fallback = tuple(round(len(word) * k / len(onsets)) for k in range(1, len(onsets)))
                accents = accents_by_word.get(word.strip(".,?!…"), fallback)
                assert len(onsets) == 1 or len(accents) == len(onsets) - 1, (cue, word)
                heads = [0] + list(accents[: len(onsets) - 1])
                for onset, idx in zip(onsets, heads):
                    xx.append(x + offset[idx])
                    ts.append(onset)
                end = cue.ends[k]
                # Spaces cross in <=1 frame. Sustained vowels expand across their own word.
                ts.append(end - min(0.011, (end - ts[-1]) * 0.08))
                xx.append(x + offset[-1] + tracking)
                x += offset[-1] + gap
                k += 1
            self.runs.append(
                (
                    max(0, base - fh - round(fh * 0.12)),
                    min(b, base + round(fh * 0.15)),
                    v(ts),
                    v(xx),
                )
            )
        self.mask = np.asarray(box).astype("f") / 255.0
        self.width = a
        self.height = b
        self.em = fh
        # A near outline, two sizes of diffused shadow, all tied to the glyphs.
        d = max(1, round(fh * 0.042))
        edge = cv2.dilate(
            self.mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * d + 1, 2 * d + 1))
        )
        blur = lambda x, r: cv2.GaussianBlur(x, (0, 0), max(0.4, r * fh))
        med = np.roll(blur(edge, 0.09), max(1, round(0.06 * fh)), axis=0)
        far = blur(edge, 0.23)
        self.shade = (
            1.0 - (1.0 - blur(edge, 0.022) * 0.59) * (1.0 - med * 0.77) * (1.0 - far * 0.72)
        )[:, :, None]
        self.pale = v([251.0, 249.0, 241.0])
        self.gold = v([255.0, 192.0, 39.0])
        self.xs = np.arange(a, dtype="f")

    def edge(self, t):
        sweep = np.zeros_like(self.mask)
        for low, high, ts, xx in self.runs:
            lead = np.interp(t, ts, xx)
            line = np.clip((lead - self.xs) / max(1.7, self.em * 0.048) + 0.5, 0, 1)
            sweep[low:high] = line
        return sweep

    def apply(self, image, t, fade=1.0, yuv=False):
        x, y, w, h = self.x0, self.y0, self.width, self.height
        patch = image[y : y + h, x : x + w, :3]
        sweep = self.edge(t)[:, :, None]
        pale, gold = (bt709(self.pale), bt709(self.gold)) if yuv else (self.pale, self.gold)
        pigment = pale + (gold - pale) * sweep
        shade = self.shade * fade
        under = patch * (1.0 - shade)
        if yuv:
            under += v((16.0, 128.0, 128.0)) * shade
        ink = self.mask[:, :, None] * fade
        patch[:] = (under * (1.0 - ink) + pigment * ink + 0.45).astype("u1")
        return image


class Lettering:
    def __init__(self, w, h, shorts=False):
        self.shorts = shorts
        self.size = (w, h)
        self.title = None
        self.windows = []
        for i, c in enumerate(CUES):
            prev = CUES[i - 1].b if i else 0
            nxt = CUES[i + 1].a if i < len(CUES) - 1 else LENGTH
            a = max(c.a - 0.14, (c.a + prev) * 0.5)
            b = min(c.b + 0.13, (c.b + nxt) * 0.5)
            self.windows.append((a, b, c))

    def add(self, image, t, yuv=False):
        for a, b, cue in self.windows:
            if a <= t < b:
                if self.title is None or self.title.cue.i != cue.i:
                    self.title = Title(cue, *self.size, shorts=self.shorts)
                rise = 1 if cue.a - a < 0.047 else smooth(a, a + 0.06, t)
                fall = 1 if b - cue.b < 0.057 else smooth(b, b - 0.065, t)
                self.title.apply(image, t, min(rise, fall), yuv=yuv)
                break
        return image


if __name__ == "__main__":
    publish()
    for w, h in ((1920, 1080), (1080, 1920)):
        heights = []
        for q in CUES:
            trial = Title(q, w, h)
            assert trial.x0 + trial.width <= w and trial.y0 + trial.height <= h, (
                q,
                trial.width,
                trial.height,
            )
            heights.append(trial.em)
        print(w, h, "cap height range", min(heights), max(heights))
