"""Audit indépendant de python/yds.py — ne modifie aucun fichier du dépôt.

Méthode indépendante de YDS :
  1. QP exact : la vitesse optimale est constante sur chaque intervalle unité
     [i, i+1] (dates entières), d'où  min Σ s_i²  s.t.  Σ_{[k,m)} s_i >= L(k,m), s >= 0.
     Résolution float (scipy) puis CERTIFICATION KKT exacte en Fraction.
  2. Ordonnancement EDF au profil optimal -> witness faisable vérifié.
  3. Borne inférieure exacte : max sur familles d'intervalles à bornes-dates
     disjoints de  Σ load(I)²/|I|  (weak duality, valable pour tout schedule).
Décision :  E(yds) == opt_certifié  -> optimal prouvé.
            E(yds) >  opt_certifié  -> sous-optimal prouvé (witness plus faible).
"""

import itertools
import json
import os
import random
import sys
import tempfile
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "python"))

from yds import Job, Segment, yds as their_yds, energy as their_energy  # noqa: E402

# ---------------------------------------------------------------- vérificateur
def my_feasible(jobs, segs):
    """F1..F4, écrit indépendamment."""
    by_id = {}
    for j in jobs:
        if j.id in by_id:
            return False, "id dupliqué"
        by_id[j.id] = j
    for s in segs:
        if s.speed < 0 or s.end < s.start:
            return False, "F4 violé"
    ivs = sorted((s.start, s.end) for s in segs if s.end > s.start)
    for (a1, b1), (a2, b2) in zip(ivs, ivs[1:]):
        if a2 < b1:
            return False, "F1 chevauchement"
    for s in segs:
        if s.job is None:
            continue
        if s.job not in by_id:
            return False, "segment de tâche inconnue"
        j = by_id[s.job]
        if s.start < j.release or s.end > j.deadline:
            return False, "F2 hors fenêtre"
    done = {j.id: F(0) for j in jobs}
    for s in segs:
        if s.job is not None:
            done[s.job] += (s.end - s.start) * s.speed
    for j in jobs:
        if done[j.id] != j.work:
            return False, f"F3 tâche {j.id}: {done[j.id]} != {j.work}"
    return True, "ok"


def my_energy(segs):
    return sum(((s.end - s.start) * s.speed ** 2 for s in segs), F(0))


# ------------------------------------------------- instance faisable ? (définition)
def instance_feasible(jobs):
    """Modèle D6 (vitesse non bornée) : seul r = d avec w > 0 est infaisable.

    Une densité > 1 est légale : le processeur peut aller plus vite que 1.
    """
    return not any(j.release == j.deadline and j.work > 0 for j in jobs)


# --------------------------------------------------------- mon QP exact + EDF
def unit_qp(jobs, lo, hi):
    """Contraintes entières : pour 0 <= (à décaler) k < m <= hi : Σ_{[k,m)} s >= L(k,m)."""
    n = int(hi - lo)
    cons = []  # (i0, i1, L) indices relatifs : sum s[i0:i1] >= L
    pts = sorted({j.release for j in jobs} | {j.deadline for j in jobs})
    for a in pts:
        for b in pts:
            if b <= a:
                continue
            L = sum((j.work for j in jobs if a <= j.release and j.deadline <= b), F(0))
            if L <= 0:
                continue
            cons.append((int(a - lo), int(b - lo), L))
    total = sum((j.work for j in jobs), F(0))
    if total > 0:
        cons.append((0, n, total))
    cons = sorted(set(cons))
    return n, cons


