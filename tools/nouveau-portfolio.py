#!/usr/bin/env python3
"""Crée un portfolio Name autonome depuis le template neutre embarqué.

python3 tools/nouveau-portfolio.py ../portfolio-neuf --github pseudo --repo portfolio
Pour actualiser le moteur : python3 tools/sync_portfolio.py --source ../adam-portfolio
"""
import argparse
import html
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent


def create(destination, owner, github, repo, branch='main', oauth='', source=None):
    source = (source or ROOT / 'tools' / 'template').expanduser().resolve()
    destination = destination.expanduser().resolve()
    required = ['index.html', 'admin.html', 'script.js', 'style.css', 'ciel.css', 'data.json']
    for name in required:
        if not (source / name).is_file():
            raise ValueError(f'Template incomplet : {source / name}. Lance tools/sync_portfolio.py.')
    if source == destination or source in destination.parents or destination in source.parents:
        raise ValueError('Le dossier de destination doit être distinct du template et de ses parents.')
    if destination.exists() and any(destination.iterdir()):
        raise ValueError(f'« {destination} » existe déjà et n’est pas vide.')
    data = json.loads((source / 'data.json').read_text())
    if data['site'].get('owner') != 'Name' or data.get('projects'):
        raise ValueError('La source doit être un template neutre Name, sans projets personnels. Utilise tools/sync_portfolio.py pour le préparer.')
    shutil.copytree(source, destination, dirs_exist_ok=True)
    data['site']['owner'] = owner
    if owner != 'Name':
        for page in destination.glob('*.html'):
            if page.name != 'admin.html':
                page.write_text(page.read_text().replace('Name', html.escape(owner)), encoding='utf-8')
    (destination / 'data.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    (destination / 'config.json').write_text(json.dumps({
        'owner': github, 'repo': repo, 'branch': branch, 'oauthWorker': oauth, 'demo': False,
    }, ensure_ascii=False, indent=2) + '\n')
    (destination / '.gitignore').write_text('.DS_Store\n_artifact_preview.html\n__pycache__/\n')
    for tool in ['build_preview.py', 'pdfpages.swift']:
        target = destination / 'tools' / tool
        target.parent.mkdir(exist_ok=True)
        shutil.copy2(ROOT / 'tools' / tool, target)
    (destination / 'README.md').write_text(f'''# Portfolio de {owner}

Site statique HTML/CSS/JS avec éditeur visuel et formulaire d’administration.

## Aperçu local

    python3 -m http.server 8000

Le contenu est dans data.json. Le nom affiché, les textes, les compétences,
le parcours, les projets et les groupes se changent depuis admin.html.
Le template est vide : aucun projet ou document personnel n’est copié.

## Mise en ligne

1. Créer le dépôt {github}/{repo} et y pousser ce dossier.
2. Activer GitHub Pages sur la branche {branch}.
3. Configurer oauthWorker dans config.json si la connexion OAuth est souhaitée.
   La connexion par token est aussi disponible.
4. Remplacer le CV de démonstration (cv.pdf, cv-clair.pdf, images/cv/),
   les images d’exemple, les métadonnées et le favicon avant publication.

Le mode de démonstration est désactivé dans ce template. L’éditeur utilise
uniquement le dépôt défini dans config.json ; aucun dépôt de secours.
''', encoding='utf-8')
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--owner', default='Name')
    parser.add_argument('--github', required=True)
    parser.add_argument('--repo', required=True)
    parser.add_argument('--branch', default='main')
    parser.add_argument('--oauth', default='')
    parser.add_argument('--source', type=Path, help='autre template neutre déjà préparé')
    args = parser.parse_args()
    try:
        output = create(args.destination, args.owner, args.github, args.repo, args.branch, args.oauth, args.source)
    except ValueError as error:
        sys.exit(str(error))
    print(f'Portfolio créé : {output}\nIdentité : {args.owner}\nDépôt configuré : {args.github}/{args.repo}')


if __name__ == '__main__':
    main()
