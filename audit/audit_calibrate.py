"""Étalonnage de MON solveur (audit.py) sur les deux instances imposées."""
from fractions import Fraction as F
from audit import (independent_optimum, lower_bound_family, mk, my_energy,
                   my_feasible, fmt)

CAL = [
    ([(0, 4, 2), (2, 6, 3)], F(25, 6)),
    ([(1, 4, 1), (7, 11, 4)], F(13, 3)),
]

ok = True
for raw, expected in CAL:
    jobs = mk(raw)
    opt, segs, cert, diag = independent_optimum(jobs)
    lb, fam = lower_bound_family(jobs)
    print(f"instance {raw}")
    print(f"  mon opt   = {fmt(opt) if opt is not None else 'None'}  certifié={cert} ({diag})")
    print(f"  attendu   = {fmt(expected)}")
    print(f"  borne inf = {fmt(lb)}  famille={fam}")
    feas, why = my_feasible(jobs, segs)
    print(f"  witness faisable: {feas} ({why}), énergie witness = {fmt(my_energy(segs))}")
    for s in segs:
        print(f"    [{s.start} ; {s.end}] vitesse {s.speed} tâche {s.job}")
    if opt != expected:
        print("  !! ECART : mon solveur ne retrouve pas la valeur attendue")
        ok = False
    else:
        print("  OK")
    print()

print("ÉTALONNAGE :", "OK" if ok else "ÉCHOUÉ — corriger mon solveur d'abord")
