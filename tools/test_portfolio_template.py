"""Vérifications de la copie neutre et des portfolios générés, sans réseau."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('new_portfolio', ROOT / 'tools' / 'nouveau-portfolio.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


class PortfolioTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.destination = Path(self.temporary.name) / 'portfolio'

    def test_new_portfolio_is_empty_name_and_independent(self):
        generator.create(self.destination, 'Name', 'example-owner', 'example-portfolio')
        data = json.loads((self.destination / 'data.json').read_text())
        config = json.loads((self.destination / 'config.json').read_text())
        self.assertEqual(data['site']['owner'], 'Name')
        self.assertEqual(data['projects'], [])
        self.assertEqual(data['site']['groups'], [])
        self.assertFalse(config['demo'])
        self.assertEqual((config['owner'], config['repo']), ('example-owner', 'example-portfolio'))
        for path in ['admin.html', 'ciel.css', '404.html', 'favicon.svg', 'cv.pdf', 'images/cv/cv.json', 'tools/build_preview.py']:
            self.assertTrue((self.destination / path).is_file(), path)
        for path in self.destination.glob('*'):
            if path.suffix not in ['.html', '.js', '.json', '.css']:
                continue
            text = path.read_text().lower()
            for identity in ['adam.nocturnz.xyz', 'portfolioadamxbc', 'chloe-ly', 'union-oasis-forest']:
                self.assertNotIn(identity, text, f'{path.name}: {identity}')

    def test_custom_owner_is_html_escaped(self):
        generator.create(self.destination, 'Test <atelier>', 'example', 'portfolio')
        text = (self.destination / 'index.html').read_text()
        self.assertIn('Test &lt;atelier&gt;', text)
        self.assertNotIn('Test <atelier>', text)
        self.assertEqual(json.loads((self.destination / 'data.json').read_text())['site']['owner'], 'Test <atelier>')

    def test_existing_destination_is_preserved(self):
        self.destination.mkdir()
        marker = self.destination / 'existing.txt'
        marker.write_text('keep')
        with self.assertRaises(ValueError):
            generator.create(self.destination, 'Name', 'example', 'portfolio')
        self.assertEqual(marker.read_text(), 'keep')

    def test_sandbox_cannot_fall_back_to_a_real_repository(self):
        config = json.loads((ROOT / 'demo' / 'config.json').read_text())
        self.assertTrue(config['demo'])
        self.assertEqual(config['owner'], '')
        self.assertEqual(config['repo'], '')
        admin = (ROOT / 'demo' / 'admin.html').read_text()
        self.assertIn("var REPO_OWNER = '';", admin)
        self.assertIn("var REPO_NAME = '';", admin)
        self.assertIn('if (cfg && cfg.demo){ demarreDemo(); return; }', admin)

    def test_template_and_sandbox_share_the_engine(self):
        for name in ['script.js', 'style.css', 'ciel.css']:
            self.assertEqual((ROOT / 'demo' / name).read_bytes(), (ROOT / 'tools' / 'template' / name).read_bytes(), name)
        demo_admin = (ROOT / 'demo' / 'admin.html').read_text()
        self.assertEqual(demo_admin, (ROOT / 'tools' / 'template' / 'admin.html').read_text())

    def test_all_demo_media_exist(self):
        data = json.loads((ROOT / 'demo' / 'data.json').read_text())
        def verify(value):
            if isinstance(value, dict):
                for entry in value.values(): verify(entry)
            elif isinstance(value, list):
                for entry in value: verify(entry)
            elif isinstance(value, str) and value.startswith('images/'):
                self.assertTrue((ROOT / 'demo' / value).is_file(), value)
        verify(data)


if __name__ == '__main__':
    unittest.main()
