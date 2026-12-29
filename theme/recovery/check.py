#!/usr/bin/env python3
"""Look for broken references in a changed theme: check.py CHANGED_THEME ORIGINAL_THEME      (the original inside its source tree)

Reports what the change added: files that do not parse, pictures that do not exist, and names of resources, fonts,
styles, templates, pages and variables that nothing defines. Names that OrangeFox itself leaves undefined do not count.
"""
import re, sys
import xml.etree.ElementTree as ET
from pathlib import Path


def names(t):
    """Every name the recovery's own code can set."""
    t = Path(t); code = ''.join(p.read_text(errors='ignore') for d in (t.parent.parent, t.parent.parent.parent) for p in (*d.glob('*.cpp'), *d.glob('*.h*')))
    return set(re.findall(r'"(\w+)"', code))


def scan(t, known):
    t, bad, have, use, files = Path(t), set(), {k: set() for k in ('image', 'font', 'style', 'template', 'page', 'variable')}, set(), 0
    for f in [*t.glob('*.xml'), *t.glob('pages/**/*.xml'), *t.glob('resources/*.xml'), *t.glob('themes/*.xml')]:
        s = re.sub(r'(\s)(\d+)="', r'\1n\2="', f.read_text().replace('encoding="utf-8"', '')); files += 1
        try: root = ET.fromstring(s)
        except ET.ParseError as e: bad.add(f'{f.relative_to(t)}: {e}'); continue
        for n in root.iter():
            name = n.get('name')
            if n.tag in ('image', 'shape', 'animation') and name:
                have['image'].add(name); p = n.get('filename')
                if p and n.tag == 'image' and '%' not in p and not any((t / 'images' / (p + e)).is_file() for e in ('', '.png', '.jpg')): bad.add(f'picture {p}')
            elif n.tag in ('font', 'variable') and name: have[n.tag].add(name)
            elif n.tag in ('style', 'page') and name: have[n.tag].add(name)
            elif n.tag == 'template' and name: (have['template'].add(name) if len(n) else use.add(('template', name)))
            if n.get('style'): use.add(('style', n.get('style')))
            if n.tag == 'font' and n.get('resource'): use.add(('font', n.get('resource')))
            if n.tag == 'image' and n.get('resource'): use.add(('image', n.get('resource')))
            if n.tag == 'icon' and n.get('res'): use.add(('image', n.get('res')))
            if n.tag == 'action' and n.get('function') in ('page', 'overlay') and n.text: use.add(('page', n.text.strip()))
            if n.tag == 'action' and n.get('function') == 'set' and n.text: have['variable'].add(n.text.split('=')[0])
            for v in [*n.attrib.values(), n.text or '']: use |= {('variable', x) for x in re.findall(r'%(\w+)%', v)}
    miss = {(k, v) for k, v in use if '%' not in v and v not in have[k] and not (k == 'variable' and v in known)}
    return bad, miss, files


known = names(sys.argv[2]); a, b = scan(sys.argv[1], known), scan(sys.argv[2], known); new = sorted(a[0] - b[0]) + sorted(f'{k} "{v}" is not defined' for k, v in a[1] - b[1])
print('\n'.join(new) or f'{a[2]} files, nothing broken'); sys.exit(bool(new))