def gauss_solve_consistent(M, rhs):
    """Gauss exacte, système m×k quelconque (k <= m ou non) ; système peut être
    singulier mais cohérent. Variables non-pivots fixées à 0.
    Renvoie x (taille k) ou None si incompatible."""
    m = len(M)
    k = len(M[0]) if m else len(rhs)
    rows = [M[i][:] + [rhs[i]] for i in range(m)]
    piv_cols = []
    row = 0
    for col in range(k):
        piv = None
        for r in range(row, m):
            if rows[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        rows[row], rows[piv] = rows[piv], rows[row]
        pv = rows[row][col]
        rows[row] = [v / pv for v in rows[row]]
        for r in range(m):
            if r != row and rows[r][col] != 0:
                f = rows[r][col]
                rows[r] = [a - f * b for a, b in zip(rows[r], rows[row])]
        piv_cols.append((row, col))
        row += 1
    # cohérence : lignes sans pivot -> rhs nul (les coeffs sur colonnes libres
    # sont multipliés par des variables fixées à 0)
    for r in range(row, m):
        if rows[r][k] != 0:
            return None
    x = [F(0)] * k
    for r, c in piv_cols:
        x[c] = rows[r][k]
    return x


def independent_rows(active, n):
    """Garde un sous-ensemble de lignes actives linéairement indépendant (exact).
    Renvoie None si incompatible, la liste réduite sinon."""
    basis = []  # (pivot, vec, rhs) avec vec[pivot]=1 et 0 avant pivot
    kept = []
    for (i0, i1, L) in active:
        vec = [F(0)] * n
        for i in range(i0, i1):
            vec[i] = F(1)
        l = F(L)
        for (p, bv, bl) in basis:
            if vec[p] != 0:
                f = vec[p]
                vec = [a - f * b for a, b in zip(vec, bv)]
                l = l - f * bl
        p = next((j for j, v in enumerate(vec) if v != 0), None)
        if p is None:
            if l != 0:
                return None
            continue
        pv = vec[p]
        vec = [v / pv for v in vec]
        l = l / pv
        basis.append((p, vec, l))
        kept.append((i0, i1, L))
    return kept


def qp_certify(n, cons, s_float, max_drops=4):
    """Certifie l'optimum du QP discret via KKT exact. Renvoie (s, energy, ok)."""
    tol = 1e-6
    act = [c for c in cons
           if abs(sum(s_float[c[0]:c[1]]) - float(c[2])) <= tol * max(1.0, float(c[2]))]
    zero = frozenset(i for i in range(n) if s_float[i] <= tol)

    def attempt(active, zerov, perm=None):
        active = list(active)
        if perm is not None:
            active = [active[i] for i in perm]
        free = [i for i in range(n) if i not in zerov]
        k = len(active)
        size = len(free) + k
        M = [[F(0)] * size for _ in range(size)]
        rhs = [F(0)] * size
        col_of_s = {i: p for p, i in enumerate(free)}
        col_of_c = {c: len(free) + p for p, c in enumerate(active)}
        for r, i in enumerate(free):
            M[r][col_of_s[i]] = F(2)
            for c in active:
                if c[0] <= i < c[1]:
                    M[r][col_of_c[c]] = F(-1)
        for q, c in enumerate(active):
            r = len(free) + q
            for i in range(c[0], c[1]):
                if i in col_of_s:
                    M[r][col_of_s[i]] = F(1)
            rhs[r] = c[2]
        sol = gauss_solve_consistent(M, rhs)
        if sol is None:
            return None
        s = [F(0)] * n
        for i in free:
            s[i] = sol[col_of_s[i]]
        lam = {c: sol[col_of_c[c]] for c in active}
        energy = sum(x * x for x in s)
        primal_ok = all(s[i] >= 0 for i in range(n)) and \
            all(sum(s[i0:i1], F(0)) >= L for (i0, i1, L) in cons)
        dual_ok = all(v >= 0 for v in lam.values()) and \
            all(sum((lam[c] for c in active if c[0] <= i < c[1]), F(0)) <= 0
                for i in zerov)
        return s, energy, primal_ok, dual_ok

    def certify_dual(s):
        """Certificat KKT pour un s primal-faisable : cherche lambda >= 0 exact."""
        if any(s[i] < 0 for i in range(n)):
            return None
        if any(sum(s[i0:i1], F(0)) < L for (i0, i1, L) in cons):
            return None
        tight = [c for c in cons if sum(s[c[0]:c[1]], F(0)) == c[2]]
        zerov = {i for i in range(n) if s[i] == 0}
        carriers = [c for c in tight if not any(c[0] <= i < c[1] for i in zerov)]
        free = [i for i in range(n) if s[i] > 0]
        # système : pour chaque unité libre i, somme des lambda des contraintes
        # porteuses contenant i = 2 s_i  (surdéterminé, on veut une solution exacte)
        M0 = [[F(1) if c[0] <= i < c[1] else F(0) for c in carriers] for i in free]
        rhs = [2 * s[i] for i in free]
        if not carriers:
            # aucune contrainte porteuse : il faut 2 s_i = 0 pour tout i libre
            return None if any(v > 0 for v in rhs) else sum(x * x for x in s)
        import itertools as _it
        import random as _random
        k_car = len(carriers)
        if k_car <= 5:
            perms = list(_it.permutations(range(k_car)))
        else:
            rng = _random.Random(7)
            base_perm = list(range(k_car))
            perms = [tuple(base_perm)]
            for _ in range(7):
                shuf = base_perm[:]
                rng.shuffle(shuf)
                perms.append(tuple(shuf))
        for perm in perms:
            cols = [carriers[j] for j in perm]
            M = [[row[j] for j in perm] for row in M0]
            sol = gauss_solve_consistent(M, rhs)
            if sol is None:
                continue
            lam = dict(zip(cols, sol))
            if any(v < 0 for v in lam.values()):
                continue
            if any(sum((lam[c] for c in carriers if c[0] <= i < c[1]), F(0)) != 2 * s[i]
                   for i in free):
                continue
            return sum(x * x for x in s)
        return None

    base = list(act)
    m = len(base)
    tries = [base]
    for d in range(1, max_drops + 1):
        if d > m:
            break
        for combo in itertools.combinations(range(m), d):
            drop = set(combo)
            tries.append([c for p, c in enumerate(base) if p not in drop])
    def perms_for(k):
        if k <= 4:
            return list(itertools.permutations(range(k)))
        if k == 5:
            return [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0), (1, 0, 3, 2, 4), (2, 4, 0, 3, 1)]
        return [(0, 1, 2, 3), (3, 2, 1, 0), (1, 0, 3, 2), (2, 3, 0, 1)]
    budget = 800
    best_primal = None
    for active in tries:
        for perm in [None] + perms_for(len(active)):
            res = attempt(active, zero, perm)
            if res is None:
                continue
            s, energy, pok, dok = res
            if pok and dok:
                return s, energy, True
            if pok and best_primal is None:
                best_primal = s
                e2 = certify_dual(s)
                if e2 is not None:
                    return s, e2, True
            budget -= 1
            if budget <= 0:
                break
        if budget <= 0:
            break
    # génération de contraintes : ajouter les contraintes violées, recommencer
    s0 = best_primal
    for _ in range(30):
        if s0 is None:
            break
        violated = [c for (i0, i1, L) in cons if sum(s0[i0:i1], F(0)) < L]
        if not violated:
            e2 = certify_dual(s0)
            if e2 is not None:
                return s0, e2, True
            break
        worst = min(violated, key=lambda c: sum(s0[c[0]:c[1]], F(0)) - c[2])
        base = sorted(set(base) | {worst})
        zero2 = frozenset(i for i in range(n) if s0[i] == 0) | zero
        got = False
        for perm in [None] + perms_for(min(len(base), 4))[:1]:
            res = attempt(base, zero2, perm)
            if res and res[2]:
                s0 = res[0]
                got = True
                if res[3]:
                    return s0, res[1], True
                e2 = certify_dual(s0)
                if e2 is not None:
                    return s0, e2, True
                break
        if not got:
            break
    return None, None, False


