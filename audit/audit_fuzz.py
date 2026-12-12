"""Comparaison massive their_yds vs mon optimum certifié."""
import random
import sys
from fractions import Fraction as F

from audit import (independent_optimum, instance_feasible, lower_bound_family,
                   mk, my_energy, my_feasible)
from yds import Job, yds as their_yds, energy as their_energy


def check_instance(raw, tag, verbose=False):
    """Renvoie (statut, message)."""
    if not raw:
        # liste vide : leur yds doit rendre [] et l'énergie est 0
        try:
            segs = their_yds([])
            okk = segs == [] and my_energy(segs) == 0
            return ("ok", "liste vide -> []") if okk else ("bug", "liste vide mal gérée")
        except Exception as e:  # noqa: BLE001
            return "crash", f"liste vide: exception {type(e).__name__}: {e}"
    jobs = mk(raw)
    try:
        segs = their_yds(jobs)
    except Exception as e:  # noqa: BLE001
        return "crash", f"exception {type(e).__name__}: {e}"
    feas, why = my_feasible(jobs, segs)
    e_theirs = my_energy(segs)
    opt, wit, cert, diag = independent_optimum(jobs)
    lb, fam = lower_bound_family(jobs)
    if not feas:
        return "infeasible_out", f"sortie infaisable ({why}) énergie={e_theirs}"
    if opt is None:
        # pas d'optimum certifié : compare float + borne inf
        if cert is False:
            return "uncertified", f"diag={diag}; E={e_theirs}; LB={lb}"
        return "uncertified", f"diag={diag}; E={e_theirs}; LB={lb}"
    if e_theirs < lb:
        return "below_lb", f"E={e_theirs} < LB={lb} (impossible si faisable) — witness E={my_energy(wit)}"
    if e_theirs != opt:
        return "subopt", f"E_yds={e_theirs} > opt={opt} (witness {my_energy(wit)}); LB={lb}"
    return "ok", f"E={e_theirs} = opt certifié; LB={lb}"


def main():
    random.seed(20241213)
    n_target = 250
    stats = {}
    problems = []
    tested = 0
    attempts = 0
    while tested < n_target and attempts < 20000:
        attempts += 1
        k = random.randint(1, 4)
        raw = []
        for i in range(k):
            r = random.randint(0, 8)
            d = random.randint(r, 8)
            w = random.randint(1, 4)
            raw.append((r, d, w))
        if not instance_feasible(mk(raw)):
            continue
        tested += 1
        status, msg = check_instance(raw, "rand")
        stats[status] = stats.get(status, 0) + 1
        if status != "ok":
            problems.append((raw, status, msg))

    # familles ciblées
    targeted = {
        "fenêtre unité x2": [(2, 3, 1), (3, 4, 1)],
        "fenêtre unité x4": [(0, 1, 1), (2, 3, 1), (5, 6, 1), (7, 8, 1)],
        "fenêtres identiques": [(0, 4, 1), (0, 4, 2), (0, 4, 1)],
        "identiques serrées": [(2, 5, 2), (2, 5, 1), (2, 5, 1)],
        "large + étroites": [(0, 8, 4), (2, 3, 1), (5, 6, 1)],
        "large + 2 étroites": [(0, 8, 3), (1, 2, 1), (4, 5, 1), (6, 7, 1)],
        "disjointes": [(0, 2, 1), (6, 8, 1)],
        "disjointes 3": [(0, 2, 2), (3, 5, 1), (6, 8, 3)],
        "chaine emboîtée": [(0, 8, 2), (1, 7, 2), (2, 6, 2), (3, 5, 2)],
        "r=d w=0 inséré": [(0, 4, 1), (5, 5, 0)],
        "r=d w=0 intérieur": [(0, 4, 1), (2, 2, 0), (5, 5, 0)],
        "travail 0 seul": [(3, 3, 0)],
        "liste vide": [],
        "une tâche": [(0, 4, 2)],
        "zero work fenêtre": [(0, 4, 0), (1, 3, 1)],
        "bordes égaux": [(0, 2, 1), (0, 2, 1), (2, 4, 1)],
        "recouvrement partiel": [(0, 3, 1), (2, 5, 1), (4, 8, 1)],
        "dates lointaines": [(0, 40, 2), (38, 42, 1)],
    }
    for name, raw in targeted.items():
        status, msg = check_instance(raw, name)
        stats[status] = stats.get(status, 0) + 1
        if status != "ok":
            problems.append((raw, f"[{name}] {status}", msg))

    print("instances testées (aléatoires faisables):", tested, "| tentées:", attempts)
    print("statuts:", stats)
    print()
    if problems:
        print(f"=== {len(problems)} PROBLÈMES ===")
        for raw, status, msg in problems[:40]:
            feas = instance_feasible(mk(raw)) if raw else True
            tag = "FEASIBLE" if feas else "infeasible(instance)"
            print(f"- {status} [{tag}]\n    instance={raw}\n    {msg}")
    else:
        print("Aucun problème détecté.")


if __name__ == "__main__":
    main()
