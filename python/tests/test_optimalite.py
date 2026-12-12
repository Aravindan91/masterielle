"""Tests d'optimalité : YDS contre un solveur qui ne connaît rien de YDS.

Le critère de fin de l'étape E2 : sur des instances aléatoires, l'énergie de YDS doit être égale
à l'optimum trouvé indépendamment (ici : le solveur numérique de `bruteforce.py`).
"""

import random
from fractions import Fraction

from bruteforce import checked_lower_bound as lower_bound
from certificate import best_family
from yds import Job, check_instance, energy, is_feasible, yds

TOLERANCE = 1e-6


def instance_faisable(jobs: list[Job]) -> bool:
    # Une seule source de vérité : check_instance de yds.py. Attention, une densité
    # supérieure à 1 est LÉGALE (le modèle n'a pas de vitesse maximale).
    try:
        check_instance(jobs)
    except ValueError:
        return False
    return True


def test_energie_egale_a_l_optimum_numerique() -> None:
    rng = random.Random(11)
    comparees = 0
    essais = 0

    while comparees < 40 and essais < 400:
        essais += 1
        jobs = []
        for i in range(rng.randint(1, 4)):
            release = rng.randint(0, 6)
            jobs.append(Job(i, release, release + rng.randint(1, 4), rng.randint(1, 4)))
        if not instance_faisable(jobs):
            continue

        segments = yds(jobs)
        assert is_feasible(jobs, segments), jobs

        valeur = float(energy(segments))
        minorant = lower_bound(jobs)
        borne, _ = best_family(jobs)

        # Les deux bornes sont des minorants : aucune ne peut dépasser YDS.
        assert float(borne) <= valeur + TOLERANCE, jobs
        assert minorant <= valeur + TOLERANCE, (jobs, valeur, minorant)

        # Si le minorant rejoint YDS, l'optimalité est établie à TOLERANCE près.
        assert abs(minorant - valeur) <= TOLERANCE, (jobs, valeur, minorant)
        comparees += 1


def test_cas_piege_ou_la_borne_est_trop_faible() -> None:
    # B = [4, 5] travail 1 force la vitesse 1 : la borne (9/5) ne peut pas être atteinte,
    # l'optimum est 2 et c'est bien ce que donne YDS.
    jobs = [Job(0, 2, 6, 1), Job(1, 4, 5, 1), Job(2, 1, 4, 1)]
    segments = yds(jobs)

    assert is_feasible(jobs, segments)
    assert energy(segments) == 2
    assert best_family(jobs)[0] == Fraction(9, 5)
    assert abs(lower_bound(jobs) - 2.0) <= TOLERANCE


def test_minorant_sur_une_seule_tache() -> None:
    """Cas épinglé à la main : [0,4] de travail 5, une seule contrainte.

    L(λ) = 5λ − 4·λ²/4 = 5λ − λ², maximisée en λ = 5/2, valeur 25/4. Toute erreur de
    coefficient (le /4, le /2 du gradient) casse ce nombre.
    """
    assert abs(lower_bound([Job(0, 0, 4, 5)]) - 25 / 4) < 1e-9


def test_stationnarite_des_multiplicateurs() -> None:
    """Au point retourné, ∂L/∂λ_I = charge_I − Σ_{k∈I} dt_k·Λ_k/2 doit être ≈ 0 si λ_I > 0.

    Condition locale, indépendante de l'expression utilisée pour calculer la valeur : elle
    attrape une erreur de gradient, que le test de valeur ne verrait pas.
    """
    from bruteforce import _solve_dual

    jobs = [Job(0, 0, 4, 5), Job(1, 2, 6, 3)]
    solved = _solve_dual(jobs)
    assert solved is not None

    result, matrix, charge, dt = solved
    lam = result.x
    weight = lam @ matrix
    gradient = charge - matrix @ (dt * weight) / 2.0

    actifs = [i for i, value in enumerate(lam) if value > 1e-9]
    assert actifs
    for i in actifs:
        assert abs(gradient[i]) <= 1e-6, (i, gradient[i])
