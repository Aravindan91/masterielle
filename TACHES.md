# Tâches du projet — à cocher au fur et à mesure

**Comment ça marche :** `- [ ]` = à faire, `- [x]` = fait. On coche dès que c'est **vérifiable**
(le test passe, le fichier compile, le théorème est prouvé). Une case cochée sans preuve, c'est du
bluff — et ça se voit à la soutenance.

Dernière mise à jour : 12/12 — E2 terminé, après **audit externe** (2ᵉ modèle).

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
- [x] Corriger la **contradiction sur la faisabilité** (§3) : le modèle n'a aucune vitesse
      maximale, donc une densité > 1 est légale. La condition `charge ≤ longueur` n'est *pas*
      la faisabilité — elle avait faussé tous les filtres de test
- [ ] Relire `docs/spec.md` à trois et valider (**révisée 4 fois depuis la rédaction** : D6, §3,
      §5 et §7 ont changé)

---

## E2 — Algorithme en Python ✅ TERMINÉ

- [x] `load` / `density` (charge et densité d'un intervalle)
- [x] `critical_interval` (intervalle de densité maximale)
- [x] `yds()` (l'algorithme complet, avec compression du temps)
- [x] Gestion de la préemption en EDF (couper quand une tâche plus urgente arrive)
- [x] `is_feasible` (vérifie deadlines, travail fourni, absence de chevauchement)
- [x] `energy` (énergie totale des segments)
- [x] Démo : exemple à 2 tâches → **énergie = 25/6**
- [x] Tests unitaires (**24 tests**, dont l'exemple 25/6)
- [x] Validation sur **2743 instances faisables** (densités > 1, travaux nuls et `r = d` inclus)
      → 0 plantage, 0 ordonnancement invalide, 0 écart d'optimalité
- [x] `certificate.py` : borne inférieure par familles d'intervalles disjointes (DP exacte).
      Suffisante pour certifier, mais **pas complète** : contre-exemple `9/5` vs optimum `2`.
      Certifie 78 % des instances ; c'est elle qui reste le bon certificat pour Lean
- [x] `bruteforce.py` : minorant **indépendant de YDS**, par la fonction duale (Jensen +
      dualité faible). Il égale l'énergie de YDS partout : c'est l'encadrement qui remplace le
      « brute-force » — énumérer les ordonnancements est impossible, il y en a une infinité
- [x] `json_io.py` : export / import JSON (aller-retour exact, rationnels en `"p/q"`)
- [x] `experiments/run_bench.py` : tableau comparatif + export dans `data/`
- [x] **Bug corrigé** : `critical_interval` plantait (`IndexError`) quand une tâche `r = d` de
      travail nul se retrouvait seule — **5,7 % des instances faisables**. Trouvé par l'audit
      externe, pas par les 10 tests d'origine (dont les générateurs excluaient ce cas)
- [x] Plus de sortie silencieuse : `check_instance` lève une `ValueError` sur instance
      infaisable, au lieu de rendre un ordonnancement incomplet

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

## Les prochaines actions, dans l'ordre

- [x] 1. Écrire `docs/spec.md` (E1)
- [x] 2. Écrire le brute-force et valider E2 → remplacé par un encadrement certificateur
- [x] 3. Faire auditer `yds.py` par un modèle extérieur (trouvé 1 bug + 1 contradiction de spec)
- [ ] 4. Relire `docs/spec.md` à trois et **trancher le §7 avec le prof** — en priorité :
      `ValueError` ou résultat partiel sur instance infaisable, et le périmètre de la preuve
      (un vérificateur certifiant suffit-il ?)
- [ ] 5. Installer Lean 4 + Mathlib et écrire `Basic.lean` (E3) — **la grosse étape, chemin critique**

---

## Journal (à remplir à chaque séance)

| Date | Ce qui a été fait | Blocage |
|---|---|---|
| 16/11 | Socle du dépôt (E0), articles récupérés | — |
| — | `yds()` en Python + 10 tests + validation sur 750 instances (E2) | brute-force pas encore fait |
| — | `docs/spec.md` rédigée à partir du code (E1) | à relire à trois |
| 12/12 | **Fin de E2.** Audit externe : 1 bug réel trouvé (`IndexError` sur `r = d`, 5,7 % des instances), spec contredite sur la faisabilité, sortie silencieuse sur instance infaisable. `bruteforce.py` réécrit en dual (minorant garanti). 24 tests, 2743 instances, 0 anomalie | les points ouverts du §7 attendent le prof ; Lean pas installé |
