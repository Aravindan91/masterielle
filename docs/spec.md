# Spec commune (E1)

> **Statut : rédigée, à valider à trois.** Ce document est la seule référence commune entre
> `python/` et `lean/`. Si le code et ce document divergent, c'est le code qui a tort — ou le
> document qu'il faut mettre à jour **explicitement**, en le disant aux autres.

---

## 1. Le problème

Un processeur unique, à vitesse réglable `s(t) ≥ 0`, exécute des tâches **préemptives**
(interruptibles et reprenables). La puissance consommée vaut `s(t)²`, donc l'énergie consommée
sur une durée `T` est `∫₀ᵀ s(t)² dt`. Il faut exécuter toutes les tâches dans leurs fenêtres
`[r, d]` en dépensant le **minimum** d'énergie.

**Conséquence utile** : exécuter `w` unités de travail à vitesse constante `s` prend `w/s` de
temps et coûte `(w/s) · s² = w · s`. Donc, sur un segment à vitesse constante :

> **énergie du segment = travail exécuté × vitesse**

Utile pour les vérifications à la main. En pratique on calcule plutôt
`énergie = longueur × vitesse²`.

---

## 2. Décisions de modélisation

| # | Décision | Pourquoi |
|---|---|---|
| **D1** | Toutes les quantités sont des **rationnels exacts** (ℚ), jamais des flottants. | Pas d'erreur d'arrondi (25/6 et non 4,1666…), et ℚ est le type naturel côté Lean. `Fraction` en Python. |
| **D2** | Le temps est **continu**, mais un ordonnancement est une **liste finie de segments** à bornes rationnelles. | L'énergie est alors une **somme finie** `Σ longueur × vitesse²` : plus besoin d'intégrales ni de théorie de la mesure dans Lean. C'est ça qui rend la formalisation faisable. |
| **D3** | **Préemption totale** : on peut couper une tâche n'importe quand. | Modèle de l'article [1] ; c'est ce qui rend l'EDF toujours réalisable. |
| **D4** | **Offline** : toutes les tâches sont connues à l'avance. | Modèle de l'article [1] ; l'online est hors sujet. |
| **D5** | `α = 2` : puissance `= vitesse²`. | Imposé par le sujet ; justifié physiquement (`E/cycle ∝ V²`, et `V` baisse avec la fréquence → énergie ∝ vitesse², cf. `docs/articles/`). |
| **D6** | **Pas de vitesse maximale** imposée. | Modèle de l'article. Conséquence : une densité supérieure à 1 est **légale**, la tâche tourne simplement plus vite que 1. La faisabilité ne dépend donc pas des densités (voir §3). |
| **D7** | Un identifiant de tâche est **unique** dans une instance. | Nécessaire pour identifier les segments. |

---

## 3. Définitions formelles (le vocabulaire commun)

**Tâche** : `job = (id, release r, deadline d, work w)` avec `r ≤ d` et `w ≥ 0`.

**Instance** : liste finie de tâches. On note `T = [min r, max d]` l'horizon.

**Segment** : `(start, end, speed, job)` — sur `[start, end)`, le processeur tourne à `speed`
constant, en exécutant `job` (ou rien si `job = None`).

**Ordonnancement** : liste finie de segments. Il est **faisable** si :

- **F1** les segments ne se chevauchent pas (au plus un segment à un instant donné) ;
- **F2** pour chaque segment de la tâche `j` : `r_j ≤ start` et `end ≤ d_j` ;
- **F3** pour chaque tâche : la somme `Σ (end − start) × speed` sur ses segments vaut exactement `w_j` ;
- **F4** toutes les vitesses sont `≥ 0` et `end ≥ start`.

**Énergie** : `Σ (end − start) × speed²` sur tous les segments.

**Optimal** : un ordonnancement faisable est optimal si son énergie est **inférieure ou égale** à
celle de **tout** ordonnancement faisable de la même instance.

**Charge / densité / intervalle critique** (pour `[a, b]` avec `a < b`) :

