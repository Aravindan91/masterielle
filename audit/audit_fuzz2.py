"""Campagne agressive : 1000+ instances faisables, familles adverses, work=0 inclus."""
import random
import sys
from fractions import Fraction as F

from audit import (independent_optimum, instance_feasible, lower_bound_family,
                   mk, my_energy, my_feasible)
from yds import yds as their_yds


def check(raw):
    """Renvoie (statut, msg, details)."""
    jobs = mk(raw)
    try:
        segs = their_yds(jobs)
    except Exception as e:  # noqa: BLE001
        return "crash", f"exception {type(e).__name__}: {e}", None
    feas, why = my_feasible(jobs, segs)
    e_t = my_energy(segs)
    if not feas:
        return "infeas_out", f"sortie infaisable ({why})", None
    lb, fam = lower_bound_family(jobs)
    if e_t < lb:
        return "below_lb", f"E={e_t} < LB={lb} — contradiction", None
    opt, wit, cert, diag = independent_optimum(jobs)
    if opt is not None:
        if e_t != opt:
            return "SUBOPT", f"E_yds={e_t} > opt_certifie={opt} (LB={lb})", (e_t, opt, wit)
        return "ok", f"E={e_t}=opt certifié", None
    if e_t == lb:
        return "ok_lb", f"E={e_t}=borne_inf={lb} (optimalité prouvée par dualité faible)", None
    return "uncertified", f"E={e_t}; LB={lb}; diag={diag}", None


def main():
    random.seed(777)
    stats = {}
    problems = []
    n_target, tested, attempts = 1000, 0, 0
    while tested < n_target and attempts < 60000:
        attempts += 1
        k = random.randint(1, 5)
        raw = []
        for i in range(k):
            r = random.randint(0, 10)
            d = random.randint(r, 10)
            w = random.randint(0, 5)
            raw.append((r, d, w))
        if not instance_feasible(mk(raw)):
            continue
        tested += 1
        st, msg, det = check(raw)
        stats[st] = stats.get(st, 0) + 1
        if st not in ("ok", "ok_lb"):
            problems.append((raw, st, msg))

    # familles adverses
    fams = {}
    # fenêtres identiques très serrées
    for k in range(1, 6):
        fams[f"identiques k={k} (serré)"] = [(2, 6, 4 // k if 4 % k else 4 // k) for _ in range(k)]
    fams["identiques x3 exact"] = [(0, 3, 1), (0, 3, 1), (0, 3, 1)]
    fams["identiques x2 exact"] = [(1, 3, 1), (1, 3, 1)]
    fams["identiques x4 exact"] = [(0, 4, 1), (0, 4, 1), (0, 4, 1), (0, 4, 1)]
    # chaîne emboîtée serrée
    fams["chaine emboitée"] = [(0, 8, 2), (1, 7, 2), (2, 6, 2), (3, 5, 2)]
    fams["chaine 3"] = [(0, 6, 1), (1, 5, 1), (2, 4, 1)]
    # zero-work dispersés
    fams["zero-work bord"] = [(0, 0, 0), (2, 4, 2)]
    fams["zero-work millieu"] = [(0, 6, 3), (3, 3, 0), (5, 5, 0)]
    fams["zero-work fin"] = [(0, 4, 2), (4, 4, 0)]
    fams["zero-work avant"] = [(0, 0, 0), (1, 1, 0), (2, 6, 2)]
    fams["zero-work interieur plusieurs"] = [(0, 8, 4), (2, 2, 0), (4, 4, 0), (6, 6, 0)]
    fams["zero-work double meme date"] = [(0, 4, 1), (3, 3, 0), (3, 3, 0), (7, 7, 0)]
    # instances exactement remplies (vitesse 1 partout obligatoire)
    fams["rempli exact 2"] = [(0, 2, 1), (0, 2, 1)]
    fams["rempli exact 3"] = [(0, 3, 1), (0, 3, 1), (0, 3, 1)]
    fams["rempli 0-8"] = [(0, 8, 2), (0, 8, 2), (2, 6, 2), (3, 5, 2)]
    # recouvrements décalés d'une unité
    fams["dominos"] = [(0, 2, 1), (1, 3, 1), (2, 4, 1), (3, 5, 1)]
    fams["dominos serres"] = [(0, 2, 2), (1, 3, 1), (2, 4, 2)]
    # duplication
    fams["dupliquée"] = [(1, 5, 2), (1, 5, 2)]
    # travail énorme fenêtre unité + autour
    fams["unité pleine + marge"] = [(0, 3, 1), (1, 2, 1), (2, 4, 1)]
    # asymétrique
    fams["asym"] = [(0, 10, 3), (1, 2, 1), (8, 9, 1), (3, 7, 2)]

    for name, raw in fams.items():
        st, msg, det = check(raw)
        stats[st] = stats.get(st, 0) + 1
        feas = instance_feasible(mk(raw))
        tag = "FEASIBLE" if feas else "infeasible"
        if st not in ("ok", "ok_lb"):
            problems.append((raw, f"[{name}][{tag}] {st}", msg))
        else:
            print(f"  {name}: {st} ({msg})")

    print("instances aléatoires faisables testées:", tested, "tentées:", attempts)
    print("statuts:", stats)
    if problems:
        print(f"=== {len(problems)} PROBLÈMES ===")
        for raw, st, msg in problems[:60]:
            print(f"- {st}\n    instance={raw}\n    {msg}")
    else:
        print("Aucun problème.")


if __name__ == "__main__":
    main()