def edf_dispatch(jobs, lo, hi, speeds):
    """EDF au profil speeds (constant sur [i+lo, i+lo+1]). Renvoie segments.
    Précondition : lo, hi entiers (dates entières)."""
    lo, hi = int(lo), int(hi)
    segs = []
    work = {j.id: j.work for j in jobs}
    pending_jobs = [j for j in jobs if j.work > 0]
    events = sorted({F(j.release) for j in pending_jobs} |
                    {F(lo + i) for i in range(hi - lo + 1)})
    t = F(lo)
    guard = 0
    while any(work[j.id] > 0 for j in pending_jobs):
        guard += 1
        if guard > 100000:
            return None
        ready = [j for j in pending_jobs
                 if work[j.id] > 0 and j.release <= t]
        if not ready:
            nxt = min(j.release for j in pending_jobs if work[j.id] > 0)
            t = max(t, nxt)
            continue
        if t >= hi:
            return None  # work restant, plus de temps
        u = min(ready, key=lambda j: (j.deadline, j.release, j.id))
        i = int(t)  # unité contenant t : [i, i+1) ; floor convient aussi pour t entier
        if i >= hi:
            return None
        sp = speeds[i - lo]
        if sp == 0:
            # sauter à la prochaine frontière d'unité
            t = F(lo + (i - lo) + 1)
            continue
        finish = t + work[u.id] / sp
        bounds = [F(lo + (i - lo) + 1), finish]
        arrivals = [j.release for j in pending_jobs
                    if work[j.id] > 0 and j.release > t
                    and (j.deadline, j.release, j.id) < (u.deadline, u.release, u.id)]
        stop = min(bounds + arrivals)
        segs.append(Segment(t, stop, sp, u.id))
        work[u.id] -= (stop - t) * sp
        t = stop
    return segs


