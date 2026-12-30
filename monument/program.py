"""Composition of WGSL passes, without a global registry or a dependency on film data."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from pathlib import Path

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
    _sources: tuple[tuple[str, str, str], ...] = field(default=(), kw_only=True, repr=False)

    def __post_init__(self):
        object.__setattr__(self, "folder", Path(self.folder))
        external = {module for module, _, _ in self._sources}
        for module in self.modules:
            if not module.isidentifier():
                raise ValueError(f"Invalid module name {module!r}")
            if module in external:
                continue
            if not any(_file(self.folder, f"{module}_{stage}").is_file() for stage, _, _ in PORTS):
                raise FileNotFoundError(f"No WGSL stage for {module!r} in {self.folder}")
        if len(set(self.modules)) != len(self.modules):
            raise ValueError("A shader module may be included only once")

    def with_modules(self, paths: Iterable[Path | str]) -> "Program":
        """Append modules in first-seen order and return a new program.

        Supply the exact *_geo.wgsl, *_surface.wgsl and *_lens.wgsl files to
        include, from any directories. Their text is captured once so later
        recompilations use the same source. No sibling files are inferred.
        """
        stages = {stage for stage, _, _ in PORTS}
        modules = {}
        for item in paths:
            path = Path(item)
            name, _, stage = path.stem.rpartition("_")
            if path.suffix != ".wgsl" or not name.isidentifier() or stage not in stages:
                raise ValueError(f"Invalid shader module file {path.name!r}")
            parts = modules.setdefault(name, {})
            if name in self.modules or stage in parts:
                raise ValueError(f"Duplicate shader module or stage: {path.name}")
            parts[stage] = path.read_text(encoding="utf-8-sig")
        sources = tuple(
            (name, stage, text) for name, parts in modules.items() for stage, text in parts.items()
        )
        return replace(
            self, modules=self.modules + tuple(modules), _sources=self._sources + sources
        )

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
        external = {}
        for module, stage, text in self._sources:
            external.setdefault(module, {})[stage] = text
        for module in self.modules:
            for stage, anchor, port in PORTS:
                if anchor not in parts:
                    continue
                path = _file(self.folder, f"{module}_{stage}")
                if module in external:
                    if stage not in external[module]:
                        continue
                    text = external[module][stage]
                else:
                    if not path.is_file():
                        continue
                    text = path.read_text(encoding="utf-8-sig")
                helpers, marker, body = text.partition("// BODY")
                if not marker or port not in code:
                    raise ValueError(f"{path.name} requires // BODY and a {port.strip()} hook")
                if stage == "geo":
                    body, _, normal = body.partition("// NORMAL")
                    if normal and " // SCENE_NORMAL" not in code:
                        raise ValueError(f"{path.name} requires a // SCENE_NORMAL hook")
                    code = code.replace(" // SCENE_NORMAL", normal + "\n // SCENE_NORMAL")
                code = code.replace(port, body + "\n" + port) + "\n" + helpers + "\n"
        return code
