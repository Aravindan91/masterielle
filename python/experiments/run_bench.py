"""Expériences : YDS, borne du certificat et optimum numérique.

Lancer depuis ``python/`` :

    python3 experiments/run_bench.py

Produit un tableau sur des instances aléatoires et enregistre les 5 premières dans
``data/instances/`` et ``data/solutions/``.

Les trois colonnes forment un encadrement de l'optimum :

    borne (minorant exact)  ≤  optimum  ≤  énergie YDS  ≤  optimum numérique (majorant)

Quand « borne = YDS », l'optimalité est prouvée exactement. Quand « YDS = numérique », elle est
confirmée numériquement.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction
from pathlib import Path

# Permet de lancer le script depuis la racine du dépôt comme depuis python/.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bruteforce import checked_lower_bound as lower_bound  # noqa: E402
from certificate import best_family  # noqa: E402
from json_io import write_instance, write_solution  # noqa: E402
from yds import Job, check_instance, energy, is_feasible, yds  # noqa: E402

DATA = Path(__file__).resolve().parent.parent.parent / "data"
TOLERANCE = 1e-6


def instance_faisable(jobs: list[Job]) -> bool:
    """Instance réellement ordonnançable (voir `check_instance` dans yds.py).

    Une densité supérieure à 1 est légale : le modèle n'impose aucune vitesse maximale.
    """
    try:
        check_instance(jobs)
    except ValueError:
        return False
    return True


def random_instance(rng: random.Random, identifiant: int) -> list[Job]:
    """Instance faisable tirée au hasard (on retire jusqu'à en trouver une)."""
    while True:
        jobs = []
        for i in range(rng.randint(2, 5)):
            release = rng.randint(0, 8)
            deadline = release + rng.randint(1, 5)
            jobs.append(Job(i, release, deadline, rng.randint(0, 6)))
        if instance_faisable(jobs):
            return jobs


def main() -> None:
    rng = random.Random(2026)
    total = 40
    serrees = 0
    egales = 0
    feasables = 0
    problemes: list = []

    print(f"{'#':>3} {'n':>2} {'borne':>10} {'YDS':>10} {'numérique':>10}  état")
    print("-" * 55)

    for numero in range(total):
        jobs = random_instance(rng, numero)
        segments = yds(jobs)
        valeur = energy(segments)
        borne, famille = best_family(jobs)
        approche = lower_bound(jobs)

        if is_feasible(jobs, segments):
            feasables += 1
        if borne == valeur:
            serrees += 1
        if abs(approche - float(valeur)) <= max(TOLERANCE, 1e-4 * float(valeur) + TOLERANCE):
            egales += 1
            etat = "certifié" if borne == valeur else "numérique"
        else:
            etat = "ECART"
        if etat in ("ECART", "solveur KO"):
            problemes.append((numero, jobs, valeur, approche))

        if numero < 12:
            print(
                f"{numero:>3} {len(jobs):>2} {str(borne):>10} {str(valeur):>10} "
                f"{approche:>10.4f}  {etat}"
            )

        if numero < 5:
            nom = f"instance_{numero:02d}"
            write_instance(DATA / "instances" / f"{nom}.json", nom, jobs)
            write_solution(
                DATA / "solutions" / f"{nom}.json", nom, segments, borne, famille
            )

    print("-" * 55)
    print(f"{total} instances | faisables en sortie : {feasables}/{total}")
    print(f"  optimalité certifiée exactement (borne = YDS) : {serrees}/{total}")
    print(f"  optimalité confirmée numériquement (YDS = num) : {egales}/{total}")
    print(f"  fichiers écrits : data/instances/ et data/solutions/ (5 instances)")


if __name__ == "__main__":
    main()
