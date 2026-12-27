"""Composition of WGSL passes, without a global registry or a dependency on film data."""

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

INTERNAL = Path(__file__).with_name("shaders")
PORTS = (
    ("geo", "geo", " // SCENE_GEOMETRY"),
    ("surface", "surface", " // SCENE_MATERIALS"),
    ("lens", "light", " // SCENE_LIGHT"),
)


def _file(folder, name):
    if not name.isidentifier():
        raise ValueError(f"Invalid stage name {name!r}")
    return folder / f"{name}.wgsl"


@dataclass(frozen=True)
class Program:
    """An ordered set of shaders and their resource bindings.

    A film can supply a directory, full-pass stages, named material insertions,
    and scene-specific modules. Common lens and post stages are always taken
    from this package so a project and the core cannot get out of sync.
    """

    folder: Path = INTERNAL
    stages: tuple[str, ...] = ("geo", "surface", "light")
    modules: tuple[str, ...] = ()
    inserts: tuple[tuple[str, str], ...] = ()
    masked_tags: tuple[float, ...] = ()
    paint: tuple[int, ...] = (0, 1, 2, 3, 14, 15)
    light: tuple[int, ...] = (0, 8, 9, 10)
    material_library: Callable | None = None

    def __post_init__(self):
        object.__setattr__(self, "folder", Path(self.folder))
        for module in self.modules:
            if not module.isidentifier():
                raise ValueError(f"Invalid module name {module!r}")
            if not any(_file(self.folder, f"{module}_{stage}").is_file() for stage, _, _ in PORTS):
                raise FileNotFoundError(f"No WGSL stage for {module!r} in {self.folder}")
        if len(set(self.modules)) != len(self.modules):
            raise ValueError("A shader module may be included only once")

    def _read(self, name):
        folder = INTERNAL if name in ("common", "dof", "post", "sparks") else self.folder
        path = _file(folder, name)
        if name in {"geo", "surface", "light"} and not path.is_file():
            path = _file(INTERNAL, name)
        return path.read_text(encoding="utf-8-sig")

    def source(self, *parts):
        """Assemble deterministic text in stage and module order."""
        code = "diagnostic(off, derivative_uniformity);\n" + "\n".join(
            self._read(name) for name in ("common", *parts)
        )
        if "surface" in parts:
            for marker, file in self.inserts:
                anchor = " // " + marker
                if anchor not in code:
                    raise ValueError(f"Missing shader hook {marker!r} for {file!r}")
                code = code.replace(anchor, self._read(file))
        for module in self.modules:
            for stage, anchor, port in PORTS:
                if anchor not in parts:
                    continue
                path = _file(self.folder, f"{module}_{stage}")
                if not path.is_file():
                    continue
                helpers, marker, body = path.read_text(encoding="utf-8-sig").partition("// BODY")
                if not marker or port not in code:
                    raise ValueError(f"{path.name} requires // BODY and a {port.strip()} hook")
                if stage == "geo":
                    body, _, normal = body.partition("// NORMAL")
                    if normal and " // SCENE_NORMAL" not in code:
                        raise ValueError(f"{path.name} requires a // SCENE_NORMAL hook")
                    code = code.replace(" // SCENE_NORMAL", normal + "\n // SCENE_NORMAL")
                code = code.replace(port, body + "\n" + port) + "\n" + helpers + "\n"
        return code
