"""Campagne fuzz 4 : nouveau modèle (vitesse non bornée, densités > 1 légales).

Vérifie le yds.py MODIFIÉ : pas de crash (hors ValueError attendue sur r=d,w>0),
sortie toujours faisable (F1-F4, mon checker), énergie == opt certifié exact
(KKT en Fractions) ou == borne duale ; jamais en dessous de la borne.
"""
import random
import sys
from fractions import Fraction as F

import audit as A
from audit import (my_energy, my_feasible, independent_optimum,
                   lower_bound_family, mk)
import yds as Y


def check(raw):
    jobs = mk(raw)
    try:
        segs = Y.yds(jobs)
    except ValueError:
        return "valueerror", "", None
    except Exception as e:  # noqa: BLE001
        return "crash", f"{type(e).__name__}: {e}", None
    feas, why = my_feasible(jobs, segs)
    e_t = my_energy(segs)
    if not feas:
        return "infeas_out", f"({why})", None
    opt, wit, cert, diag = independent_optimum(jobs)
    lb, fam = lower_bound_family(jobs)
    if e_t < lb:
        return "below_lb", f"E={e_t} < LB={lb}", None
    if opt is not None:
        if e_t != opt:
            return "subopt", f"E={e_t} != opt={opt}", None
        return "ok", "", e_t
    if e_t == lb:
        return "ok_lb", "", e_t
    return "uncertified", f"E={e_t} LB={lb} {diag}", None


def rnd(rng, nmax=5, dmax=10, wmax=5):
    while True:
        n = rng.randint(1, nmax)
        raw = []
        for i in range(n):
            r = rng.randint(0, dmax)
            d = rng.randint(r, dmax)
            w = rng.randint(0, wmax)
            if r == d and w > 0:
                break
            raw.append((r, d, w))
        if len(raw) == n:
            return raw


def main():
    rng = random.Random(20241213)
    stats = {}
    probs = []
    N = 1500
    for it in range(N):
        raw = rnd(rng)
        st, msg, e = check(raw)
        stats[st] = stats.get(st, 0) + 1
        if st not in ("ok", "ok_lb"):
            probs.append((raw, st, msg))
    # familles ciblées densité > 1
    fam = [
        [(0, 1, 3), (0, 1, 4)],                      # fenêtre unité surchargée
        [(0, 2, 4), (1, 3, 4)],                      # chevauchement serré
        [(0, 4, 5)],                                 # simple densité 5/4
        [(0, 4, 20), (3, 4, 3)],                     # très dense + unité pleine
        [(0, 2, 6), (0, 2, 6), (2, 4, 4)],           # doublons denses
        [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5)],  # chaîne dense
        [(0, 10, 30), (0, 1, 1), (9, 10, 1), (5, 5, 0)],
        [(1, 3, 8), (0, 6, 6), (3, 3, 0), (6, 8, 2)],
        [(0, 3, 9), (2, 4, 4), (4, 7, 6), (6, 6, 0)],
        [(0, 5, 12), (1, 2, 3), (2, 4, 5), (4, 5, 2), (3, 3, 0)],
    ]
    # régressions des crashs d'origine
    reg = [
        [(0, 4, 1), (5, 5, 0)], [(3, 3, 0)], [(0, 4, 1), (2, 2, 0), (5, 5, 0)],
        [(0, 8, 2), (1, 7, 2), (3, 3, 0), (9, 9, 0)],
        [(1, 6, 1), (10, 10, 0), (10, 10, 0)],
    ]
    for name, set_ in (("famille", fam), ("régression", reg)):
        for raw in set_:
            st, msg, e = check(raw)
            stats[name + ":" + st] = stats.get(name + ":" + st, 0) + 1
            if st not in ("ok", "ok_lb", "valueerror"):
                probs.append((raw, name, st + " " + msg))
    print("instances aléatoires:", N, "| statuts:", stats)
    if probs:
        print(f"== {len(probs)} PROBLÈMES ==")
        for raw, st, msg in probs[:15]:
            print("-", raw, "|", st, "|", msg)
    else:
        print("AUCUN PROBLÈME")


if __name__ == "__main__":
    main()
