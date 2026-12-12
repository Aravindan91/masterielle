"""Minorant de l'énergie optimale, calculé sans rien savoir de YDS.

But : vérifier `yds()` avec une méthode **indépendante**. Si ce minorant égale l'énergie de YDS,
alors YDS est optimal — ce n'est pas une coïncidence numérique, c'est un encadrement.

## Le principe

Soit `s` un profil de vitesse réalisable. On le moyenne sur chaque petit pas de la grille
(`s̄_k = travail du pas / dt`). Par l'inégalité de Jensen, appliquée pas par pas :

    Σ_k s̄_k² dt_k  ≤  ∫ s² dt

et les contraintes restent vraies, puisque le travail fourni dans chaque fenêtre ne change pas.
Autrement dit : **le meilleur profil constant par pas est au moins aussi bon que n'importe quel
profil réalisable**. On minimise donc sur ce plus grand ensemble, ce qui donne un minorant :

    minorant  ≤  optimum  ≤  énergie(YDS)

Les contraintes sont celles du problème, et elles seules : pour tout intervalle `[a, b]` dont
les bornes sont des dates remarquables, le travail des tâches entièrement contenues dans
`[a, b]` doit être fourni dans `[a, b]` :

    Σ_{pas ⊂ [a,b]} s̄_k dt_k   ≥   charge(a, b)

Aucune borne supérieure sur la vitesse : le modèle n'en a pas (`docs/spec.md`, décision D6).

## On calcule la fonction duale, pas la valeur du solveur

Piège à éviter : prendre la valeur renvoyée par un solveur primal ne prouve rien. Un point
faisable mais non optimal peut être **au-dessus** de l'optimum ; l'écrire « minorant » serait
faux, et l'égalité avec YDS ne démontrerait alors rien.

Ici on maximise donc la fonction duale `L(λ)` (voir `lower_bound`) : par dualité faible,
`L(λ) ≤ optimum` pour **tout** `λ ≥ 0`. Une optimisation partielle donne un minorant plus
faible, jamais un minorant faux. Le résultat est donc sûr par construction, même si le solveur
s'arrête avant convergence.

Minimiser directement sur les affectations « tâche × pas » donnerait le même encadrement, mais
avec `nombre_de_tâches × nombre_de_pas` variables au lieu de `nombre_de_pas`, et le solveur n'y
converge pas dès que les densités dépassent 1.

Ce module a besoin de `numpy` et `scipy` : il sert aux tests et aux expériences, pas au projet.
"""

from __future__ import annotations

from fractions import Fraction

import numpy as np
from scipy.optimize import minimize

from yds import Job, load

# Nombre de pas découpant chaque intervalle entre deux dates remarquables.
SUBSTEPS = 8


def time_grid(jobs: list[Job], substeps: int = SUBSTEPS) -> list[Fraction]:
    """Dates remarquables, chacune suivie de `substeps` points intermédiaires.

    Les arêtes sont exactes (rationnelles) : `a + (b − a)·j/8` est un rationnel, pas un
    flottant. On ne convertit en flottant que les longueurs `dt`, au moment de les donner au
    solveur. Le test d'appartenance d'un pas à un intervalle est donc exact : plus besoin de
    tolérance `eps`, et le risque de sous-compter un pas disparaît au lieu d'être surveillé.
    """
    points = sorted({job.release for job in jobs} | {job.deadline for job in jobs})
    edges: list[Fraction] = []
    for start, end in zip(points, points[1:]):
        for step in range(substeps):
            edges.append(start + (end - start) * Fraction(step, substeps))
    edges.append(points[-1])
    return edges


