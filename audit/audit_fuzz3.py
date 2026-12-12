"""Campagne 3 : travaux fractionnaires, dates fractionnaires (par mise à l'échelle),
instances plus grandes, dates lointaines.

Mise à l'échelle : si J' = (k·r, k·d, w), alors opt(J) = opt(J')/k et les
ordonnancements se déduisent l'un de l'autre -> comparaison rigoureuse possible
avec des dates en 1/2, 1/3, ...
"""
import math
import random
from fractions import Fraction as F

from audit import (independent_optimum, instance_feasible, lower_bound_family,
                   mk, my_energy, my_feasible)
from yds import yds as their_yds


def check_scaled(raw, k):
    """Compare E_yds(J) à k·opt(J') où J' est J mise à l'échelle par k sur les dates.

    Mapping : S -> S' (temps ×k, vitesse /k) préserve faisabilité et travail,
    et E(S') = E(S)/k  =>  opt(J) = k·opt(J')."""
    jobs = mk(raw)
    try:
        segs = their_yds(jobs)
    except Exception as e:  # noqa: BLE001
        return "crash", f"exception {type(e).__name__}: {e}", None
    feas, why = my_feasible(jobs, segs)
    e_t = my_energy(segs)
    if not feas:
        return "infeas_out", f"sortie infaisable ({why})", None
    scaled = mk([(r * k, d * k, w) for (r, d, w) in raw])
    opt, wit, cert, diag = independent_optimum(scaled)
    if opt is None:
        lb, fam = lower_bound_family(scaled)
        if e_t == k * lb:
            return "ok_lb", f"E={e_t}=k·borne_inf", None
        return "uncertified", f"E={e_t}; k·LB={k * lb}; diag={diag}", None
    if e_t != k * opt:
        return "SUBOPT", f"E_yds={e_t} != k·opt_scaled={k * opt}", (e_t, opt, wit)
    return "ok", f"E={e_t}=k·opt certifié", None


def lcm(a, b):
    return abs(a * b) // math.gcd(a, b)


def main():
    random.seed(31337)
    stats = {}
    problems = []

    # ---- travaux fractionnaires, dates entières
    tested = 0
    attempts = 0
    while tested < 300 and attempts < 20000:
        attempts += 1
        kjobs = random.randint(1, 4)
        raw = []
        for i in range(kjobs):
            r = random.randint(0, 8)
            d = random.randint(r, 8)
            w = F(random.randint(1, 12), random.choice([1, 2, 3, 4]))
            raw.append((r, d, w))
        if not instance_feasible(mk(raw)):
            continue
        tested += 1
        st, msg, det = check_scaled(raw, 1)
        stats["fracw_" + st] = stats.get("fracw_" + st, 0) + 1
        if st not in ("ok", "ok_lb"):
            problems.append((raw, f"[travaux frac] {st}", msg))

    # ---- dates fractionnaires (grille 1/2 et 1/3), travaux entiers ou fractionnaires
    tested = 0
    attempts = 0
    while tested < 300 and attempts < 20000:
        attempts += 1
        kjobs = random.randint(1, 4)
        raw = []
        for i in range(kjobs):
            r = F(random.randint(0, 16), random.choice([2, 3]))
            d = r + F(random.randint(0, 16), random.choice([2, 3]))
            w = F(random.randint(1, 8), random.choice([1, 2]))
            raw.append((r, d, w))
        if not instance_feasible(mk(raw)):
            continue
        tested += 1
        k = 1
        for (r, d, w) in raw:
            for v in (r, d):
                k = lcm(k, v.denominator)
        st, msg, det = check_scaled(raw, k)
        stats["fracd_" + st] = stats.get("fracd_" + st, 0) + 1
        if st not in ("ok", "ok_lb"):
            problems.append((raw, f"[dates frac k={k}] {st}", msg))

    # ---- instances plus grandes
    tested = 0
    attempts = 0
    while tested < 200 and attempts < 20000:
        attempts += 1
        kjobs = random.randint(5, 8)
        raw = []
        for i in range(kjobs):
            r = random.randint(0, 14)
            d = random.randint(r, 14)
            w = random.randint(0, 6)
            raw.append((r, d, w))
        if not instance_feasible(mk(raw)):
            continue
        tested += 1
        st, msg, det = check_scaled(raw, 1)
        stats["big_" + st] = stats.get("big_" + st, 0) + 1
        if st not in ("ok", "ok_lb"):
            problems.append((raw, f"[grandes] {st}", msg))

    # ---- dates lointaines (LB seule + faisabilité, pas de QP)
    far = [
        [(0, 1000000, 1), (999999, 1000000, 1)],
        [(0, 1000000, 999998), (999999, 1000000, 1)],
        [(0, 1000000, 1), (2, 1000000, 1), (500000, 1000000, 3)],
        [(123456, 123457, 1), (999999, 1000000, 1)],
    ]
    for raw in far:
        jobs = mk(raw)
        feas_inst = instance_feasible(jobs)
        try:
            segs = their_yds(jobs)
            feas, why = my_feasible(jobs, segs)
            e_t = my_energy(segs)
            lb, fam = lower_bound_family(jobs)
            st = "ok_lb" if (feas and e_t == lb) else ("infeas_out" if not feas else "uncertified_far")
            msg = f"E={e_t}; LB={lb}; faisable={feas}"
            stats["far_" + st] = stats.get("far_" + st, 0) + 1
            if st != "ok_lb":
                problems.append((raw, f"[lointaines][{'FEASIBLE' if feas_inst else 'infeasible'}] {st}", msg))
        except Exception as e:  # noqa: BLE001
            stats["far_crash"] = stats.get("far_crash", 0) + 1
            problems.append((raw, "[lointaines] crash", f"{type(e).__name__}: {e}"))

    print("statuts:", stats)
    if problems:
        print(f"=== {len(problems)} PROBLÈMES ===")
        for raw, st, msg in problems[:50]:
            print(f"- {st}\n    instance={raw}\n    {msg}")
    else:
        print("Aucun problème.")


if __name__ == "__main__":
    main()
