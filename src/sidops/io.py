from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Mapping, Sequence


def read_csv(path: str | Path) -> tuple[list[dict[str, str]], list[str]]:
    with Path(path).open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        return list(reader), list(reader.fieldnames or [])


def write_csv(path: str | Path, rows: Sequence[Mapping[str, object]], columns: Sequence[str] | None = None) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(columns or (rows[0].keys() if rows else []))
    with target.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return target


def write_json(path: str | Path, data: object) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def parse_vector(row: Mapping[str, object]) -> tuple[float, ...]:
    columns = sorted((key for key in row if key.startswith("emb_")), key=lambda key: int(key.split("_")[1]))
    if not columns:
        raise ValueError("catalog requires emb_0...emb_n columns")
    return tuple(float(row[key]) for key in columns)


def sid_to_text(sid: Sequence[str]) -> str:
    return "/".join(sid)


def sid_from_text(value: str) -> tuple[str, ...]:
    return tuple(part for part in value.split("/") if part)
