#!/usr/bin/env python3
"""Synchronise le moteur local dans le sandbox et le template, sans contenu personnel.

    python3 tools/sync_portfolio.py [--source ../adam-portfolio]

Le dépôt source est uniquement lu. Les données de démonstration sont conservées.
Le template embarqué permet ensuite de créer un portfolio sans le dépôt source.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "tools" / "template"
PAGES = ["index.html", "projets.html", "projet.html", "groupe.html",
         "projets-perso.html", "projets-academiques.html", "404.html", "admin.html"]


def substitute(text, pattern, replacement, count=1):
    result, total = re.subn(pattern, lambda _: replacement, text, count=count, flags=re.S)
    if not total:
        raise ValueError("Structure source non reconnue : " + pattern[:90])
    return result


def neutral_html(text, page):
    text = re.sub(r'<meta property="og:image"[^>]*>\s*', '', text)
    text = re.sub(r'<link rel="alternate icon"[^>]*>\s*', '', text)
    text = text.replace('href="../ciel.css"', 'href="ciel.css"')
    text = text.replace('href="/#', 'href="index.html#').replace('href="/"', 'href="index.html"')
    text = re.sub(r'(href|src)="/(favicon.svg|style.css|ciel.css)', r'\1="\2', text)
    text = text.replace('Bruxelles, Belgique', 'Portfolio personnel')
    text = text.replace('https://adam.nocturnz.xyz/', './')
    text = text.replace("Portfolio d'Adam", 'Votre portfolio')
    text = text.replace('« Union Oasis Forest »', '« Atelier graphique »')
    text = text.replace('un portfolio Starx', 'Nocturnz Portfolio')
    text = text.replace('Adam', 'Name')
    text = re.sub(r'<meta (name="description"|property="og:description") content="[^"]*">',
                  r'<meta \1 content="Portfolio personnel : projets, parcours et contact.">', text)
    if page == 'index.html':
        text = re.sub(r'(<title>|<meta property="og:title" content=")Name[^<"]*', r'\1Name — Portfolio', text)
        for element_id, value in {
            'js-owner': 'Name', 'js-role-main': 'Direction artistique',
            'js-role-accent': '· identité · photo · vidéo',
            'js-bio': 'Votre univers, vos idées, vos projets.<br>Un espace à remplir à votre façon.',
            'js-about-title': 'Un peu de <span class="grad-text">vous</span>',
            'js-parcours-sub': 'Les étapes de votre parcours, à compléter depuis l’éditeur.',
            'js-stage-cta-title': 'Votre prochaine étape',
            'js-stage-cta-text': 'Un encart que vous pouvez adapter ou masquer.',
        }.items():
            text, total = re.subn(rf'(<(\w+)[^>]*\bid="{element_id}"[^>]*>).*?</\2>',
                                 lambda m: m[1] + value + '</' + m[2] + '>', text, count=1, flags=re.S)
            if not total:
                raise ValueError('Champ source introuvable : ' + element_id)
        for index in range(2):
            text = substitute(text, rf'(<p[^>]*data-about-index="{index}"[^>]*>).*?</p>',
                              f'<p class="about-lede" data-about-index="{index}">Présentez votre démarche, votre parcours et ce que vous aimez créer.</p>')
        text = substitute(text, r'<div id="js-skills">.*?\n      </div>\n    </div>',
                          '<div id="js-skills"></div>\n    </div>')
        text = substitute(text, r'  <section class="projects-section boutique-section".*?\n</main>',
                          '''  <section class="projects-section boutique-section" id="outils" aria-labelledby="boutique-title" hidden>
    <div class="wrap"><div class="boutique-panel">
      <header class="section-head boutique-heading"><h2 id="boutique-title">Mes collections</h2><p>Plusieurs projets, un même univers. Explorez les collections.</p></header>
      <div id="creator-groups"></div>
    </div></div>
  </section>
</main>''')
    if page == 'projets.html':
        for old, new in [
            ('images/thumbs/union-oasis-forest-miniature-1787866364017-0.webp', 'images/demo-09.webp'),
            ('images/thumbs/chloe-ly-x-basebelgium-miniature-1790900488576-0.webp', 'images/demo-07.webp'),
            ('images/union-oasis-forest-site-web-accueil.webp', 'images/demo-04.webp'),
            ('Community management', 'Graphisme'), ('data-theme-filter="social"', 'data-theme-filter="graphisme"'),
            ('?tag=social#tous-les-projets', '?tag=graphisme#tous-les-projets'),
            ('data-theme-filter="web"', 'data-theme-filter="photo"'), ('?tag=web#tous-les-projets', '?tag=photo#tous-les-projets'),
            ('· Web', '· Photo'), ('<h2>Web</h2>', '<h2>Photo</h2>'),
        ]:
            text = text.replace(old, new)
        cases = ''.join(f'''<a class="format-case" href="projet.html?id=formats-courts">
          <img class="format-art" src="images/demo-{i:02}.webp" alt="Visuel de démonstration" loading="lazy">
          <div class="format-top"><span class="format-type">Démonstration</span></div>
          <div class="format-copy"><h3>Format court · {n}</h3><p>Un visuel d’exemple, à remplacer par votre contenu.</p></div>
        </a>''' for n, i in enumerate([2, 5, 8], 1))
        text = substitute(text, r'(<div class="format-track" id="format-carousel"[^>]*>).*?\n          </div>',
                          '<div class="format-track" id="format-carousel" aria-label="Formats verticaux">' + cases + '\n          </div>')
    return text


def neutral_script(text):
    text = text.replace("'CV Etudiant COM - Adam Karroum - ISFSC.pdf'", "'CV.pdf'")
    text = text.replace('CV d’Adam', 'CV de Name')
    text = text.replace("location.hostname || 'adam.nocturnz.xyz'", "location.hostname || 'localhost'")
    text = text.replace("l.url.replace(/^https:\\/\\/adam\\.nocturnz\\.xyz\\//, '')",
                        "(new URL(l.url, location.href).origin === location.origin ? new URL(l.url, location.href).pathname.replace(/^\\//, '') + new URL(l.url, location.href).search + new URL(l.url, location.href).hash : l.url)")
    text = text.replace('href="/"', 'href="index.html"')
    text = text.replace('Adam', 'Name')
    text = substitute(text, r"var featuredOrder = \[[^\]]*\];", 'var featuredOrder = [];')
    text = text.replace('var index = featuredOrder.indexOf(card.id);',
                        'var orderIds = Array.isArray(site.featuredOrder) ? site.featuredOrder : featuredOrder;\n      var index = orderIds.indexOf(card.id);')
    text = text.replace('return index === -1 ? featuredOrder.length : index;',
                        'return index === -1 ? orderIds.length : index;')
    start = text.index('  function renderCreatorTools(site, projects){')
    end = text.index('  function initFormatCarousel(', start)
    function = text[start:end]
    function = function.replace("    var toolsInDev = ['ngc-soft', 'ngc-hub', 'nocturnz-review'];", "")
    function = function.replace("(!project.hidden || project.id === 'nocturnz-edit')", "!project.hidden")
    function = function.replace('project.hidden || toolsInDev.includes(project.id)', 'project.hidden')
    prepare = """
    var host = document.getElementById('creator-groups');
    var section = document.getElementById('outils');
    if (!host || !section) return;
    var collections = groupsOf(site).filter(function(group){
      return !group.parent && groupVisible(site, group.id) && projects.some(function(p){ return p.group === group.id && !p.hidden; });
    });
    section.hidden = !collections.length;
    host.innerHTML = '';
    collections.forEach(function(group){
      var row = document.createElement('section');
      row.className = 'creator-tool-group';
      row.setAttribute('aria-label', group.title);
      var grid = document.createElement('div');
      grid.id = 'collection-' + group.id;
      grid.className = 'creator-tool-grid';
      grid.dataset.creatorTools = group.id;
      grid.setAttribute('role', 'group');
      grid.setAttribute('aria-label', group.title);
      grid.tabIndex = 0;
      row.appendChild(grid);
      host.appendChild(row);
    });
