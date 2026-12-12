# Tâches du projet — à cocher au fur et à mesure

**Comment ça marche :** `- [ ]` = à faire, `- [x]` = fait. On coche dès que c'est **vérifiable**
(le test passe, le fichier compile, le théorème est prouvé). Une case cochée sans preuve, c'est du
bluff — et ça se voit à la soutenance.

Dernière mise à jour : après E2 (première version de `yds()`).

---

## E0 — Socle du dépôt ✅ TERMINÉ

- [x] Dépôt git créé et poussé sur GitHub (`Aravindan91/masterielle`)
- [x] Arborescence (`python/`, `lean/`, `docs/`, `data/`, `rapport/`)
- [x] `README.md` avec l'explication et les commandes
- [x] `.gitignore` (Python + Lean)
- [x] `plan.md` : but, étapes, critères de fin
- [x] Les 2 articles de référence dans `docs/articles/`
- [x] Remote en SSH (plus de mot de passe à taper)

---

## E1 — Spec commune 🟡 ÉCRITE, À VALIDER À TROIS

- [x] Remplir `docs/spec.md` : définitions (tâche, ordonnancement, faisabilité, énergie)
- [x] Trancher le modèle de temps : **continu mais segments à bornes rationnelles** (l'idée
      « temps discret » du plan est abandonnée — l'énergie est une somme finie, sans intégrale)
- [x] Fixer le **format JSON** Python → Lean (nombres en chaînes `"p/q"`, pour rester exact)
- [x] Fixer le **critère d'optimalité** vérifié par Lean (familles disjointes + borne inférieure)
- [ ] Relire `docs/spec.md` à trois et valider

---

## E2 — Algorithme en Python 🟡 PRESQUE TERMINÉ

- [x] `load` / `density` (charge et densité d'un intervalle)
- [x] `critical_interval` (intervalle de densité maximale)
- [x] `yds()` (l'algorithme complet, avec compression du temps)
- [x] Gestion de la préemption en EDF (couper quand une tâche plus urgente arrive)
- [x] `is_feasible` (vérifie deadlines, travail fourni, absence de chevauchement)
- [x] `energy` (énergie totale des segments)
- [x] Démo : exemple à 2 tâches → **énergie = 25/6**
- [x] Tests unitaires (10 tests, dont l'exemple 25/6)
- [x] Vérification sur ~750 instances aléatoires faisables → 0 erreur
- [ ] **Brute-force** : comparer l'énergie de YDS au minimum trouvé par énumération sur
      de très petites instances (le vrai critère de fin de E2)
- [ ] `json_io.py` : export / import JSON des instances et des solutions
- [ ] `experiments/run_bench.py` : générer des instances et sortir un tableau (voire un graphe)

---

## E3 — Modèle Lean ⬜ À FAIRE

- [ ] Installer Lean 4 + Mathlib (`elan`), vérifier que `lake build` passe
- [ ] `Basic.lean` : `Job`, `Schedule`, `Feasible`, `energy`, `Optimal`
- [ ] `YDS.lean` : `yds` comme **fonction calculable** (pas juste une relation)
- [ ] Énoncer les 3 théorèmes finaux (`terminates`, `feasible`, `optimal`) — `sorry` autorisé
- [ ] Vérifier que `#eval yds exemple` donne la même chose que Python

---

## E4 — Borne inférieure 🔴 LE MORCEAU DUR

- [ ] Énoncer : pour tout intervalle `I` et tout ordonnancement faisable,
      `énergie(I) ≥ charge(I)² / longueur(I)`
- [ ] La prouver en Lean (Cauchy–Schwarz sur une somme finie)
- [ ] **0 `sorry`** sur ce lemme → sinon on simplifie le modèle

---

## E5 — Correction de l'algorithme ⬜ À FAIRE

- [ ] Terminaison (la récursion retire toujours au moins une tâche)
- [ ] Faisabilité (toutes les deadlines respectées)
- [ ] Les vitesses choisies correspondent bien à la charge de l'intervalle

---

## E6 — Optimalité ⬜ À FAIRE

- [ ] Les intervalles critiques sont **disjoints**
- [ ] La somme des bornes inférieures = l'énergie de YDS
- [ ] Conclusion : `optimal` prouvé

---

## E7 — Vérificateur + pont Python → Lean ⬜ À FAIRE

- [ ] `Checker.lean` : fonction `check (instance) (solution) : Bool`
- [ ] Prouver la soundness : `check = true → Optimal`
- [ ] Export JSON depuis Python
- [ ] Import du JSON dans Lean
- [ ] Test bout en bout sur au moins 20 instances

---

## E8 — Rapport et soutenance ⬜ À FAIRE

- [ ] Nettoyage : plus de `sorry` non documenté, README final
- [ ] Rapport (voir le plan dans `rapport/README.md`)
- [ ] Slides
- [ ] Répétition : chacun sait expliquer **les 3 lots**
- [ ] Démo rejouée de bout en bout

---

## Les 3 prochaines actions, dans l'ordre

- [x] 1. Écrire `docs/spec.md` (E1)
- [ ] 2. Relire `docs/spec.md` à trois (+ trancher les 5 points ouverts du §7)
- [ ] 3. Écrire le brute-force et le comparer à YDS (fin de E2)
- [ ] 4. Installer Lean et écrire `Basic.lean` (E3) — la grosse étape

---

## Journal (à remplir à chaque séance)

| Date | Ce qui a été fait | Blocage |
|---|---|---|
| 16/11 | Socle du dépôt (E0), articles récupérés | — |
| — | `yds()` en Python + 10 tests + validation sur 750 instances (E2) | brute-force pas encore fait |
| — | `docs/spec.md` rédigée à partir du code (E1) | à relire à trois |
