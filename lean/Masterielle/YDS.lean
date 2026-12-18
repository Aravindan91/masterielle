import Masterielle.Basic

/-!
# L'algorithme YDS (étapes E3, E5, E6)

À compléter après `Basic.lean` :

1. **Étape E3** — définir `yds : Instance → Schedule` comme fonction calculable :
   * dates remarquables (`release` et `deadline`, triées) ;
   * `criticalInterval` (intervalle de densité maximale) ;
   * EDF préemptif à vitesse constante sur l'intervalle critique ;
   * compression du temps et replacage des segments sur l'axe d'origine.
2. **Étape E5** — prouver la terminaison et la faisabilité (`Feasible inst (yds inst)`).
3. **Étape E6** — prouver l'optimalité (`Optimal inst (yds inst)`), en s'appuyant sur
   `Masterielle.LowerBound`.
-/
