# Audit d'exactitude — Ta Trame (2026-12-07)

Audit en lecture seule. Aucun fichier du projet n'a été modifié, à part celui-ci.
Les scripts de vérification sont dans le dossier scratchpad de la session ; ils ne font pas partie du projet.

## Verdict

- **Calculs : justes.** Aucun signe, aucune maison et aucun aspect ne diffère de la référence. Les écarts mesurés vont de moins d'une seconde d'arc à 2,4 minutes d'arc.
- **Concordance : juste.** Chaque astre affiche le texte de sa clé exacte (`lune_sagittaire`, `mars_6`, etc.). Aucune clé ne manque dans le corpus.
- **Textes : le sens a tenu.** Les 144 entrées « astre en signe » et les 120 entrées « astre en maison » restent fidèles à la signification classique (résumés lus en entier, 44 entrées lues plus en détail). Il y a **1 confusion de maisons**, **1 faute de grammaire** et quelques glissements légers, détaillés plus bas.

---

## 1. Calculs

**Référence utilisée :** Swiss Ephemeris (`pyswisseph` 2.10, installé dans `venv`). C'est une bibliothèque indépendante du moteur, qui utilise Skyfield/DE440s. Le passage à l'heure UTC a été refait avec `zoneinfo`, et les maisons sont en Placidus.

| Profil | Naissance | Signes (10 astres) | Maisons | Asc / MC | Aspects | Écart max. sur les astres |
|---|---|---|---|---|---|---|
| jeanne-fil | 1990-05-12 14 h 30, Trois-Pistoles | 10/10 | 10/10 | Vierge / Gémeaux, écart 0,0′ | 29 = 29 | 0,6″ (Lune) |
| martin-boucher | 1980-04-06 5 h | 10/10 | 10/10 | Poissons / Sagittaire, écart 0,2′ | 32 = 32 | 0,5″ |
| pierre-revel | 1960-03-05 16 h 30 (UTC+1) | 10/10 | 10/10 | Lion / Taureau, écart **1,6′ / 2,4′** | 18 = 18 | 4,5″ (Lune) |
| sarah-mannarino | 1984-04-11 8 h 20 (UTC+2) | 10/10 | 10/10 | Taureau / Capricorne, écart 0,1′ | 17 = 17 | 0,6″ |

Les cuspides des 12 maisons s'écartent au plus de 2,4′, et le nœud moyen d'au plus 0,1″.

**Écarts, du plus grave au moins grave :**

1. *Mineur.* Pour une naissance en 1960 (Pierre Revel), l'Ascendant s'écarte de 1,6′ et le MC de 2,4′. La cause probable est l'écart de temps entre l'heure terrestre et l'heure solaire (ΔT/UT1), que Skyfield et Swiss Ephemeris ne modélisent pas de la même façon pour les années anciennes. C'est l'équivalent de moins de 10 secondes d'heure de naissance, bien moins que la précision d'une heure déclarée. Ça n'aurait d'effet que si un astre se trouvait à moins de 3′ d'une cuspide. **Rien à corriger.**
2. *Choix de méthode, pas une erreur.* En numérologie, le Cap, la Voix et le Reflet sont identiques au calcul pythagoricien classique pour les 4 profils. La Source et la Trace de **Jeanne Fil** valent 11, alors que le calcul classique (somme totale réduite) donne 2. Le 11 vient de la route « par mot » (JEANNE = 11 + FIL = 9 → 2 + 9 = 11), et la règle de la méthode garde un maître trouvé sur n'importe quelle route. C'est documenté dans `moteur/numerologie.py` (`_lire`) et verrouillé par les tests de référence. À garder en tête si une lectrice compare avec un calculateur en ligne.

Les tests du moteur passent : `test_maisons`, `test_numerologie`, `test_ephemerides` et `test_temps` donnent 294 réussis et 2 ignorés.

## 2. Concordance écran ↔ calcul