def _solve_dual(jobs: list[Job], substeps: int = SUBSTEPS):
    """Maximise la fonction duale et renvoie (résultat, matrice, charges, dt), ou None."""
    if not jobs:
        return None

    edges = time_grid(jobs, substeps)
    steps = len(edges) - 1
    if steps <= 0:
        return None

    dt = np.array([float(edges[k + 1] - edges[k]) for k in range(steps)])

    # Une ligne par couple de dates remarquables : quels pas sont contenus dans l'intervalle.
    # L'appartenance est testée en arithmétique rationnelle exacte, sans tolérance.
    rows = []
    charges = []
    dates = sorted({job.release for job in jobs} | {job.deadline for job in jobs})
    for i, start in enumerate(dates):
        for end in dates[i + 1 :]:
            charge = float(load(jobs, start, end))
            if charge <= 0:
                continue
            inside = [k for k in range(steps) if edges[k] >= start and edges[k + 1] <= end]
            if not inside:
                continue
            row = np.zeros(steps)
            row[inside] = 1.0
            rows.append(row)
            charges.append(charge)

    if not rows:
        return None

    matrix = np.array(rows)          # matrix[i, k] = 1 si le pas k est dans l'intervalle i
    charge = np.array(charges)

    def negative_dual(lam: np.ndarray) -> float:
        weight = lam @ matrix        # Λ_k
        return float(-(charge @ lam) + (dt * weight**2).sum() / 4.0)

    def negative_dual_grad(lam: np.ndarray) -> np.ndarray:
        weight = lam @ matrix
        return -charge + (matrix @ (dt * weight)) / 2.0

    result = minimize(
        negative_dual,
        np.zeros(len(charges)),
        jac=negative_dual_grad,
        method="L-BFGS-B",
        bounds=[(0.0, None)] * len(charges),
        options={"maxiter": 5000, "ftol": 1e-16, "gtol": 1e-12},
    )
    return result, matrix, charge, dt


def lower_bound(jobs: list[Job], substeps: int = SUBSTEPS) -> float:
    """Minorant de l'énergie optimale, **garanti** quelle que soit la convergence du solveur.

    On maximise la fonction duale. Pour tout multiplicateur `λ ≥ 0`, la dualité faible donne

        L(λ) = Σ_i λ_i · charge_i  −  Σ_k dt_k · Λ_k² / 4        avec  Λ_k = Σ_{i ∋ k} λ_i

    et `L(λ) ≤ optimum` **toujours**. Maximiser `L` sur `λ ≥ 0` est un problème concave :
    une optimisation partielle reste donc valide, elle donne juste un minorant plus faible.

    C'est la différence essentielle avec « prendre la valeur renvoyée par un solveur primal » :
    un point primal faisable mais non optimal peut être **au-dessus** de l'optimum, donc ne rien
    prouver. Ici, on ne peut jamais se tromper dans le bon sens.
    """
    solved = _solve_dual(jobs, substeps)
    if solved is None:
        return 0.0

    result, matrix, charge, dt = solved

    # On renvoie `-result.fun`, la valeur de la fonction qu'on vient de minimiser. Ne PAS
    # réécrire la formule ici : une erreur de signe y serait invisible tant que l'optimisation
    # converge (par dualité forte, L(λ*) = Σ dt·Λ²/4 = l'optimum) et n'apparaîtrait que sur les
    # instances où le solveur cale. C'est exactement le bug qui a produit 447 fausses anomalies.
    return float(-result.fun)


def checked_lower_bound(jobs: list[Job], substeps: int = SUBSTEPS) -> float:
    """Comme `lower_bound`, mais vérifie l'invariant `minorant ≤ énergie(YDS)`.

    L'appel à `yds()` ne sert **jamais** au calcul : c'est uniquement un détecteur de bug.
    L'invariant est sans faux positif : un minorant qui dépasse un ordonnancement réel est
    forcément faux (un minorant au-dessus de l'optimum n'existe pas). C'est ce test qui avait
    révélé une erreur de signe, avec 447 fausses anomalies.

    Une première garde, fondée sur un profil « plafond de densité » (faisable, donc majorant),
    a été essayée puis abandonnée : réinjectée avec l'erreur de signe, elle ne la détectait pas.
    """
    from yds import energy, yds

    value = lower_bound(jobs, substeps)
    reference = float(energy(yds(jobs)))
    if value > reference + 1e-6:
        raise AssertionError(
            f"minorant invalide : {value} > énergie de YDS {reference}. "
            "Une contrainte est mal écrite, ou le signe de la fonction duale est faux."
        )
    return value
