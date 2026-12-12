"""Tests de la borne inférieure (certificat d'optimalité)."""

from fractions import Fraction

from certificate import best_family, best_family_naive
from yds import Job, check_instance, energy, yds

EXEMPLE = [Job(id=0, release=0, deadline=4, work=2), Job(id=1, release=2, deadline=6, work=3)]
TROIS = [Job(id=0, release=0, deadline=6, work=1), Job(id=1, release=0, deadline=2, work=1),
         Job(id=2, release=4, deadline=6, work=1)]


def test_borne_exemple() -> None:
    # [0, 6] contient les deux tâches : 5² / 6 = 25/6.
    borne, famille = best_family(EXEMPLE)
    assert borne == Fraction(25, 6)
    assert famille == [(0, 6, 5)]


def test_borne_egale_a_yds_sur_l_exemple() -> None:
    borne, _ = best_family(EXEMPLE)
    assert borne == energy(yds(EXEMPLE))


def test_borne_trois_taches() -> None:
    borne, _ = best_family(TROIS)
    assert borne == Fraction(3, 2)
    assert borne == energy(yds(TROIS))


def test_programmation_dynamique_contre_enumeration() -> None:
    # La DP doit retrouver exactement le résultat de l'énumération exhaustive.
    for jobs in (EXEMPLE, TROIS):
        borne, _ = best_family(jobs)
        assert best_family_naive(jobs) == borne


def test_la_borne_ne_depasse_jamais_yds() -> None:
    # Propriété de sûreté : la borne est un minorant, elle ne peut pas dépasser un ordonnancement réel.
    import random

    from certificate import candidates

    rng = random.Random(5)
    verifiees = 0
    while verifiees < 60:
        jobs = []
        for i in range(rng.randint(1, 4)):
            release = rng.randint(0, 6)
            jobs.append(Job(i, release, release + rng.randint(1, 4), rng.randint(1, 4)))
        try:
            check_instance(jobs)
        except ValueError:
            continue
        if len(candidates(jobs)) > 16:
            continue

        borne, _ = best_family(jobs)
        assert borne <= energy(yds(jobs)), jobs
        verifiees += 1
