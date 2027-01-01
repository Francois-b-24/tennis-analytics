# Données : sources et licence

Le code de ce dépôt est sous licence MIT. **Les données ne le sont pas.**

## Archive Jeff Sackmann (2010 → 25 mai 2026)

- **Auteur** : Jeff Sackmann / Tennis Abstract (<https://www.tennisabstract.com>).
- **Dépôts d'origine**, retirés en juin 2026 : `JeffSackmann/tennis_atp` et `JeffSackmann/tennis_wta`.
- **Copie utilisée** : [miroir d'archive](https://github.com/nachotropico-maker/tennis-sackmann-archive).
- **Licence** : [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.fr).
  Citer l'auteur, pas d'usage commercial, partage sous la même licence.

**Fichiers concernés** : `reference/sackmann_*.parquet`, ainsi que les tables de
`processed/` et de la Release `data-latest` qui en dérivent (matchs, joueurs,
classements, Elo). Ils sont redistribués sous CC BY-NC-SA 4.0.

**Modifications apportées** : conversion en Parquet, matchs limités à 2010 et après,
identifiants WTA décalés, doublons supprimés, ajout des résultats récents, calcul des Elo.

## Résultats récents (depuis juin 2026)

- [tennis-data.co.uk](https://www.tennis-data.co.uk) : résultats et classements,
  mis à disposition gratuitement par le site (`reference/recent/`).
- ESPN : résultats du jour, via une API publique non officielle.

Ces deux sources n'affichent pas de licence ouverte connue : vérifier leurs
conditions avant toute réutilisation.