- `charge(a, b)` = somme des `w_j` des tâches **entièrement contenues** dans `[a, b]`
  (c'est-à-dire `a ≤ r_j` et `d_j ≤ b`) ;
- `densité(a, b) = charge(a, b) / (b − a)` ;
- **intervalle critique** = intervalle de densité maximale, parmi ceux dont les bornes sont des
  dates remarquables (`r_j` ou `d_j`).

**Faisabilité d'une instance** : puisque le modèle n'impose **aucune vitesse maximale** (D6), une
instance est faisable dès que chaque tâche peut être placée dans sa fenêtre, c'est-à-dire :

    r_j < d_j   ou   w_j = 0

Une densité supérieure à 1 est donc **légale** : la tâche tourne simplement plus vite que 1
(par exemple la tâche `[0, 4]` de travail 5 tourne à la vitesse 5/4, énergie 25/4). Le seul cas
réellement impossible est `r_j = d_j` avec `w_j > 0` : il faudrait une vitesse infinie dans une
fenêtre de longueur nulle.

> ⚠️ **Piège à ne pas confondre.** La condition `charge(a, b) ≤ b − a` n'est **pas** la
> faisabilité : c'est la condition pour que tout tienne **à vitesse ≤ 1**. Elle sert
> exclusivement aux tests de type « densité ≤ 1 », pas à définir le modèle.

---

## 4. Format JSON (Python → Lean)

Tous les nombres sont des **chaînes** `"p/q"` (ou `"p"` si le dénominateur vaut 1) : JSON n'a pas
de rationnels, et on refuse de perdre l'exactitude en passant par des flottants.

### Instance — `data/instances/<nom>.json`

```json
{
  "name": "exemple_2_taches",
  "jobs": [
    { "id": 0, "release": "0", "deadline": "4", "work": "2" },
    { "id": 1, "release": "2", "deadline": "6", "work": "3" }
  ]
}
```

### Solution — `data/solutions/<nom>.json`

```json
{
  "instance": "exemple_2_taches",
  "energy": "25/6",
  "segments": [
    { "start": "0",    "end": "12/5", "speed": "5/6", "job": 0 },
    { "start": "12/5", "end": "6",    "speed": "5/6", "job": 1 }
  ],
  "certificate": {
    "sum": "25/6",
    "parts": [
      { "intervals": [ { "start": "0", "end": "6" } ], "load": "5" }
    ]
  }
}
```

- `energy` : énergie annoncée, que Lean **recalcule** (on ne la croit pas).
- `certificate.parts` : les parties du certificat d'optimalité (voir §5). Chaque partie est une
  **réunion finie d'intervalles disjoints** avec sa `load` (travail des tâches contenues).
  Dans le cas simple, une partie = un seul intervalle.
- `certificate.sum` : la somme `Σ load² / longueur`, que Lean recalcule aussi.

---

## 5. Critère d'optimalité (ce que le vérificateur contrôle)

**Lemme de borne inférieure.** Pour toute partie `U` réunion finie d'intervalles, et tout
ordonnancement faisable exécuté à vitesse `s` :

```
∫_U s²  ≥  (∫_U s)² / |U|  ≥  charge(U)² / |U|
```

- la première inégalité est **Cauchy–Schwarz** ;
- la seconde vient de `∫_U s ≥ charge(U)` : les tâches entièrement contenues dans `U` doivent y
  être exécutées en totalité, donc fournir au moins `charge(U)` de travail.

Conséquence : si `U_1, …, U_k` sont **disjoints**, alors pour tout ordonnancement faisable :

```
énergie totale  ≥  Σ_k charge(U_k)² / |U_k|
```

**Condition vérifiée par le vérificateur Lean** (`Checker.lean`) :

1. la solution est **faisable** (F1–F4) ;
2. l'énergie annoncée = l'énergie recalculée ;
3. les `U_k` du certificat sont **disjoints** ;
4. l'énergie = `Σ_k charge(U_k)² / |U_k|` (recalculée par Lean).

**Théorème de soundness** (E7) : si `check(instance, solution) = true`, alors la solution est
**optimale**. On ne prouve donc pas le code Python : on prouve le vérificateur.

> ### ⚠️ Ce critère est suffisant, mais **pas complet**
>
> Il certifie l'optimalité quand il s'applique, mais il ne s'applique pas toujours. Contre-exemple
> (vérifié, voir `python/tests/test_optimalite.py`) :
>
> ```
> A = [2, 6] travail 1 ;  B = [4, 5] travail 1 ;  C = [1, 4] travail 1
> ```
>
> La meilleure borne est `9/5` (intervalle `[1, 6]` : `3² / 5`). Mais `B` occupe à lui seul
> `[4, 5]` à la vitesse 1, donc la vitesse constante `3/5` partout est impossible : `9/5` n'est
> jamais atteignable. L'optimum réel est **2**, et c'est bien ce que donne YDS.
>
> Sur des instances aléatoires, ce critère certifie environ **78 %** des cas (2148/2743 sur le
> dernier jeu de test ; 22/40 sur le petit jeu de `run_bench.py`).
>
> **Il existe un certificat plus fort**, utilisé par `python/bruteforce.py`. Soit un profil de
> vitesse `s` réalisable, moyenné sur chaque petit pas de la grille. Par **Jensen**, pas par pas :
>
> ```
> Σ_k s̄_k² · dt_k  ≤  ∫ s²          et     Σ_{pas ⊂ [a,b]} s̄_k · dt_k = travail fourni dans [a,b]
> ```
>
> Le profil moyenné est donc encore réalisable, et moins cher. Minimiser sur ces profils
> « constants par pas » sous les seules contraintes `travail fourni dans [a,b] ≥ charge(a,b)`
> donne donc un **minorant** de l'optimum, plus serré que la borne ci-dessus parce qu'il n'impose
> pas aux intervalles d'être disjoints.
>
> **Lien entre les deux bornes (à mettre dans le rapport).** Pour un seul intervalle, la fonction
> duale vaut `L(λ) = λ·charge − longueur·λ²/4`, maximisée en `λ* = 2·charge/longueur = 2·densité`,
> et donne `charge²/longueur` : c'est **exactement** la borne de la famille. La borne famille est
> donc le **dual restreint aux supports disjoints** (les intervalles disjoints ne partagent aucun
> pas, donc les termes quadratiques se séparent). L'écart de 78 % à 100 % est le prix de cette
> restriction — et c'est pour ça que la famille reste le bon certificat pour Lean : elle se vérifie
> par de simples sommes, sans multiplicateurs.
>
> **Piège :** prendre la valeur renvoyée par un solveur ne prouve rien — un point faisable mais
> non optimal est *au-dessus* de l'optimum. `bruteforce.lower_bound` calcule donc la **fonction
> duale** `L(λ)` : par dualité faible, `L(λ) ≤ optimum` pour **tout** `λ ≥ 0`. Une optimisation
> partielle donne un minorant plus faible, jamais un minorant faux.
>
> Sur les 2743 instances du dernier test, ce minorant égale l'énergie de YDS (à 1e-12 près, en
> flottants) : l'optimalité y est établie numériquement, en plus des 78 % prouvés exactement par
> la famille d'intervalles.
>
> **Conséquence pratique :** dans le vérificateur Lean, la famille d'intervalles disjoints est un
> **chemin rapide** (elle se vérifie par de simples sommes, sans solveur). Si elle ne s'applique
> pas, il faut soit le certificat QP de `bruteforce.py` (plus lourd : conditions KKT à vérifier),
> soit le théorème d'optimalité de YDS (E6). Le certificat évite de prouver le *code Python*, pas
> de prouver l'*algorithme*.

