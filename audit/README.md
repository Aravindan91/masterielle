# Outils d'audit (brouillons de travail)

Ces scripts ne font pas partie du rendu : ce sont les instruments qui ont servi à **auditer**
`python/yds.py` avec des moyens indépendants (énumération exhaustive, KKT en arithmétique
rationnelle, campagnes aléatoires). Ils sont conservés comme trace du travail de validation.

**Depuis la racine du dépôt :**

```bash
python3 audit/audit_bugs.py        # les cas qui plantaient
python3 audit/audit_handcheck.py   # vérification à la main de cas pièges
python3 audit/audit_fuzz4.py       # campagne aléatoire sur le modèle actuel
python3 audit/audit_calibrate.py   # étalonnage du solveur numérique
```

`audit.py` contient le noyau (instance aléatoire, opt optimum indépendant, checker `my_feasible`,
borne `lower_bound_family`) et réexporte les symboles utilisés par les autres scripts. Il ajoute
`python/` au `sys.path` : les scripts doivent être lancés depuis la racine.

> Ces fichiers sont des brouillons : pas de tests, chemins relatifs, sorties non normalisées.
> Ils ont trouvé le bug `IndexError` et la contradiction de spec sur la faisabilité.
