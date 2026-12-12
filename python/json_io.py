"""Lecture / écriture JSON — le format décrit dans `docs/spec.md` §4.

Rappel du choix : les nombres sont écrits en **chaînes** `"p/q"`. JSON ne connaît pas les
rationnels, et passer par des flottants ferait perdre l'exactitude (25/6 ≠ 4.1666…).
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

from yds import Job, Segment


def as_text(value) -> str:
    """Écrit un rationnel sous la forme "p" ou "p/q"."""
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def as_fraction(text: str) -> Fraction:
    """Relit un rationnel écrit sous la forme "p" ou "p/q"."""
    return Fraction(text)


def write_instance(path: str | Path, name: str, jobs: list[Job]) -> None:
    """Écrit une instance."""
    data = {
        "name": name,
        "jobs": [
            {
                "id": job.id,
                "release": as_text(job.release),
                "deadline": as_text(job.deadline),
                "work": as_text(job.work),
            }
            for job in jobs
        ],
    }
    Path(path).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def read_instance(path: str | Path) -> tuple[str, list[Job]]:
    """Lit une instance et renvoie (nom, tâches)."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    jobs = [
        Job(
            item["id"],
            as_fraction(item["release"]),
            as_fraction(item["deadline"]),
            as_fraction(item["work"]),
        )
        for item in data["jobs"]
    ]
    return data["name"], jobs


def write_solution(
    path: str | Path,
    instance_name: str,
    segments: list[Segment],
    bound: Fraction,
    family: list[tuple[Fraction, Fraction, Fraction]],
) -> None:
    """Écrit une solution et son certificat d'optimalité.

    `family` est la famille d'intervalles disjoints renvoyée par `certificate.best_family`.
    """
    total = sum((seg.energy for seg in segments), Fraction(0))
    data = {
        "instance": instance_name,
        "energy": as_text(total),
        "segments": [
            {
                "start": as_text(seg.start),
                "end": as_text(seg.end),
                "speed": as_text(seg.speed),
                "job": seg.job,
            }
            for seg in sorted(segments, key=lambda s: s.start)
        ],
        "certificate": {
            "sum": as_text(bound),
            "parts": [
                {
                    "intervals": [{"start": as_text(a), "end": as_text(b)}],
                    "load": as_text(charge),
                }
                for a, b, charge in family
            ],
        },
    }
    Path(path).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def read_solution(path: str | Path) -> dict:
    """Lit une solution JSON et renvoie le dictionnaire brut."""
    return json.loads(Path(path).read_text(encoding="utf-8"))
