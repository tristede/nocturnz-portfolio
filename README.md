# nocturnz-portfolio (dépôt tristede/nocturnz-portfolio)

Ce dépôt sert la vitrine du produit **Nocturnz**, en HTML/CSS/JS pur (aucune
dépendance, aucun build), via GitHub Pages sur la branche `main`.

## La suite Nocturnz

Nocturnz devient une suite d'outils pour créateurs, un dépôt par outil :

| Dépôt | Rôle |
|---|---|
| [`nocturnz-portfolio`](https://github.com/tristede/nocturnz-portfolio) | ce dépôt : la vitrine et le moteur de portfolios |
| [`nocturnz-review`](https://github.com/tristede/nocturnz-review) | review vidéo sans abonnement (commentaires à l'image près, versions, partage) |
| [`nocturnz-todo`](https://github.com/tristede/nocturnz-todo) | liste de tâches pour créateurs (en démarrage) |
| `nocturnz-edit` | extension pour Adobe Premiere Pro, traitements locaux (en développement, non public) |

## À la racine — l'accueil de la suite [Nocturnz](https://nocturnz.xyz/)

`index.html` présente les quatre outils. Les pages `review/`, `todo/` et `edit/`
présentent les autres outils (leur code vit dans leurs dépôts). Le design est partagé
(`nocturnz.css`, `ciel.css`), l'identité du service vit dans `config.json`.

## `/portfolio` — la vitrine du portfolio

L'ancien accueil, déplacé : une page produit où Nocturnz fabrique des portfolios
que chacun remplit lui-même, sans abonnement ni code (`portfolio/index.html`).

## Le moteur et l'exemple vivant

Le premier portfolio construit avec ce moteur — celui d'Adam — a son propre
dépôt depuis septembre 2026, sur [`adam.nocturnz.xyz`](https://adam.nocturnz.xyz/)
([`tristede/adam`](https://github.com/tristede/adam)). C'est là que vivent le
code du moteur à jour, son modèle de données et sa documentation. Une copie
neutre à jour est embarquée dans `tools/template/` pour fabriquer de nouveaux
portfolios, sans copier son identité, ses projets ou ses documents personnels.

## `/demo` — bac à sable

Un admin + un portfolio-jouet entièrement autonomes : tout s'y modifie, rien
n'est publié (voir `demo/admin.html`).

Le sandbox reprend le moteur actuel : catalogue avec filtres et thématiques,
sélections défilantes, collections, groupes imbriqués, visionneuse du CV,
et les deux modes d’édition. L’identité reste **Name**. Les images, le CV et
les projets sont explicitement des exemples. `demo/config.json` garde
`demo: true`, sans dépôt ni authentification ; les changements vivent dans l’onglet.

Pour synchroniser depuis la dernière version **locale** du portfolio :

```
python3 tools/sync_portfolio.py --source ../adam-portfolio
```

La source est uniquement lue. Le script actualise le moteur du sandbox et du
template, conserve `demo/data.json` et neutralise les textes, liens et contenus
propres au portfolio source. `tools/build_demo_cv.py` régénère les documents
Name de démonstration (ReportLab, PyMuPDF et Pillow).

## `/tools` — fabriquer un nouveau portfolio

```
python3 tools/nouveau-portfolio.py ../portfolio-neuf --github pseudo --repo mon-portfolio
```

Copie le template neutre embarqué (pages, `script.js`, `style.css`, `admin.html`,
`ciel.css`, décors et CV d’exemple). Aucun autre clone n’est requis. Le nouveau
`data.json` est vide, avec le nom **Name** par défaut (`--owner` pour le changer),
prêt à être rempli depuis `/admin.html`. La configuration GitHub est celle des
arguments de la commande et le mode démonstration est désactivé. L’option
`--source` accepte un autre template neutre déjà préparé.
Check-list complète (domaine, Worker OAuth, transfert
du dépôt au client) dans [`CONTEXTE.md`](CONTEXTE.md).

Vérifications locales : `python3 -m unittest discover -s tools -p 'test_*.py'`.
