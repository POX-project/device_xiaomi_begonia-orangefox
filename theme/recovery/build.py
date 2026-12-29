#!/usr/bin/env python3
"""Turn the OrangeFox interface (12.1 and 16.0 branches) into POX Recovery: name and look.

  build.py THEME_DIR            change a theme in place: gui/theme/portrait_hdpi in the source tree, before building.
                                Also makes the recovery draw cut corners instead of round ones (gui/resources.cpp)
  build.py THEME_DIR OUT_DIR    write a changed copy (OUT_DIR/twres) and OUT_DIR/.theme, the colours alone,
                                which OrangeFox reads from its own settings folder without a new build

THEME_DIR can also be the twres folder unpacked from a finished recovery image; its corners stay round then.
The pictures in assets/ come from assets.py and art.py, the new pages from pages.py.
"""
import argparse, re, shutil, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / 'boot')]
import mark as m
import pages

ASSETS = Path(__file__).resolve().parent / 'assets'
NAVY, MINT, CORAL, LIGHT = '#030164', '#00E599', '#FF4B3E', '#F5F7FD'
CARD, MUTED = '#13117C', '#A9ACD9'
# "Dark" becomes POX. Warm greys and creams turn into navy, off-white and the tints between them.
STYLE = {'#ffe2bd': LIGHT, '#100E0D': NAVY, '#1f1811': CARD, '#1f181166': CARD + '66', '#100E0D66': NAVY + '66', '#c4a68b': MUTED,
         '#957a63': '#7F82BF', '#807463': MUTED, '#5a4a38': '#3B399A', '#3c3125': '#24228A', '#1B1C1F': CARD, '#12121444': CARD + '44',
         '#5F636844': '#A9ACD944', '#fff3e1': '#E0FFF4', '#ffe0b0': '#B3F9E0', '#ffcc7e': '#80F2CC', '#ffb74d': '#4DECB8', '#ffa726': '#26E8A8',
         '#ed7002': MINT, '#e65c00': '#00CC88', '#d84c00': '#00A870', '#712300': '#00593C', '#601e00': '#004730', '#FFA244': CORAL}
ACCENT = {'#ed6f02': MINT, '#D86100': '#00B87A'}


def recolour(text, table):
    low = {k.lower(): v for k, v in table.items()}
    return re.sub(r'#[0-9A-Fa-f]{8}|#[0-9A-Fa-f]{6}', lambda x: low.get(x[0].lower(), x[0]), text)


