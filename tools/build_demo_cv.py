#!/usr/bin/env python3
"""Construit le CV neutre utilisé pour essayer la visionneuse (jamais le CV d'Adam)."""
import hashlib
import io
import json
from pathlib import Path
import shutil

import pymupdf
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent


def build(light=False):
    output = io.BytesIO()
    page = canvas.Canvas(output, pagesize=A4, invariant=1)
    page.setTitle('Name - CV de démonstration')
    page.setAuthor('Nocturnz')
    width, height = A4
    bg, text, muted, accent = ('#ffffff', '#11182c', '#54607a', '#4650ff') if light else ('#05071f', '#f2f6fa', '#a4b1c6', '#9be0dc')
    page.setFillColor(HexColor(bg)); page.rect(0, 0, width, height, fill=1, stroke=0)
    def line(label, y, size=12, color=text, bold=False):
        page.setFont('Helvetica-Bold' if bold else 'Helvetica', size)
        page.setFillColor(HexColor(color)); page.drawString(48, y, label)
    line('CV DE DÉMONSTRATION', height - 58, 9, accent, True)
    line('Name', height - 120, 47, text, True)
    line('Votre activité / votre spécialité', height - 153, 16, accent)
    line('bonjour@example.com', height - 184, 11, muted)
    page.linkURL('mailto:bonjour@example.com', (48, height - 188, 220, height - 174), relative=0)
    line('À PROPOS', height - 245, 11, accent, True)
    for i, label in enumerate(['Ce document est un exemple neutre pour essayer la visionneuse.',
                               'Remplacez-le par votre CV avant de publier votre portfolio.']):
        line(label, height - 272 - i * 19, 11, muted)
    for y, title, labels in [
        (height - 350, 'EXPÉRIENCES', ['Votre poste / votre projet', 'Votre rôle, vos missions, vos réalisations.']),
        (height - 455, 'FORMATION', ['Votre formation', 'Établissement, période et spécialisation.']),
        (height - 560, 'COMPÉTENCES', ['Votre pratique', 'Les outils et les méthodes que vous utilisez.']),
    ]:
        line(title, y, 11, accent, True)
        line(labels[0], y - 28, 14, text, True)
        line(labels[1], y - 52, 11, muted)
    line('Name / Portfolio personnel', 56, 10, muted)
    page.showPage(); page.save()
    return output.getvalue()


def main():
    demo = ROOT / 'demo'
    assets = demo / 'images' / 'cv'; assets.mkdir(parents=True, exist_ok=True)
    versions = {}
    for light, name in [(False, 'cv'), (True, 'cv-clair')]:
        pdf = build(light)
        (demo / (name + '.pdf')).write_bytes(pdf)
        document = pymupdf.open(stream=pdf, filetype='pdf')
        pix = document[0].get_pixmap(matrix=pymupdf.Matrix(1.7, 1.7), alpha=False)
        image = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        target = assets / (name + '.webp')
        image.save(target, 'WEBP', quality=88)
        versions['vPrint' if light else 'v'] = hashlib.sha256(target.read_bytes()).hexdigest()[:10]
    versions['links'] = [{'url': 'mailto:bonjour@example.com', 'x': 8.06, 'y': 20.65, 'w': 30, 'h': 1.8}]
    (assets / 'cv.json').write_text(json.dumps(versions, ensure_ascii=False, indent=2) + '\n')
    template = ROOT / 'tools' / 'template'
    shutil.copytree(assets, template / 'images' / 'cv', dirs_exist_ok=True)
    for name in ['cv.pdf', 'cv-clair.pdf']:
        shutil.copy2(demo / name, template / name)
    print('CV Name de démonstration généré : version écran, version papier et visionneuse.')


if __name__ == '__main__':
    main()