def independent_optimum(jobs):
    """Renvoie (opt_certifié: Fraction|None, witness_segs, certified: bool, diag)."""
    if not jobs:
        return F(0), [], True, "instance vide"
    if not instance_feasible(jobs):
        return None, None, False, "instance infaisable"
    lo = min(j.release for j in jobs)
    hi = max(j.deadline for j in jobs)
    n, cons = unit_qp(jobs, lo, hi)
    if n == 0:
        return F(0), [], True, "horizon nul"
    # résolution float
    import numpy as np
    from scipy.optimize import minimize

    def obj(x):
        return float(np.dot(x, x))

    def obj_grad(x):
        return 2 * x

    A = np.zeros((len(cons), n))
    b = np.zeros(len(cons))
    for r, (i0, i1, L) in enumerate(cons):
        A[r, i0:i1] = 1.0
        b[r] = float(L)

    def viol(x):
        # plus grande violation : contraintes A x >= b  ->  violation = max(0, b - Ax)
        return float(max(0.0, np.max(b - A @ x))) if len(cons) else 0.0

    lin = {"type": "ineq", "fun": lambda x: A @ x - b, "jac": lambda x: A}
    bounds = [(0, None)] * n
    # points de départ : faisable trivial + profils quasi uniformes
    total_w = float(sum((j.work for j in jobs), F(0)))
    x_feas = np.array([max([float(c[2]) for c in cons if c[0] <= i < c[1]] or [0.0])
                       for i in range(n)])
    starts = [x_feas, np.full(n, total_w / n), np.full(n, total_w / n * 1.05),
              np.full(n, 0.3), x_feas / 2 + total_w / (2 * n)]
    best = None
    for x0 in starts:
        r = minimize(obj, x0, jac=obj_grad, bounds=bounds, constraints=[lin],
                     method="SLSQP", options={"maxiter": 1000, "ftol": 1e-14})
        if r.success and viol(r.x) <= 1e-8 and (best is None or r.fun < best.fun):
            best = r
    if best is None:
        from scipy.optimize import LinearConstraint
        for x0 in starts[:2]:
            r = minimize(obj, x0, jac=obj_grad, bounds=bounds,
                         constraints=[LinearConstraint(A, b, np.inf)],
                         method="trust-constr", options={"maxiter": 3000, "gtol": 1e-12})
            if viol(r.x) <= 1e-7 and (best is None or r.fun < best.fun):
                best = r
    if best is None:
        return None, None, False, "scipy a échoué"
    s_float = [max(0.0, v) for v in best.x]
    s_exact, energy, ok = qp_certify(n, cons, s_float)
    if not ok:
        return None, None, False, "certification KKT échouée"
    segs = edf_dispatch(jobs, lo, hi, s_exact)
    if segs is None:
        return None, None, False, "EDF a échoué"
    feas, why = my_feasible(jobs, segs)
    if not feas:
        return None, None, False, f"EDF infaisable: {why}"
    e2 = my_energy(segs)
    if e2 != energy:
        return None, None, False, f"EDF énergie {e2} != QP {energy}"
    return energy, segs, True, "certifié"


# ------------------------------------------------------- borne inf (familles)
def lower_bound_family(jobs):
    """max sur familles d'intervalles disjoints (bornes = dates) de Σ load²/len.
    Renvoie (valeur, famille). Weak duality : opt >= valeur."""
    pts = sorted({j.release for j in jobs} | {j.deadline for j in jobs})
    cands = []
    for a in pts:
        for b in pts:
            if b <= a:
                continue
            L = sum((j.work for j in jobs if a <= j.release and j.deadline <= b), F(0))
            if L > 0:
                cands.append((b, a, L * L / (b - a), (a, b)))
    cands.sort()  # par fin, puis début
    ends = [c[0] for c in cands]

    def pred(i):
        # dernier candidat avec fin <= début du candidat i
        s = cands[i][1]
        lo, hi = 0, i - 1
        ans = -1
        while lo <= hi:
            mid = (lo + hi) // 2
            if ends[mid] <= s:
                ans = mid
                lo = mid + 1
            else:
                hi = mid - 1
        return ans

    m = len(cands)
    best = [F(0)] * m
    take = [-1] * m
    for i in range(m):
        skip = best[i - 1] if i > 0 else F(0)
        p = pred(i)
        tk = cands[i][2] + (best[p] if p >= 0 else F(0))
        if tk > skip:
            best[i] = tk
            take[i] = p
        else:
            best[i] = skip
            take[i] = -2
    # reconstruction
    fam = []
    i = m - 1
    while i >= 0:
        if take[i] == -2:
            i -= 1
        elif take[i] == -1:
            fam.append(cands[i][3])
            i = -1
        else:
            fam.append(cands[i][3])
            i = take[i]
    return best[m - 1] if m else F(0), sorted(fam)


# ------------------------------------------------------------------ utilitaires
def mk(jobs_raw, base_id=0):
    return [Job(base_id + k, F(r), F(d), F(w)) for k, (r, d, w) in enumerate(jobs_raw)]


def fmt(x):
    return f"{x} = {float(x):.6f}"
