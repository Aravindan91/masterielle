"""Tests du format JSON (aller-retour et contenu)."""

import json
from fractions import Fraction
from pathlib import Path

from certificate import best_family
from json_io import as_fraction, as_text, read_instance, read_solution, write_instance, write_solution
from yds import Job, yds

EXEMPLE = [Job(id=0, release=0, deadline=4, work=2), Job(id=1, release=2, deadline=6, work=3)]


def test_as_text() -> None:
    assert as_text(Fraction(5, 6)) == "5/6"
    assert as_text(Fraction(6, 3)) == "2"
    assert as_fraction("5/6") == Fraction(5, 6)
    assert as_fraction("2") == 2


def test_aller_retour_instance(tmp_path: Path) -> None:
    chemin = tmp_path / "instance.json"
    write_instance(chemin, "essai", EXEMPLE)

    nom, jobs = read_instance(chemin)
    assert nom == "essai"
    assert jobs == EXEMPLE


def test_contient_bien_des_chaines(tmp_path: Path) -> None:
    chemin = tmp_path / "instance.json"
    write_instance(chemin, "essai", EXEMPLE)

    data = json.loads(chemin.read_text(encoding="utf-8"))
    assert data["jobs"][0]["deadline"] == "4"
    assert isinstance(data["jobs"][0]["work"], str)


def test_ecriture_solution(tmp_path: Path) -> None:
    chemin = tmp_path / "solution.json"
    segments = yds(EXEMPLE)
    borne, famille = best_family(EXEMPLE)
    write_solution(chemin, "essai", segments, borne, famille)

    data = read_solution(chemin)
    assert data["energy"] == "25/6"
    assert data["certificate"]["sum"] == "25/6"
    assert data["certificate"]["parts"][0]["load"] == "5"
    assert len(data["segments"]) == 2
    assert data["segments"][0]["speed"] == "5/6"