"""
    function = function.replace('  function renderCreatorTools(site, projects){', '  function renderCreatorTools(site, projects){' + prepare)
    text = text[:start] + function + text[end:]
    return text


def neutral_admin(text):
    # L'éditeur Nocturnz garde sa palette bleue, indépendamment de celle de la source.
    colors = {
        '#0a0713': '#05071f', '#1a1030': '#080d37', '#060409': '#030514',
        '#8659c9': '#4650ff', '#9a6ad9': '#5b63ff', '#cbb3ec': '#a3aeff',
        '45,30,75': '22,28,92', '210,180,240': '140,160,255',
        '110,80,220': '70,80,255', '20,12,35': '8,13,55',
        '190,150,225': '140,160,255', '134,89,201': '70,80,255',
        '60,35,95': '22,28,92', '203,179,236': '163,174,255',
        '20,10,35': '5,7,31',
    }
    opening, styles = text.split('<style>', 1)
    styles, rest = styles.split('</style>', 1)
    for old, new in colors.items():
        styles = styles.replace(old, new)
    text = opening + '<style>' + styles + '</style>' + rest
    text = text.replace("var REPO_OWNER = 'tristede';", "var REPO_OWNER = '';")
    text = text.replace("var REPO_NAME = 'portfolio';", "var REPO_NAME = '';")
    text = text.replace("var OAUTH_WORKER_URL = 'https://portfolioadamxbc.tristederk.workers.dev';", "var OAUTH_WORKER_URL = '';")
    text = text.replace("var TOKEN_KEY = 'portfolio_admin_pat_v1';", "var TOKEN_KEY = 'portfolio_admin_unconfigured';")
    text = text.replace("document.querySelector('.topbar .actions a[href*=\"github.io\"]')",
                        "document.querySelector('.topbar .actions a')")
    marker = "      $('repo-label').textContent = REPO_OWNER + '/' + REPO_NAME;"
    text = text.replace(marker, '''      if (!REPO_OWNER || !REPO_NAME){
        $('repo-label').textContent = 'Dépôt à configurer dans config.json';
        return;
      }
      TOKEN_KEY = 'portfolio_admin_pat_' + REPO_OWNER + '/' + REPO_NAME;
''' + marker)
    text = text.replace("var ADMIN_BUILD = '2026-10-05-a';", "var ADMIN_BUILD = 'nocturnz-template-2026-12-01';")
    # Libellés et commentaires hérités, jamais une identité personnelle en secours.
    text = text.replace('union-oasis-forest', 'atelier-graphique').replace('tristede', 'votre-compte')
    text = text.replace('Starx', 'Nocturnz')
    text = re.sub(r'  // Vide pour un portfolio seul.*?  var BASE_PATH',
                  "  // Chemin vide pour un portfolio autonome.\n  var BASE_PATH", text, flags=re.S)
    return text


def empty_data(theme):
    return {'site': {
        'owner': 'Name', 'kicker': '', 'roleMain': '', 'roleAccent': '', 'bio': '',
        'aboutParagraphs': ['', ''], 'contactEmail': 'bonjour@example.com',
        'socialLinks': [{'platform': 'linkedin', 'url': 'https://www.linkedin.com/'},
                        {'platform': 'instagram', 'url': 'https://www.instagram.com/'},
                        {'platform': 'email'}], 'favoriProjectId': '', 'favoriGroupId': '',
        'timeline': [], 'groups': [], 'skills': [], 'theme': theme,
        'stageCta': {'enabled': False, 'title': '', 'text': ''},
        'featuredTitle': 'Projets mis en avant', 'aboutTitle': 'Un peu de vous',
        'sections': [
            {'id': 'perso', 'page': 'perso', 'title': 'Projets perso', 'kicker': '01 — Perso', 'desc': ''},
            {'id': 'academique', 'page': 'academique', 'title': 'Projets académiques', 'kicker': '02 — Académique', 'desc': ''},
        ],
    }, 'projects': []}


def sync(source):
    # Tout préparer avant la moindre écriture : une structure source qui change
    # ne doit pas laisser une synchronisation à moitié terminée.
    files = {page: neutral_html((source / page).read_text(), page) for page in PAGES}
    files['admin.html'] = neutral_admin(files['admin.html'])
    files['script.js'] = neutral_script((source / 'script.js').read_text())
    files['style.css'] = (source / 'style.css').read_text()
    files['ciel.css'] = (source / 'ciel.css').read_text()
    # Effacer réellement les champs laissés vides et éviter les anciennes valeurs de secours.
    files['script.js'] = files['script.js'].replace('if (roleMain && site.roleMain)', "if (roleMain && site.roleMain != null)")
    files['script.js'] = files['script.js'].replace('if (roleAccent && site.roleAccent)', "if (roleAccent && site.roleAccent != null)")
    files['script.js'] = files['script.js'].replace('if (bioEl && site.bio)', "if (bioEl && site.bio != null)")
    files = {name: '\n'.join(line.rstrip() for line in content.splitlines()) + '\n' for name, content in files.items()}
    # L'éditeur reconnaît les versions numériques lorsqu'il prépare son iframe.
    version = str(int(hashlib.sha256(''.join(files.values()).encode()).hexdigest()[:12], 16))
    files['admin.html'] = files['admin.html'].replace('nocturnz-template-2026-12-01', 'nocturnz-template-' + version)
    for name in PAGES:
        files[name] = re.sub(r'(style.css|script.js)\?v=[^"\s]+', rf'\1?v={version}', files[name])
    files['favicon.svg'] = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#05071f"/><path d="M18 46V18h7l14 18V18h7v28h-7L25 28v18z" fill="#a3aeff"/></svg>\n'
    theme = json.loads((source / 'data.json').read_text())['site']['theme']
    for destination in [ROOT / 'demo', TEMPLATE]:
        destination.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            if destination.name == 'demo' and name.endswith('.html') and 'name="robots"' not in content:
                content = content.replace('<meta charset="UTF-8">', '<meta charset="UTF-8">\n<meta name="robots" content="noindex, nofollow">')
            (destination / name).write_text(content, encoding='utf-8')
        for rel in ['images/tape', 'images/bg-hor.webp', 'images/bg-vert.webp']:
            src = source / rel
            target = destination / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            if src.is_dir():
                shutil.copytree(src, target, dirs_exist_ok=True)
            else:
                shutil.copy2(src, target)
    for asset in (ROOT / 'demo' / 'images').glob('demo-*.webp'):
        shutil.copy2(asset, TEMPLATE / 'images' / asset.name)
    (TEMPLATE / 'data.json').write_text(json.dumps(empty_data(theme), ensure_ascii=False, indent=2) + '\n')
    (TEMPLATE / 'config.json').write_text(json.dumps({'owner': '', 'repo': '', 'branch': 'main', 'oauthWorker': '', 'demo': False}, indent=2) + '\n')
    (TEMPLATE / 'docs').mkdir(exist_ok=True)
    (TEMPLATE / 'docs' / '.gitkeep').touch()
    print(f'Moteur synchronisé depuis {source.name} : sandbox + tools/template ({version}).')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT.parent / 'adam-portfolio')
    args = parser.parse_args()
    sync(args.source.expanduser().resolve())
