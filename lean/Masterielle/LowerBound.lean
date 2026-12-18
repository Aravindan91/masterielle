import Masterielle.Basic

/-!
# Borne inférieure par Cauchy–Schwarz (étape E4)

C'est le cœur mathématique du projet.

Pour tout intervalle `[a, b)` (ou plus généralement toute réunion finie d'intervalles disjoints `U`)
et tout ordonnancement faisable `sched` :

    énergie dépensée sur U  ≥  load(U)² / |U|

C'est une conséquence de Cauchy–Schwarz sur une somme finie de segments.

Conséquences :
* si l'énergie d'un ordonnancement atteint la somme de ces bornes sur des parties `U_k`
  disjointes, alors cet ordonnancement est **optimal** ;
* c'est à la fois le pilier de la preuve d'optimalité de YDS (`YDS.lean`, étape E6) et du
  vérificateur certifiant (`Checker.lean`, étape E7).
-/
