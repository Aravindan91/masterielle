"""Tests de l'algorithme YDS.

Lancer depuis ``python/`` :

    python3 -m pytest tests/ -v
"""

import random
from fractions import Fraction

from yds import Job, density, energy, is_feasible, load, yds

# Exemple de référence, résolu à la main : énergie attendue = 25/6.
EXEMPLE = [
    Job(id=0, release=0, deadline=4, work=2),
    Job(id=1, release=2, deadline=6, work=3),
]


def instance_faisable(jobs: list[Job]) -> bool:
    """Une instance est faisable si aucune fenêtre ne demande plus que sa durée."""
    points = sorted({job.release for job in jobs} | {job.deadline for job in jobs})
    for i, a in enumerate(points):
        for b in points[i + 1 :]:
            if density(jobs, a, b) > 1:
                return False
    return True


def test_load_intervalle_total() -> None:
    assert load(EXEMPLE, 0, 6) == 5


def test_density_intervalle_vide() -> None:
    assert density(EXEMPLE, 2, 2) == 0


def test_exemple_energie() -> None:
    # 6 unités de temps à la vitesse 5/6 : 6 * (5/6)^2 = 25/6.
    assert energy(yds(EXEMPLE)) == Fraction(25, 6)


def test_exemple_segments() -> None:
    segments = sorted(yds(EXEMPLE), key=lambda segment: segment.start)
    assert len(segments) == 2
    assert segments[0].job == 0
    assert segments[0].speed == Fraction(5, 6)
    assert segments[1].job == 1


def test_exemple_faisable() -> None:
    assert is_feasible(EXEMPLE, yds(EXEMPLE))


def test_taches_disjointes() -> None:
    # Deux tâches qui ne se chevauchent pas : chacune tourne seule à sa vitesse minimale.
    jobs = [Job(id=0, release=1, deadline=4, work=1), Job(id=1, release=7, deadline=11, work=4)]
    segments = yds(jobs)
    assert is_feasible(jobs, segments)
    assert energy(segments) == Fraction(1, 3) + 4


def test_une_seule_tache() -> None:
    jobs = [Job(id=0, release=0, deadline=4, work=2)]
    segments = yds(jobs)
    assert is_feasible(jobs, segments)
    assert energy(segments) == 1  # 4 unités de temps à la vitesse 1/2


def test_instance_vide() -> None:
    assert yds([]) == []
    assert energy([]) == 0


def test_groupes_critiques_multiples() -> None:
    # Deux groupes critiques : la sortie doit rester faisable et sans recouvrement.
    jobs = [
        Job(id=0, release=0, deadline=5, work=2),
        Job(id=1, release=7, deadline=11, work=5),
        Job(id=2, release=3, deadline=6, work=2),
        Job(id=3, release=3, deadline=7, work=3),
    ]
    segments = yds(jobs)
    assert is_feasible(jobs, segments)

    ordered = sorted(segments, key=lambda segment: segment.start)
    for previous, current in zip(ordered, ordered[1:]):
        assert current.start >= previous.end


def test_instances_aleatoires_faisables() -> None:
    # Sur des instances tirées au hasard, YDS doit toujours produire un ordonnancement valide.
    random.seed(1)
    testees = 0
    for _ in range(300):
        jobs = []
        for identifiant in range(random.randint(1, 5)):
            release = random.randint(0, 8)
            deadline = release + random.randint(1, 6)
            jobs.append(Job(identifiant, release, deadline, random.randint(1, 5)))

        if not instance_faisable(jobs):
            continue

        testees += 1
        assert is_feasible(jobs, yds(jobs)), jobs

    assert testees > 50


def test_tache_de_travail_nul_isolee() -> None:
    """Une tâche (r = d, w = 0) peut se retrouver seule : il ne reste qu'une date.

    Elle est faisable (seul r = d avec w > 0 est infaisable) et ne demande aucun travail :
    l'ordonnancement doit être vide, sans plantage.
    """
    from fractions import Fraction

    cas = [
        [Job(0, 0, 4, 1), Job(1, 5, 5, 0)],
        [Job(0, 3, 3, 0)],
        [Job(0, 0, 4, 1), Job(1, 2, 2, 0), Job(2, 5, 5, 0)],
    ]
    attendus = [Fraction(1, 4), Fraction(0), Fraction(1, 4)]

    for jobs, attendu in zip(cas, attendus):
        segments = yds(jobs)
        assert energy(segments) == attendu, jobs
        assert is_feasible(jobs, segments), jobs