def svg(w, h, body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>\n'


def path(points, col, *holes):
    d = ''.join('M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in p) + 'Z' for p in (points, *holes))
    return f'<path fill="{col}" fill-rule="evenodd" d="{d}"/>'


def logo(cols):
    """Drawn at 2x by OrangeFox: 519 px wide, the same size and place as the boot picture."""
    k = 1080 * .48 / 1390.9 / 2
    at = lambda ps: [((x - 531.5) * k, (y - 611.5) * k) for x, y in ps]
    outer, hole = m.ring(0, 1)
    return svg(259.2, 230.3, path(at(m.bar(531.5, 1)), cols[0]) + path(at(m.bar(803.5, 1)), cols[1]) + path(at(outer), cols[2], at(hole)))


def ring(x, y, w, h, c):
    """A box with the O's cut corners."""
    return [(x + c, y), (x + w - c, y), (x + w, y + c * 1.4), (x + w, y + h - c), (x + w - c, y + h), (x + c, y + h), (x, y + h - c * 1.4), (x, y + c)]


def shapes():
    # OrangeFox tints the black shapes with the accent or the text colour.
    B, tick = '#000000', [(13, 27), (18, 22), (24, 28), (37, 15), (42, 20), (24, 38)]
    dot = lambda c, r: ring(c - r, c - r, 2 * r, 2 * r, r * .55)
    return {'Logos/logo_o': logo((MINT, CORAL, LIGHT)), 'Logos/logo_w': logo((LIGHT,) * 3), 'Logos/logo_d': logo((CARD,) * 3),
            'Controls/checkbox_true_d': svg(54, 54, path(ring(0, 0, 54, 54, 11), B, tick)),
            'Controls/checkbox_false_d': svg(54, 54, path(ring(0, 0, 54, 54, 11), B, ring(5, 5, 44, 44, 9))),
            'Controls/radio_true_d': svg(60, 60, path(dot(30, 30), B, dot(30, 24)) + path(dot(30, 15), B)),
            'Controls/radio_false_d': svg(60, 60, path(dot(30, 30), B, dot(30, 24))),
            'Controls/handle': svg(96, 96, path(ring(33, 24, 30, 48, 9), B)),
            'Controls/handle_h': svg(96, 96, path(ring(24, 24, 48, 48, 12), B)),
            # "Slide to confirm": a cut plate, and a handle with two blades that point the way.
            'Controls/slider_classic': svg(984, 128, path(ring(0, 0, 984, 128, 32), B)),
            'Controls/handle_h_classic': svg(288, 128, path(ring(10, 10, 268, 108, 26), B, blade(98, 34), blade(150, 34))),
            'Controls/switch_off': svg(110, 72, path(ring(3, 9, 104, 54, 15), B, ring(9, 15, 92, 42, 12)) + path(ring(16, 22, 32, 28, 8), B)),
            'Controls/switch_on': svg(110, 72, path(ring(3, 9, 104, 54, 15), B, ring(62, 19, 36, 34, 9))),
            'Dialog/dialog_bg': svg(1008, 756, path(ring(85, 63, 839, 629, 40), B)),
            'Dialog/menu_sort': svg(516, 530, path(ring(24, 24, 468, 482, 32), B)),
            'Dialog/fm_sort': svg(516, 1012, path(ring(24, 24, 468, 962, 32), B)),
            'Dialog/snackbar': svg(1080, 192, path(ring(24, 24, 1032, 144, 30), B)),
            # The pictures of the authors lie under the card and show through this window.
            'About/card': svg(1080, 336, path(ring(48, 48, 984, 240, 36), B, ring(72, 72, 192, 192, 30))),
            'About/pox_fox': svg(1080, 408, path(ring(48, 48, 984, 312, 36), B, *(ring(x - 96, 72, 192, 192, 30) for x in (196, 540, 884))))}


def blade(x, y, w=40, h=60, t=20):
    """A chevron with the slant of the bars."""
    return [(x, y), (x + t, y), (x + w, y + h / 2), (x + t, y + h), (x, y + h), (x + w - t, y + h / 2)]


def keyboard(text):
    """Keys with cut corners, in navy. The thin 3D edge under every key goes."""
    head, seen = re.search(r'viewBox="([^"]+)"', text)[1], []
    for a in re.findall(r'<rect\b([^>]*)>', text):
        x, y, w, h = (float(re.search(rf'\b{k}="([^"]+)"', a)[1]) for k in ('x', 'y', 'width', 'height'))
        dark = any(c in a.lower() for c in ('1b1917', '242528'))
        seen.append(f'<rect width="1080" height="645" fill="#02014B"/>' if w > 1000 else path(ring(x, y, w, h, 16), '#24228A' if dark else CARD))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{head}">{"".join(seen)}</svg>\n'


# Every card, button, list group and pill of the interface is drawn by createShape() in gui/resources.cpp.
CORNERS = '''    // POX: corners are cut, not round
    {
        const float cut = std::min((float)radius, 0.6f * min_side);
        const auto cover = [](float d) { return std::max(0.0f, std::min(1.0f, d + 0.5f)); };
        for (int y = 0; y < h; ++y) {
            for (int x = 0; x < w; ++x) {
                const float l = x + 0.5f, r = w - l, t = y + 0.5f, b = h - t;
                float d = std::min(std::min(l, r), std::min(t, b));
                if (corners_to_round & RoundedCornerFlags::TOP_LEFT) d = std::min(d, (l + t - cut) * 0.7071f);
                if (corners_to_round & RoundedCornerFlags::TOP_RIGHT) d = std::min(d, (r + t - cut) * 0.7071f);
                if (corners_to_round & RoundedCornerFlags::BOTTOM_LEFT) d = std::min(d, (l + b - cut) * 0.7071f);
                if (corners_to_round & RoundedCornerFlags::BOTTOM_RIGHT) d = std::min(d, (r + b - cut) * 0.7071f);
                float a = cover(d);
                if (stroke > 0) a -= cover(d - stroke);
                const uint32_t alpha = (uint32_t)(color.alpha * a + 0.5f);
                if (alpha) *(data + y * w + x) = (alpha << 24) | (px & 0x00ffffff);
            }
        }
        return data;
    }

'''
MARK = '    // --- Rounded corner logic proceeds if radius > 0'


SPLASH = f'''<?xml version="1.0"?>
<!-- POX splash for OrangeFox: the boot picture in logo.bin, so power on > recovery has no jump.
     Begonia's build moves the interface 80 px down (TW_Y_OFFSET), so the picture goes 40 px up again. -->
<recovery>
	<details>
		<resolution width="1080" h="1920"/>
		<themeversion>3</themeversion>
	</details>
	<resources>
		<image name="splash_logo" filename="Default/Other/pox_splash" retainaspect="1"/>
		<font name="of" filename="KodeMono-Bold.ttf" size="44"/>
	</resources>
	<variables>
		<variable name="name_y" value="%screen_h%-300"/>
	</variables>
	<pages>
		<page name="splash">
			<background color="{NAVY}"/>
			<image>
				<image resource="splash_logo"/>
				<placement x="540" y="%center_y%-40" placement="4"/>
			</image>
			<text style="menu_text">
				<placement x="540" y="%name_y%" placement="4"/>
				<font resource="of" color="{MINT}"/>
				<text>POX Recovery</text>
			</text>
		</page>
	</pages>
</recovery>
'''
# Headings, captions, tabs, clock and buttons in Kode Mono. Body text keeps its font: long file names stay readable.
HEADINGS = ('title', 'Secondary-title', 'Secondary-navbar', 'caption', 'clock', 'mainbutton', 'info', 'font_b')
# Kode Mono has Latin letters only. These languages get the original font back.
OTHER_SCRIPTS = 'ar_SA bg_BG bn_BD el_GR fa_IR he_IL hi_IN ja_JP ko_KR ru sr_Cyrl th_TH uk_UA vi_VN'.split()
# Reboot page: the three colours of the mark. name, picture, left edge, plate
POWER = (('power_off', 'power_off', 42, CORAL), ('system', 'android', 378, MINT), ('recovery', 'mobile_wrench', 714, LIGHT))


def edit(f, *changes):
    s = f.read_text()
    for pattern, new in changes:
        s, n = re.subn(pattern, new, s, flags=re.S)
        if not n: raise SystemExit(f'{f}: nothing matches {pattern!r}; this OrangeFox version is not supported')
    f.write_text(s)


def style(text):
    """The POX style file, from OrangeFox's "Dark"."""
    text = recolour(text, STYLE)
    text = re.sub(r'(name="power_bg" value=")[^"]+', rf'\g<1>{NAVY}', text); text = re.sub(r'(name="power_hl" value=")[^"]+', rf'\g<1>{CARD}', text)
    text = re.sub(r'(name="logo_about" filename="SVG/Logos/)logo_w\.svg"', r'\g<1>logo_o.svg" scale="0.86"', text)
    head, icons = text.split('<!-- Icons -->', 1)
    icons = re.sub(rf'(filename="SVG/Icons/(?!battery|bolt)[^>]*tint="){LIGHT}', rf'\g<1>{MINT}', icons)
    head = re.sub(rf'(filename="SVG/Dialog/arrow_r[^>]*tint="){LIGHT}', rf'\g<1>{MUTED}', head)
    head = re.sub(r'(name="(?:menu_sort|fm_sort|snackbar)"[^>]*tint=")[^"]+', r'\g<1>#211F9C', head)
    return head + '<!-- Icons -->' + icons


def rename(t):
    """POX Recovery everywhere on screen. "Based on OrangeFox" goes on the About page, where OrangeFox's authors and links stay."""
    for f in t.glob('pages/*.xml'):
        s = f.read_text(); n = re.sub(r'(<text>|<listitem name="|fox_m_name=)((?:Unpack |Repack )?)OrangeFox(?: Recovery)?', r'\1\2POX Recovery', s)
        if n != s: f.write_text(n)
    for folder in languages(t):
        for f in folder.glob('*.xml'):
            s = f.read_text()
            f.write_text(re.sub(r'(<string name="(?!fox_websites")[^"]*"[^>]*>)([^<]*)', lambda x: x[1] + re.sub(r'OrangeFox(?: Recovery)?(?!\.\w)', 'POX Recovery', x[2]), s))
    edit(t / 'resources/images.xml', (r'(<font name="about" filename=")[^"]+', r'\g<1>KodeMono-Bold.ttf'))


def languages(t): return [d for d in (t / 'languages', t.parent / 'common/languages', t.parent / 'extra-languages/languages') if d.is_dir()]


def reboot(t, dark):
    extra, styles = '', ''
    for name, icon, x, plate in POWER:
        res = re.search(rf'<image name="{icon}" [^>]*>', dark)[0]
        extra += f'\t\t<shape name="pox_card_{name}" color="{plate}" radius="40" w="324" h="294"/>\n\t\t' + re.sub(r'tint="[^"]+"', f'tint="{NAVY}"', res.replace(f'name="{icon}"', f'name="pox_{name}"')) + '\n'
        styles += f'\t\t<style name="pox_card_{name}">\n\t\t\t<highlight color="%highlight_color%"/>\n\t\t\t<image resource="pox_card_{name}"/>\n\t\t</style>\n'
    styles += f'\t\t<style name="pox_card_text">\n\t\t\t<font resource="caption" color="{NAVY}"/>\n\t\t</style>\n'
    extra += '\t\t<image name="pox_glow" filename="Default/Other/pox_glow" retainaspect="1"/>\n\t\t<image name="pox_shade" filename="SVG/Logos/logo_d.svg" retainaspect="1" scale="2"/>\n'
    edit(t / 'resources/images.xml', (r'(<shape name="power_card")', extra + r'\t\t\1'))
    edit(t / 'resources/styles.xml', (r'(\t\t<style name="text_power_card">)', styles + r'\1'))
    f = t / 'pages/reboot.xml'; s = f.read_text()
    for name, icon, x, _ in POWER:
        s = re.sub(rf'<button style="power_card">((?:(?!</button>).)*?<placement x="{x}")', rf'<button style="pox_card_{name}">\1', s, flags=re.S)
        s = s.replace(f'<image resource="{icon}"/>\n\t\t\t\t<placement x="{x + 162}"', f'<image resource="pox_{name}"/>\n\t\t\t\t<placement x="{x + 162}"')
        if f'"pox_{name}"' not in s or f'"pox_card_{name}"' not in s: raise SystemExit(f'{f}: no "{name}" card')
    f.write_text(s.replace('"text_power_card"', '"pox_card_text"').replace('</button>', '</button>\n' + GLOW + GLOW.replace('pox_glow', 'pox_shade').replace('x="0" y="0"', 'x="540" y="%center_y%+520" placement="4"'), 1))


GLOW = '\t\t\t<image>\n\t\t\t\t<image resource="pox_glow"/>\n\t\t\t\t<placement x="0" y="0"/>\n\t\t\t</image>\n'


def apply(t, kernel=''):
    t = Path(t)
    if not (t / 'themes/styles/Dark.xml').is_file(): raise SystemExit(f'{t} is not an OrangeFox theme')
    if (t / 'images/Default/Other/pox_glow.png').exists(): raise SystemExit(f'{t} already has the POX look')
    dark = t / 'themes/styles/Dark.xml'; dark.write_text(style(dark.read_text()))
    for f in [*t.glob('pages/**/*.xml'), *t.glob('resources/*.xml'), t / 'themes/accent.xml', *t.glob('themes/styles/*.xml')]:
        s = f.read_text(); n = recolour(s, ACCENT)
        if n != s: f.write_text(n)
    (t / 'themes/style.xml').write_text(dark.read_text())
    rename(t)
    reboot(t, dark.read_text())
    pages.nav(t); pages.home(t, kernel); pages.files(t); pages.results(t); pages.about(t)
    edit(t / 'pages/templates/base.xml', (r'(<template name="status_bg">\s*)', r'\1' + GLOW.lstrip() + '\t\t\t'))
    edit(t / 'pages/files.xml', (r'(<page name="filemanagerlist">.*?<template name="body_nav"/>\n)', r'\1' + GLOW))
    edit(t / 'resources/styles.xml', (r'(<style name="caption">\s*<font resource="caption" color=")%text%', r'\1%accent%'))
    for name, body in shapes().items(): (t / f'images/SVG/{name}.svg').write_text(body)
    for f in (t / 'images/SVG/Keyboard').glob('key_*_dark.svg'): f.write_text(keyboard(f.read_text()))
    shutil.copytree(ASSETS, t / 'images', dirs_exist_ok=True)
    (t / 'splash.xml').write_text(SPLASH)
    (t / 'fonts').mkdir(exist_ok=True)
    src = Path(m.__file__).parent / 'font'
    shutil.copy(src / 'KodeMono-Bold.ttf', t / 'fonts'); shutil.copy(src / 'OFL.txt', t / 'fonts/KodeMono_OFL.txt')
    font = t / 'themes/font.xml'; s = font.read_text(); back = ''
    for h in HEADINGS:
        old = re.search(rf'<font name="{h}" filename="([^"]+)', s)[1]; back += f'\t\t<resource name="{h}" type="fontoverride" filename="{old}" scale="100"/>\n'
        s = re.sub(rf'(<font name="{h}" filename=")[^"]+', r'\g<1>KodeMono-Bold.ttf', s)
    font.write_text(re.sub(r'(<font name="caption"[^>]*size=")\d+', r'\g<1>34', s))
    for folder in languages(t):
        for f in folder.glob('*.xml'):
            if f.stem in OTHER_SCRIPTS and 'fontoverride' not in f.read_text(): edit(f, (r'(<resources>\s*?\n)', r'\1' + back))
    cpp = t.parent.parent / 'resources.cpp'
    if cpp.is_file():
        s = cpp.read_text()
        if s.count(MARK) != 1: raise SystemExit(f'{cpp}: createShape() is not the one this script knows')
        cpp.write_text(s.replace(MARK, CORNERS + MARK))


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('theme'); a.add_argument('out', nargs='?'); a.add_argument('--kernel', default='', help='Linux version to show on Home, for a recovery that always runs this kernel')
    a = a.parse_args()
    if not a.out: apply(a.theme, a.kernel)
    else:
        out = Path(a.out); t = out / 'twres'
        if t.exists(): raise SystemExit(f'{t} already exists')
        shutil.copytree(a.theme, t); apply(t, a.kernel); (out / '.theme').mkdir(exist_ok=True)
        for f in ('style.xml', 'accent.xml'): shutil.copy(t / 'themes' / f, out / '.theme')
        print('wrote', t, 'and', out / '.theme')
