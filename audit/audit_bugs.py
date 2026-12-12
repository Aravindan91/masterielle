"""Démonstration des bugs trouvés : reproductions minimales, commandes exactes."""
import sys, traceback
sys.path.insert(0, "python")
from fractions import Fraction as F
from yds import Job, yds, energy, is_feasible, critical_interval

def show(title, raw):
    print("=" * 60)
    print(title)
    jobs = [Job(k, F(r), F(d), F(w)) for k, (r, d, w) in enumerate(raw)]
    print("instance:", raw)
    try:
        segs = yds(jobs)
        print("yds() a rendu:", [(str(s.start), str(s.end), str(s.speed), s.job) for s in segs])
        print("énergie:", energy(segs), "≈", float(energy(segs)))
        print("leur is_feasible:", is_feasible(jobs, segs))
    except Exception as e:
        print(f"yds() LÈVE {type(e).__name__}: {e}")
        traceback.print_exc(limit=2)

# BUG 1 : crash sur instance FAISABLE — tâche de travail nul isolée après une passe
show("BUG A1 : [(0,4,1),(5,5,0)] — faisable (aucune fenêtre surchargée)", [(0, 4, 1), (5, 5, 0)])
show("BUG A2 : [(3,3,0)] — faisable, travail nul", [(3, 3, 0)])
show("BUG A3 : [(0,4,1),(2,2,0),(5,5,0)] — faisable", [(0, 4, 1), (2, 2, 0), (5, 5, 0)])
show("BUG A4 : [(0,4,0),(1,3,0)] — faisable (tout nul)", [(0, 4, 0), (1, 3, 0)])

# BUG 2 : instance infaisable -> ordonnancement silencieusement incomplet
show("BUG B1 : [(2,6,2),(6,6,2)] — INFAISABLE (r=d, w>0)", [(2, 6, 2), (6, 6, 2)])
show("BUG B2 : [(8,8,3),(0,4,1)] — INFAISABLE", [(8, 8, 3), (0, 4, 1)])
show("BUG B3 : [(3,3,3)] — INFAISABLE", [(3, 3, 3)])

# la cause : critical_interval exige >= 2 dates distinctes
print("=" * 60)
try:
    critical_interval([Job(0, F(3), F(3), F(0))])
except Exception as e:
    print(f"critical_interval([(3,3,0)]) -> {type(e).__name__}: {e}")
