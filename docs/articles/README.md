# Articles de référence

**Ne pas confondre les deux.** Ce sont deux articles différents, du même groupe de recherche
(Xerox PARC), sur le même thème.

| Fichier | Référence | Rôle dans le projet |
|---|---|---|
| `Yao95-FOCS-scheduling-model.pdf` | F. Yao, A. Demers, S. Shenker, *A Scheduling Model for Reduced CPU Energy*, **FOCS 1995** | ⭐ **La référence du sujet** (réf. [1]). Contient le modèle, l'algorithme **YDS** et le Théorème 1 (optimalité). C'est celui qu'on implémente et qu'on prouve. |
| `Weiser94-OSDI-scheduling-reduced-cpu-energy.pdf` | M. Weiser, B. Welch, A. Demers, S. Shenker, *Scheduling for Reduced CPU Energy*, **OSDI 1994** | Contexte / justification physique du modèle en **vitesse²** (`E/clock ∝ V²`). Algorithmes OPT, FUTURE, PAST. **Ne contient pas YDS.** |

## Deux avertissements sur le PDF FOCS 1995

1. C'est un **extended abstract** (9 pages) : le Théorème 1 est énoncé mais sa preuve est
   explicitement omise (*« We omit the proof here »*). La preuve est donc à reconstruire — c'est
   le travail des étapes E4 à E6 du plan.
2. C'est un **scan IEEE avec OCR dégradé** : les formules sont illisibles en extraction de texte.
   Le lire visuellement.
