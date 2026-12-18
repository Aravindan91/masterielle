import Masterielle.Basic

/-!
# Vérificateur certifiant (étape E7)

On ne prouve pas le code Python. On écrit en Lean un vérificateur `check` qui, à partir d'une
instance et d'une solution (+ certificat) exportées en JSON par Python (`docs/spec.md` §4),
contrôle :

1. la solution est faisable (F1–F4) ;
2. l'énergie annoncée correspond à `energy sched` ;
3. les parties du certificat sont disjointes ;
4. `energy sched = ∑ load(U_k)² / |U_k|`.

Théorème de **soundness** à prouver :

    check inst sol = true  →  Optimal inst sol.segments
-/