- `app.py` (`/api/ciel/<id>`, l. 2970-2977) construit les clés `{astre}_{signe}` et `{astre}_{maison}`. `static/guide.js` (l. 73-76) lit `ciel.astres[astre].textes`, donc le bon astre.
- Le corpus est complet : les 144 clés astre+signe (10 astres, plus l'Ascendant et le MC) et les 120 clés astre+maison existent toutes. Il n'y a aucune clé orpheline.
- Vérification de bout en bout sur l'API, pour jeanne-fil et martin-boucher : pour les 12 points, le texte affiché est celui de la clé recalculée à partir de la référence. **0 écart.** Les autres profils sont protégés par un mot de passe, mais ils passent par le même code.
- L'Ascendant et le MC n'ont pas de texte de maison. C'est voulu (`maison: None`).

## 3. Textes à reprendre

Classés par gravité.

| Gravité | Clé | Fichier | Phrase en cause | Problème |
|---|---|---|---|---|
| **Confusion de maisons** | `soleil_7` | ciel_maison_1 | « Tu te découvres dans le regard de quelqu'un : le couple, les associations, **les amitiés de longue date**. » | Les amitiés relèvent de la maison 11. La maison 7, c'est le vis-à-vis : le couple, les associés, les partenaires. Mettre plutôt « les partenaires » ou « les associés ». |
| **Faute de grammaire** | `lune_11` | ciel_maison_1 | « Il te faut appartenir à une communauté et que des gens **sont** présents quelque part. » | Il faut « soient ». La phrase est aussi bancale : « …et savoir que des gens sont là, quelque part. » |
| Glissement (fait inexact) | `mc_balance` | ciel_signe_3 | « Le Milieu du Ciel désigne […] le point situé **juste au-dessus de ta ville natale**. » | C'est la définition du zénith, pas du MC. Le MC est le point le plus haut que le Soleil atteint dans sa course, au sud. `mc_poissons` dit plus justement « le haut de la voûte ». À aligner. |
| Glissement (dramatisation) | `saturne_capricorne` | ciel_signe_3 | « **Une famille qui allait mal, un parent absent, un rôle d'adulte assumé à douze ans** faute de mieux. » | Saturne est chez lui en Capricorne : la lecture classique, c'est la solidité et l'ambition patiente. Il y reste environ 2 ans et demi, donc toute une génération le partage. Imposer un traumatisme d'enfance à tous ces lecteurs va au-delà de la combinaison. Le présenter comme une possibilité, ou parler d'un sérieux précoce sans scénario. |
| Léger | `soleil_11` | ciel_maison_1 | « Tu trouves ta place au milieu des autres, **en soutien plutôt qu'en vedette**. » | Le Soleil en 11 brille *à travers* le groupe et ses idéaux, souvent comme meneur ou porte-parole. « En soutien » restreint le sens. Mettre plutôt « avec les autres plutôt que seul en scène ». |
| Léger (registre) | `uranus_belier` | ciel_signe_3 | « **Tu** pars d'un coup, sans prévenir personne. » | Les 11 autres entrées Uranus (et celles de Neptune et Pluton) en signe sont écrites au collectif (« ici », « on »), parce que c'est une position partagée par toute une génération. Celle-ci parle à « tu ». À harmoniser. |

**Vérifié et jugé conforme** (exemples demandés) : `mars_2` parle d'énergie mise pour l'argent et les biens, et de défendre ce qu'on possède. `lune_cancer` parle du foyer comme d'un « besoin profond ». Les 12 maisons sont bien distinguées pour chaque astre : la 8 parle d'intime, d'argent partagé et des fins, la 12 de retrait, la 6 du quotidien et de la santé. Aucune confusion 2/8, 3/9 ou 6/12 n'a été trouvée.

*Note :* `ciel_maison_2` est en cours d'édition par une autre session. L'audit a lu son état au 2026-12-07 et ne l'a pas modifié.