> Pourquoi ça marche pour YDS : YDS construit justement une suite d'intervalles critiques
> disjoints, et son énergie vaut `Σ densité² × longueur`, c'est-à-dire exactement la borne. Sa
> sortie est donc certifiable. C'est ce que la preuve d'optimalité (E6) doit établir.

---

## 6. Correspondance Python ↔ Lean

| Python (`python/yds.py`) | Lean (`lean/Masterielle/`) | Remarque |
|---|---|---|
| `Job` | `Job` | mêmes champs, en ℚ |
| `Segment` | `Segment` | `start`, `end`, `speed`, `job` |
| `energy` | `energy` | somme finie |
| `is_feasible` | `Feasible` | prédicat (`Prop`), pas un booléen |
| `load` / `density` | `load` / `density` | définitions identiques |
| `critical_interval` | `criticalInterval` | Lean rend l'intervalle **et** la preuve qu'il est maximal |
| `yds` | `yds` | même algorithme, en fonction calculable |
| — | `Optimal` | nouveau : impossible à écrire en Python |
| — | `check` + soundness | `Checker.lean` (E7) |

---

## 7. Points encore ouverts (à trancher avec le prof)

- [ ] **Égalité de densité** : quel intervalle critique prendre en cas d'égalité ? (Python garde
      le premier trouvé, le plus à gauche.) L'optimalité doit tenir quel que soit le choix.
- [ ] **Instance infaisable** : que doit faire le programme — refuser, ou renvoyer une erreur ?
  *Choix provisoire, à confirmer avec le prof* : `yds()` **lève une `ValueError`** (voir
  `check_instance` dans `python/yds.py`). Un refus explicite vaut mieux qu'un ordonnancement
  incomplet rendu sans avertissement.
- [ ] **Travail nul** (`w = 0`) : tâche ignorée ou segment de longueur nulle ?
- [ ] **Nagini** : obligatoire ou bonus ?
- [ ] **Certificat produit par qui** : Python l'exporte, ou Lean le recalcule ?
