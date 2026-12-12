"""Borne inférieure exacte : la meilleure famille d'intervalles disjoints.

Pour tout ordonnancement faisable et toute famille d'intervalles deux à deux disjoints
`U1, …, Uk`, on a (Cauchy–Schwarz, voir `docs/spec.md` §5) :

    énergie  ≥  Σ charge(Ui)² / longueur(Ui)

La plus grande valeur possible de cette somme est donc une **borne inférieure** de l'énergie
optimale. Si l'énergie de YDS vaut cette borne, alors YDS est **optimal**, et la famille qui
l'atteint est exactement le **certificat** à donner au vérificateur Lean.

**Attention, cette borne n'est pas toujours atteignable.** Contre-exemple :

    A = [2, 6] travail 1 ; B = [4, 5] travail 1 ; C = [1, 4] travail 1

La borne vaut 9/5 (intervalle [1, 6] : 3²/5), mais B impose à lui seul la vitesse 1 sur [4, 5],
donc 9/5 est impossible : l'optimum est 2, et c'est bien ce que donne YDS. Autrement dit, le
critère est **suffisant pour certifier** mais **pas complet** : il certifie environ 92 % des
instances. Quand il n'est pas atteint, il faut l'optimum numérique de `bruteforce.py`.
"""

from __future__ import annotations

from bisect import bisect_right
from fractions import Fraction

from yds import Job, load


def candidates(jobs: list[Job]) -> list[tuple[Fraction, Fraction, Fraction]]:
    """Tous les intervalles à bornes remarquables qui contiennent au moins une tâche."""
    points = sorted({job.release for job in jobs} | {job.deadline for job in jobs})
    result = []
    for i, a in enumerate(points):
        for b in points[i + 1 :]:
            charge = load(jobs, a, b)
            if charge > 0:
                result.append((a, b, charge))
    return result


def bound_of(a: Fraction, b: Fraction, charge: Fraction) -> Fraction:
    """Terme de la borne pour un intervalle : charge² / longueur."""
    return charge * charge / (b - a)


def best_family(jobs: list[Job]) -> tuple[Fraction, list[tuple[Fraction, Fraction, Fraction]]]:
    """Meilleure famille d'intervalles disjoints (programmation dynamique).

    Renvoie ``(borne, famille)``. Les intervalles sont triés par date de fin ; pour chaque
    préfixe, on garde le meilleur choix entre « prendre le dernier intervalle » (et se
    raccrocher au dernier préfixe qui finit avant son début) et « ne pas le prendre ».
    """
    intervals = sorted(candidates(jobs), key=lambda item: item[1])
    count = len(intervals)
    ends = [item[1] for item in intervals]

    best = [Fraction(0)] * (count + 1)
    previous = [0] * (count + 1)
    taken = [False] * (count + 1)

    for i in range(1, count + 1):
        a, b, charge = intervals[i - 1]
        # Nombre d'intervalles qui se terminent au plus tard en a : ils sont compatibles.
        compatible = bisect_right(ends, a)

        with_current = best[compatible] + bound_of(a, b, charge)
        if with_current > best[i - 1]:
            best[i] = with_current
            previous[i] = compatible
            taken[i] = True
        else:
            best[i] = best[i - 1]
            previous[i] = i - 1
            taken[i] = False

    family = []
    i = count
    while i > 0:
        if taken[i]:
            family.append(intervals[i - 1])
            i = previous[i]
        else:
            i -= 1

    family.reverse()
    return best[count], family


def best_family_naive(jobs: list[Job]) -> Fraction:
    """Même borne, mais en essayant **tous** les sous-ensembles d'intervalles.

    Sert uniquement à tester ``best_family`` : c'est trop lent dès qu'il y a beaucoup
    d'intervalles, mais sur de très petites instances ça permet de comparer les deux.
    """
    intervals = candidates(jobs)
    best = Fraction(0)

    for mask in range(1 << len(intervals)):
        chosen = [intervals[k] for k in range(len(intervals)) if mask >> k & 1]
        chosen.sort(key=lambda item: item[0])

        disjoints = all(chosen[k][1] <= chosen[k + 1][0] for k in range(len(chosen) - 1))
        if not disjoints:
            continue

        total = sum((bound_of(a, b, charge) for a, b, charge in chosen), Fraction(0))
        if total > best:
            best = total

    return best
