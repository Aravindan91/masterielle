import Mathlib.Data.Rat.Defs
import Mathlib.Data.Rat.Lemmas
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

/-!
# Modèle : tâches, ordonnancements, énergie, faisabilité (étape E3)

Ce fichier traduit en Lean 4 les définitions de `docs/spec.md` (§3).
Il sert de vocabulaire commun à tout le projet Lean :

* `Job`, `Instance`   — les données d'entrée ;
* `Segment`, `Schedule` — un ordonnancement (liste finie de segments à vitesse constante) ;
* `energy`            — l'énergie totale (somme finie, pas d'intégrale) ;
* `Feasible`          — les 4 règles de validité F1–F4 ;
* `Optimal`           — énergie minimale parmi tous les ordonnancements faisables ;
* `contained`, `load`, `density` — les briques de l'algorithme YDS.
-/

namespace Masterielle

/-! ## 1. Tâches et instances -/

/-- Une tâche : identifiant, fenêtre `[release, deadline)` et quantité de travail `work`. -/
structure Job where
  id : Nat
  release : ℚ
  deadline : ℚ
  work : ℚ
  release_le_deadline : release ≤ deadline
  work_nonneg : 0 ≤ work

/-- Une instance est une liste finie de tâches. -/
abbrev Instance := List Job

/-! ## 2. Segments et ordonnancements -/

/-- Un segment `[start, finish)` exécuté à vitesse constante `speed`.
`job = some i` signifie qu'on exécute la tâche `i` ; `job = none` signifie processeur au repos. -/
structure Segment where
  start : ℚ
  finish : ℚ
  speed : ℚ
  job : Option Nat
  deriving Repr, DecidableEq

/-- Un ordonnancement est une liste finie de segments (pas forcément triée). -/
abbrev Schedule := List Segment

/-- Durée d'un segment : `finish - start`. -/
def Segment.duration (s : Segment) : ℚ :=
  s.finish - s.start

/-- Travail fourni pendant un segment : `durée × vitesse`. -/
def Segment.workDone (s : Segment) : ℚ :=
  s.duration * s.speed

/-- Énergie consommée pendant un segment : `durée × vitesse²`. -/
def Segment.energy (s : Segment) : ℚ :=
  s.duration * s.speed ^ 2

/-- Énergie totale d'un ordonnancement : somme des énergies de ses segments. -/
def energy (sched : Schedule) : ℚ :=
  (sched.map Segment.energy).sum

/-- Travail total reçu par la tâche `jobId` dans l'ordonnancement `sched`. -/
def workFor (sched : Schedule) (jobId : Nat) : ℚ :=
  ((sched.filter fun s => s.job == some jobId).map Segment.workDone).sum

/-! ## 3. Faisabilité et optimalité -/

/-- Deux segments ne se chevauchent pas si l'un finit avant que l'autre commence. -/
def SegmentsDisjoint (s₁ s₂ : Segment) : Prop :=
  s₁.finish ≤ s₂.start ∨ s₂.finish ≤ s₁.start

/-- Un ordonnancement `sched` est **faisable** pour `inst` s'il respecte F1–F4 (`docs/spec.md`). -/
structure Feasible (inst : Instance) (sched : Schedule) : Prop where
  /-- F1 : au plus un segment à un instant donné (les segments ne se chevauchent pas). -/
  non_overlapping : sched.Pairwise SegmentsDisjoint
  /-- F2 : chaque segment d'une tâche tombe dans sa fenêtre `[release, deadline)`. -/
  in_window : ∀ s ∈ sched, ∀ id, s.job = some id →
    ∃ j ∈ inst, j.id = id ∧ j.release ≤ s.start ∧ s.finish ≤ j.deadline
  /-- F3 : chaque tâche reçoit exactement le travail demandé. -/
  work_exact : ∀ j ∈ inst, workFor sched j.id = j.work
  /-- F4 : vitesses positives ou nulles, et `start ≤ finish`. -/
  well_formed : ∀ s ∈ sched, 0 ≤ s.speed ∧ s.start ≤ s.finish

/-- Un ordonnancement est **optimal** s'il est faisable et minimise l'énergie. -/
def Optimal (inst : Instance) (sched : Schedule) : Prop :=
  Feasible inst sched ∧ ∀ s : Schedule, Feasible inst s → energy sched ≤ energy s

/-! ## 4. Charge et densité d'un intervalle (briques de YDS) -/

/-- Tâches entièrement contenues dans l'intervalle `[a, b)`. -/
def contained (inst : Instance) (a b : ℚ) : Instance :=
  inst.filter fun j => a ≤ j.release ∧ j.deadline ≤ b

/-- Charge de `[a, b)` : somme des travaux des tâches entièrement contenues dans `[a, b)`. -/
def load (inst : Instance) (a b : ℚ) : ℚ :=
  ((contained inst a b).map Job.work).sum

/-- Densité de `[a, b)` : `charge / longueur` (vaut `0` si `b ≤ a`). -/
def density (inst : Instance) (a b : ℚ) : ℚ :=
  if b ≤ a then 0 else load inst a b / (b - a)

/-! ## 5. Premier test concret : l'exemple à 2 tâches (énergie = 25/6)

C'est exactement l'exemple de `python/yds.py` :
* tâche 0 : `[0, 4)`, travail `2`
* tâche 1 : `[2, 6)`, travail `3`
* solution YDS : `[0, 12/5)` puis `[12/5, 6)` à vitesse `5/6`.
-/

def exemple2 : Instance :=
  [ { id := 0, release := 0, deadline := 4, work := 2,
      release_le_deadline := by norm_num, work_nonneg := by norm_num },
    { id := 1, release := 2, deadline := 6, work := 3,
      release_le_deadline := by norm_num, work_nonneg := by norm_num } ]

def exemple2Sched : Schedule :=
  [ { start := 0,      finish := 12 / 5, speed := 5 / 6, job := some 0 },
    { start := 12 / 5, finish := 6,      speed := 5 / 6, job := some 1 } ]

/-- La densité sur `[0, 6)` vaut bien `5/6`. -/
theorem exemple2_density : density exemple2 0 6 = 5 / 6 := by
  norm_num [density, load, contained, exemple2]

/-- L'énergie de l'ordonnancement vaut bien `25/6` (comme en Python). -/
theorem exemple2_energy : energy exemple2Sched = 25 / 6 := by
  norm_num [energy, Segment.energy, Segment.duration, exemple2Sched]

/-- L'ordonnancement `exemple2Sched` est formellement prouvé faisable. -/
theorem exemple2_feasible : Feasible exemple2 exemple2Sched where
  non_overlapping := by
    simp [exemple2Sched, SegmentsDisjoint]
  in_window := by
    intro s hs id hjob
    simp [exemple2Sched] at hs
    rcases hs with rfl | rfl
    · simp at hjob
      subst hjob
      refine ⟨exemple2[0], by simp [exemple2], rfl, by norm_num [exemple2], by norm_num [exemple2]⟩
    · simp at hjob
      subst hjob
      refine ⟨exemple2[1], by simp [exemple2], rfl, by norm_num [exemple2], by norm_num [exemple2]⟩
  work_exact := by
    intro j hj
    simp [exemple2] at hj
    rcases hj with rfl | rfl <;>
      norm_num [workFor, Segment.workDone, Segment.duration, exemple2Sched]
  well_formed := by
    intro s hs
    simp [exemple2Sched] at hs
    rcases hs with rfl | rfl <;> norm_num

end Masterielle
