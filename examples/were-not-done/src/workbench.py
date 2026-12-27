from engine import *
from look import *
import subprocess, sys


def contact(images, name, cols):
    shape = images[0].shape
    h, w = shape[:2]
    frames = len(images)
    rows = ceil(frames / cols)
    out = CACHE / (name + ".jpg")
    args = [
        str(FF),
        "-nostdin",
        "-hide_banner",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        f"{w}x{h}",
        "-pix_fmt",
        "rgba",
        "-framerate",
        "1",
        "-i",
        "pipe:0",
        "-vf",
        f"tile={cols}x{rows}:padding=2:color=0x14181c,format=yuvj444p",
        "-q:v",
        "1",
        "-frames:v",
        "1",
        "-update",
        "1",
        str(out),
    ]
    job = subprocess.Popen(args, stdin=subprocess.PIPE)
    for pic in images:
        job.stdin.write(pic.tobytes())
    for i in range(frames, cols * rows):
        job.stdin.write(np.zeros(shape, "u1").tobytes())
    job.stdin.close()
    assert job.wait() == 0


if __name__ == "__main__":
    pics = []
    p = Projector(320, 304, 1024)
    for n, r in [(100, X(pi)), (99, X(pi)), (132, I), (123, X(pi / 2)), (34, I)]:
        s = Scene()
        s.add(sculpture(n), r @ S(4), ancient("a39073"))
        p.use(s)
        for k in range(4):
            c = Frame(0, 0, p.aspect)
            midnight(c)
            angle = 0.5 * pi * k
            c.camera([sin(angle) * 7, 0.55, cos(angle) * 7], [0, 0, 0], 36)
            c.lamp(0, [sin(angle - 0.6) * 3, 2.8, cos(angle - 0.6) * 3], (32, 23, 14), 0.75)
            c.lamp(1, [sin(angle + 1.6) * 2, 1.2, cos(angle + 1.6) * 2], (4.0, 9.0, 16.0), 0.76)
            c.env = 0.47
            c.density = 0.012
            pics.append(p.expose(lambda _: c, 4))
    contact(pics, "metals", 4)
