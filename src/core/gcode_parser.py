from __future__ import annotations

from pathlib import Path
from typing import Iterable, List

from .types import MotionCommand


def _strip_comments(line: str) -> str:
    if ";" in line:
        line = line.split(";", maxsplit=1)[0]
    return line.strip()


def _parse_params(parts: list[str]) -> dict[str, float]:
    params: dict[str, float] = {}
    for token in parts[1:]:
        if len(token) < 2:
            continue
        letter = token[0].upper()
        try:
            params[letter] = float(token[1:])
        except ValueError:
            continue
    return params


def parse_gcode_lines(lines: Iterable[str]) -> List[MotionCommand]:
    commands: List[MotionCommand] = []
    current_path_kind = "model"

    for raw_line in lines:
        raw = raw_line.rstrip("\n")

        stripped = raw.strip()
        if stripped.startswith(";TYPE:"):
            kind_tag = stripped[6:].strip().upper()
            current_path_kind = "support" if "SUPPORT" in kind_tag else "model"
            continue

        clean = _strip_comments(raw)
        if not clean:
            continue
        parts = clean.split()
        if not parts:
            continue

        name = parts[0].upper()
        p = _parse_params(parts)

        if name in {"G0", "G1"}:
            commands.append(MotionCommand(
                kind=name,
                x=p.get("X"), y=p.get("Y"), z=p.get("Z"),
                e=p.get("E"), f=p.get("F"),
                path_kind=current_path_kind,
            ))

        elif name in {"G2", "G3"}:
            commands.append(MotionCommand(
                kind=name,
                x=p.get("X"), y=p.get("Y"), z=p.get("Z"),
                e=p.get("E"), f=p.get("F"),
                i=p.get("I", 0.0), j=p.get("J", 0.0),
                path_kind=current_path_kind,
            ))

        elif name == "G28":
            commands.append(MotionCommand(
                kind="G28",
                x=0.0 if "X" in p or len(p) == 0 else None,
                y=0.0 if "Y" in p or len(p) == 0 else None,
                z=0.0 if "Z" in p or len(p) == 0 else None,
            ))

        elif name == "G90":
            commands.append(MotionCommand(kind="G90"))
        elif name == "G91":
            commands.append(MotionCommand(kind="G91"))

        elif name == "G92":
            commands.append(MotionCommand(
                kind="G92",
                x=p.get("X"), y=p.get("Y"), z=p.get("Z"), e=p.get("E"),
            ))

        elif name == "G27":
            commands.append(MotionCommand(kind="G27"))

        elif name in {"M104", "M109"}:
            commands.append(MotionCommand(kind=name, nozzle_temp=p.get("S")))
        elif name in {"M140", "M190"}:
            commands.append(MotionCommand(kind=name, bed_temp=p.get("S")))

        elif name == "M82":
            commands.append(MotionCommand(kind="M82"))
        elif name == "M83":
            commands.append(MotionCommand(kind="M83"))

        elif name == "M106":
            commands.append(MotionCommand(kind="M106"))
        elif name == "M107":
            commands.append(MotionCommand(kind="M107"))

    return commands


def parse_gcode_file(path: str | Path) -> List[MotionCommand]:
    source = Path(path)
    return parse_gcode_lines(source.read_text(encoding="utf-8").splitlines())
