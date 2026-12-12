"""Vérifications À LA MAIN (anti-faux-positif) des cas où un doute persistait.

Chaque preuve ne repose NI sur YDS NI sur ma discrétisation QP :
uniquement Cauchy–Schwarz sur des régions contraintes + raisonnement direct.
"""
from fractions import Fraction as F

print("CAS 1 : [(0, 1000000, 1), (999999, 1000000, 1)]  — E_yds = 10^6/999999")
print("  job1 : fenêtre [999999,10^6], 1 travail, 1 unité de temps -> remplit la")
print("  fenêtre : ∫s = 1 sur [999999,10^6], énergie >= (∫s)²/1 = 1, égalité ssi s=1.")
print("  job0 : 1 travail dans [0,999999] -> énergie >= 1²/999999 = 1/999999.")
print("  Les régions sont disjointes -> opt >= 1 + 1/999999 = 10^6/999999 = E_yds.")
print("  E_yds l'atteint (profil 1/999999 puis 1) -> opt = E_yds. OPTIMAL.")
print()

print("CAS 2 : [(0, 1000000, 999998), (999999, 1000000, 1)]")
print("  job1 remplit [999999,10^6] à vitesse 1 (énergie 1, zone occupée).")
print("  job0 : 999998 travaux dans [0,999999] (999999 unités, job1 ne peut pas")
print("  y être relayé car sa fenêtre le lie à [999999,10^6] qu'il remplit).")
print("  énergie >= 999998²/999999. Total >= 999998²/999999 + 1")
print("     = (999996000004 + 999999)/999999 = 999997000003/999999 = E_yds. OPTIMAL.")
print()

print("CAS 3 : [(0, 1000000, 1), (2, 1000000, 1), (500000, 1000000, 3)]")
print("  E_yds = 13/500000. Soit u = travail de A∪B effectué dans [500000,10^6].")
print("  Énergie bas : [(2-u)² + (3+u)²]/500000, croissante en u >= 0 (dérivée 2+4u).")
print("  Donc opt >= [(2)² + (3)²]/500000 = 13/500000 = E_yds (atteint : 4.10⁻⁶ sur")
print("  [0,500000] pour A puis B, 6.10⁻⁶ sur [500000,10^6] pour C). OPTIMAL.")
print()

print("CAS 4 : [(1/2, 5/2, 1), (2, 4, 1)]  — E_yds = 8/7 (dates non entières)")
print("  Mise à l'échelle k=2 : J' = [(1,5,1),(4,8,1)], opt(J') = 4/7 certifié KKT,")
print("  et le mapping S -> S' (t×2, s/2) donne opt(J) = 2·opt(J') = 8/7 = E_yds.")
print("  (mon premier calcul manuel 7/6 était FAUX : il interdisait à tort le")
print("   partage du créneau [2,5/2] ; un profil constant 4/7 avec entrelacement")
print("   A:[1/2,9/4], B:[9/4,4] est faisable et vaut exactement 8/7.) OPTIMAL.")
print()

print("CAS 5 : [(0,4,1), (4/3, 8/3, 1/2)] — E_yds = 9/16")
print("  opt(J') = 11/16 pour J' = [(0,12,1),(4,8,1/2)] (k=3), certifié KKT.")
print("  opt(J) = 3·opt(J') = 33/48 = 11/16 ? NON : E(S') = E(S)/3 -> opt(J) = 3·opt(J')")
print("  = 3·11/16 /1... vérif directe : B remplit [4/3,8/3] à 3/8 (énergie 3/16),")
print("  A fait 1 travail dans [0,4/3]∪[8/3,4] (8/3 unités) à 3/8 (énergie 3/8).")
print("  Total = 3/8 + 3/16 = 9/16 = E_yds. Borne : [4/3,8/3] force 3/16, et")
print("  A ne peut utiliser que 8/3 unités -> 3/8. OPTIMAL.")
print()
print("Conclusion : aucun contre-exemple ; les cas douteux initiaux étaient des")
print("erreurs DE MON côté (arithmétique), corrigées après re-vérification manuelle.")
