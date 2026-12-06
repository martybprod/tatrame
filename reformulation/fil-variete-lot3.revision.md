# Fil, Lot 3 — Révision Claude Code (2026-12-06)

*Révision de `fil-variete-vague1.md` et `fil-variete-vague2.md` (OpenChamber). Rien n'est
intégré à `fil.json`.*

## Le constat

Les idées et les sources sont bonnes : je les garde toutes, y compris les trois idées à
3 usages (§26.27, §1.18, §30.14), qui restent dans le plafond.

Le défaut vient de l'écriture. Pour tenir la règle « ±15 % de l'ancien pas », beaucoup de
textes ont été coupés jusqu'à devenir obscurs. Quelques exemples :
« La soupape s'ouvre. », « Elle n'avale pas celui-là. », « Ce moteur-là dure, l'autre
use. », « Rattrape la journée par ses deux bouts », « Traite l'excès du jour par le
souper », « Le trop-plein de la maison s'y vide », « Les visages nourrissent ».

**Nouvelle règle, à la demande de Martin : le sens passe avant la longueur.** Chaque pas
dit maintenant en clair quoi faire et pourquoi ça aide. Les textes s'allongent un peu
(environ 20 à 45 mots).

## Les autres corrections

- **Genre** : « Je peux être doux avec moi » devient « Je peux me traiter avec douceur ».
  « Les heures seules » devient « les heures en solitude ». « Tu te sens moins seul »
  devient « tu te sens accompagné ».
- **Québec/France** : « souper » et « dîner » ne désignent pas le même repas des deux
  côtés. Ils deviennent « repas du soir » ou « manger ».
- **Calques et ellipses** : « le vieux je suis quelqu'un qui » prend des guillemets.
  « Livre le brouillon » devient « montre un brouillon plus tôt ».
- **Ressources (6 changements de source)** : acceptés tels quels. Le texte ne change
  pas, donc ils ne passent pas par ChatGPT.

## À l'intégration (après ChatGPT)

- `creation_tension` et `sens` sont raccourcis : miroir et pas dépassaient la borne de
  la charte (92 mots). Le sens est gardé.
- `retrait_transit_jupiter_carre-opposition` : « mets une main sur ta poitrine », pour
  ne pas répéter mot pour mot une phrase de `soi_transit_mars`.
- `creation_transit_jupiter_carre-opposition` : « idées » revenait trois fois.

Les 50 textes révisés sont dans `fil-variete-lot3.chatgpt.md`, prêts pour la touche
finale.
