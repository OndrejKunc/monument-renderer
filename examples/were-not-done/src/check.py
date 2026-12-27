from workbench import *
from edit import timeline
from words import *


def lightbox(
    title="contact",
    start=0.0,
    end=LENGTH,
    vertical=False,
    w=480,
    n=3,
    columns=3,
    spp=4,
    spots=None,
    letter=True,
    sh=1280,
):
    w, h = (w // 16 * 9, w) if vertical else (w, w // 16 * 9)
    p = Projector(w, h, sh)
    prev = None
    lyrics = Lettering(w, h)
    pics = []
    for q, last in timeline():
        if q.first >= end * FPS or last <= start * FPS:
            continue
        indexes = (
            np.round(np.linspace(q.first + 1, last - 2, n)).astype(int)
            if n > 1
            else [int((q.first + last) / 2)]
        )
        if spots is not None:
            indexes = [round(t * FPS) for t in spots if q.first <= round(t * FPS) < last]
        if len(indexes) == 0:
            continue
        if prev != (q.key or q.builder):
            p.use(q.builder())
            prev = q.key or q.builder
        if os.environ.get("COST"):
            print(q.name, p.batch.cost)
        for idx in indexes:
            pix = p.expose(lambda tau: q.frame(idx, last, p.aspect, tau), spp)
            if letter:
                pix = lyrics.add(pix.copy(), (idx + 0.5) / FPS)
            pics.append(pix)
    contact(pics, title, columns)


if __name__ == "__main__":
    lightbox()
