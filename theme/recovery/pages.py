"""New pages and page parts of POX Recovery: Home, a bar with five tabs, solid file icons, result pages, About."""
import re
VERSION = '0.1'
MINT, CORAL, LIGHT, NAVY, CARD = '#00E599', '#FF4B3E', '#F5F7FD', '#030164', '#13117C'
# picture, name, what they do, profile
PEOPLE = (('pox_pox_project', 'POX Project', 'The project behind this recovery', 'github.com/POX-project'),
          ('pox_methylphetamine', 'methylphetamine', 'Maintainer &amp; builder', 'github.com/methylphetamine'),
          ('pox_txorav', 'txorav', 'Maintainer', 'github.com/txorav'))
FOX = (('author_yan', 'MrYacha', 196), ('author_fd', 'fordownloads', 540), ('author_jabba', 'DarthJabba9', 884))
FILE_ICONS = 'folder up module file bkp zip img txt png block link'.split()
TAP = '\t\t\t<action>\n\t\t\t\t<touch key="{}"/>\n\t\t\t\t<action function="page">{}</action>\n\t\t\t</action>\n'


def edit(f, *changes):
    s = f.read_text()
    for a, b in changes:
        s, n = re.subn(a, b, s, count=1, flags=re.S)
        if n != 1: raise SystemExit(f'{f}: nothing matches {a[:70]!r}. This OrangeFox version differs from the ones the theme knows.')
    f.write_text(s)


def image(res, x, y, centre=False, when=''):
    return f'\t\t\t<image>\n{when}\t\t\t\t<image resource="{res}"/>\n\t\t\t\t<placement x="{x}" y="{y}"{" placement=" + chr(34) + "4" + chr(34) if centre else ""}/>\n\t\t\t</image>\n'


def text(t, font, col, x, y, place=0, limit=0):
    return f'\t\t\t<text>\n\t\t\t\t<font resource="{font}" color="{col}"/>\n\t\t\t\t<placement x="{x}" y="{y}" placement="{place}"/>\n' + (f'\t\t\t\t<limit length="{limit}"/>\n' if limit else '') + f'\t\t\t\t<text>{t}</text>\n\t\t\t</text>\n'


def button(res, x, y, *actions):
    a = ''.join(f'\t\t\t\t<action function="{f}">{v}</action>\n' for f, v in actions)
    return f'\t\t\t<button>\n\t\t\t\t<highlight color="%highlight_color%"/>\n\t\t\t\t<image resource="{res}"/>\n\t\t\t\t<placement x="{x}" y="{y}"/>\n{a}\t\t\t</button>\n'


def variables(t, **k):
    edit(t / 'resources/vars.xml', (r'(\t\t<variable name="nav_panel_id")', ''.join(f'\t\t<variable name="{n}" value="{v}"/>\n' for n, v in k.items()).replace('\\', r'\\') + r'\1'))


def nav(t):
    """Five tabs. Home is the first; the others keep their numbers inside OrangeFox and move one place on."""
    f = t / 'pages/templates/base.xml'; s = f.read_text(); a = s.index('<template name="base_nav_basic">'); b = s.index('</template>', s.index('nav_menu_d', a)); p = s[a:b]
    for i in (4, 3, 2, 1): p = p.replace(f'%nav_item_{i}%', f'%nav_item_{i + 1}%').replace(f'%np_pill_x{i}%', f'%np_pill_x{i + 1}%')
    on, off = '\t\t\t\t<condition var1="nav_panel_id" var2="4"/>\n', '\t\t\t\t<condition var1="nav_panel_id" op="!=" var2="4"/>\n'
    label = lambda style, when: f'\t\t\t<text style="{style}">\n{when}\t\t\t\t<placement x="%nav_item_1%" y="%nav_text_y%" placement="4"/>\n\t\t\t\t<text>{{@pox_home=Home}}</text>\n\t\t\t</text>\n'
    home = '\n' + image('nav_pill', '%np_pill_x1%', '%np_pill_y%', when=on) + image('nav_home', '%nav_item_1%', '%nav_icon_y%', True, on) + image('nav_home_d', '%nav_item_1%', '%nav_icon_y%', True, off)
    home += label('nav_panel', on) + label('nav_panel_d', off)
    home += f'\t\t\t<button style="nav_panel_btn">\n{off}\t\t\t\t<placement x="%nav_item_1%" y="%nav_item_y%" placement="4"/>\n\t\t\t\t<action function="page">pox_home</action>\n\t\t\t</button>\n'
    i = p.index('\t\t\t<image>\n\t\t\t\t<condition var1="nav_panel_id" var2="0"/>'); s = s[:a] + p[:i] + home.lstrip('\n') + '\n' + p[i:] + s[b:]
    f.write_text(s)
    v = t / 'resources/vars.xml'; s = v.read_text()
    for i in range(1, 5): s, n = re.subn(rf'(name="nav_item_{i}" value=")\d+', rf'\g<1>{146 + 197 * (i - 1)}', s); s, k = re.subn(rf'(name="np_pill_x{i}" value=")\d+', rf'\g<1>{146 + 197 * (i - 1) - 80}', s); assert n == k == 1
    s = s.replace('name="nav_panel_id" value="0"', 'name="nav_panel_id" value="4"').replace('name="np_pill_w" value="192"', 'name="np_pill_w" value="160"').replace('name="nav_item_w" value="270"', 'name="nav_item_w" value="190"')
    v.write_text(s); variables(t, nav_item_5=934, np_pill_x5=854)
    edit(t / 'resources/images.xml', (r'(name="nav_empty" w=")200', r'\g<1>184'), (r'(name="nav_hl"[^>]* w=")200', r'\g<1>184'))
    edit(t / 'themes/font.xml', (r'(<font name="Secondary-navbar"[^>]*size=")\d+', r'\g<1>32'))
    edit(t / 'pages/main.xml', (r'(<page name="navbar">\n)', r'\1' + '\t\t\t<action>\n\t\t\t\t<condition var1="nav_panel_id" var2="4"/>\n\t\t\t\t<action function="page">pox_home</action>\n\t\t\t</action>\n'))


def home(t, kernel):
    """What the phone is doing, then the things people open a recovery for."""
    y = lambda n: f'{n}+%cutout_w%'
    variables(t, pox_y_title=y(212), pox_y_name=y(366), pox_y_sub=y(486), pox_y_strip=y(664), pox_y_val=y(692), pox_y_lab=y(752), pox_y_big=y(832), pox_y_big_t=y(858), pox_y_big_s=y(956), pox_y_big_i=y(944),
              pox_y_tile=y(1080), pox_y_tile_i=y(1164), pox_y_tile_t=y(1248), pox_y_list=y(1352))
    third = (kernel, 'Linux') if kernel else ('%tw_cpu_temp% °C', 'CPU')
    p = '\t\t<page name="pox_home">\n\t\t\t<action>\n\t\t\t\t<action function="set">nav_panel_id=4</action>\n\t\t\t</action>\n\t\t\t<template name="pox_all_files"/>\n\n\t\t\t<template name="body_nav"/>\n' + image('pox_hero', 0, 0)
    p += '\t\t\t<template name="base_nav_basic"/>\n\n' + text('POX', 'pox_hero_font', LIGHT, 56, '%pox_y_title%') + text('Recovery', 'pox_name_font', LIGHT, 60, '%pox_y_name%') + text(f'{VERSION} for %fox_compatibility_fox_device%', 'caption', '%accent%', 62, '%pox_y_sub%')
    p += image('pox_strip', 48, '%pox_y_strip%')
    for x, (v, l) in zip((212, 540, 868), (('%tw_battery_charge%', '{@pox_battery=Battery}'), ('%tw_storage_free_size%{@mbyte}', '{@pox_free=Free}'), third)):
        p += text(v, 'info', LIGHT, x, '%pox_y_val%', 5) + text(l, 'caption', '%text_secondary%', x, '%pox_y_lab%', 5)
    p += button('pox_big', 48, '%pox_y_big%', ('set', 'pox_install=1'), ('set', 'fm_type_sort=.zip;.img'), ('set', 'tw_reload_fm=1'), ('page', 'filemanagerlist'))
    p += image('pox_i_install', 152, '%pox_y_big_i%', True) + text('{@install_btn}', 'pox_name_font', NAVY, 256, '%pox_y_big_t%') + text('{@pox_install_sub=Choose a ZIP or an image}', 'body2', NAVY, 260, '%pox_y_big_s%')
    tiles = (('sideload', '{@pox_sideload=Sideload}', CORAL, (('set', 'fox_adb=0'), ('ftls', "ps -eo 'comm' | grep adbd &amp;&amp; twrp xset fox_adb=1"), ('page', 'sideload'))),
             ('terminal', '{@terminal_btn}', MINT, (('page', 'terminal'),)), ('reboot', '{@reboot_btn}', LIGHT, (('set', 'tw_back=pox_home'), ('overlay', 'reboot'))))
    for i, (n, l, _, acts) in enumerate(tiles):
        x = 48 + 336 * i; p += button('pox_tile', x, '%pox_y_tile%', *acts) + image(f'pox_i_{n}', x + 156, '%pox_y_tile_i%', True) + text(l, 'Secondary-navbar', LIGHT, x + 156, '%pox_y_tile_t%', 5)
    p += '\t\t\t<listbox style="group_list">\n\t\t\t\t<placement x="0" y="%pox_y_list%" w="%screen_w%" h="432"/>\n'
    for l, icon, page in (('{@create_backup=Create backup}', 'backup', 'backup'), ('{@mount_btn}', 'mount_list', 'mount'), ('{@settings_hdr=Settings}', 'pox_i_settings', 'settings')):
        p += f'\t\t\t\t<listitem name="{l}">\n\t\t\t\t\t<icon res="{icon}"/>\n\t\t\t\t\t<action function="page">{page}</action>\n\t\t\t\t</listitem>\n'
    p += '\t\t\t</listbox>\n\n\t\t\t<template name="gestures_basic"/>\n' + TAP.format('home', 'pox_home') + TAP.format('back', 'pox_home') + '\t\t</page>\n\n'
    edit(t / 'pages/main.xml', (r'(\t\t<page name="navbar">)', p.replace('\\', r'\\') + r'\1'))
    # "Install" shows only what can be installed. Every other tab shows all files again.
    edit(t / 'pages/templates/base.xml', (r'([ \t]*<template name="base_nav_basic">)', '\t\t<template name="pox_all_files">\n\t\t\t<action>\n\t\t\t\t<condition var1="pox_install" var2="1"/>\n\t\t\t\t<action function="set">pox_install=0</action>\n\t\t\t\t<action function="set">fm_type_sort=</action>\n\t\t\t\t<action function="set">tw_reload_fm=1</action>\n\t\t\t</action>\n\t\t</template>\n\n' + r'\1'))
    for page in ('advanced', 'wipe', 'restore'): edit(t / f'pages/{page}.xml', (rf'(<page name="{page}">\n)', r'\1\t\t\t<template name="pox_all_files"/>\n'))
    variables(t, pox_install=0)
    hint = text('ZIP + IMG', 'caption', '%accent%', 1008, '%path_text_y%', 1).replace('<text>\n', '<text>\n\t\t\t\t<condition var1="pox_install" var2="1"/>\n', 1)
    edit(t / 'pages/files.xml', (r'(<text>%tw_file_location1%</text>\s*</text>\n)', r'\1\n' + hint))
    icon = lambda n, file, col, k: f'\t\t<image name="pox_i_{n}" filename="SVG/{file}.svg" retainaspect="1" tint="{col}" scale="{k}"/>\n'
    extra = f'\t\t<image name="pox_hero" filename="Default/Other/pox_hero" retainaspect="1"/>\n\t\t<shape name="pox_strip" color="{CARD}" radius="36" w="984" h="144"/>\n\t\t<shape name="pox_big" color="{MINT}" radius="44" w="984" h="224"/>\n\t\t<shape name="pox_tile" color="{CARD}" radius="40" w="312" h="248"/>\n'
    extra += icon('install', 'Icons/archive', NAVY, 5) + icon('settings', 'Icons/build', MINT, 3.25) + icon('sideload', 'Icons/devices', CORAL, 4) + icon('terminal', 'Icons/terminal', MINT, 4) + icon('reboot', 'Icons/restart', LIGHT, 4)
    extra += f'\t\t<image name="nav_home" filename="SVG/NavPanel/home.svg" retainaspect="1" tint="{NAVY}"/>\n\t\t<image name="nav_home_d" filename="SVG/NavPanel/home_d.svg" retainaspect="1" tint="{LIGHT}"/>\n'
    extra += '\t\t<font name="pox_hero_font" filename="KodeMono-Bold.ttf" size="150"/>\n\t\t<font name="pox_name_font" filename="KodeMono-Bold.ttf" size="72"/>\n'
    edit(t / 'resources/images.xml', (r'(\t\t<shape name="nav_empty")', extra + r'\1'))


def files(t):
    """Solid icons in one colour per kind, and names in a larger, bolder font."""
    for f in (t / 'themes/style.xml', t / 'themes/styles/Dark.xml'):
        s = f.read_text()
        for n in FILE_ICONS:
            for small, k in (('', .96), ('_small', .7)):
                s, c = re.subn(rf'<image name="{n}_icon{small}" [^>]*/>', f'<image name="{n}_icon{small}" filename="SVG/Files/{n}.svg" retainaspect="1" scale="{k}"/>', s)
                if c != 1: raise SystemExit(f'{f}: no icon {n}_icon{small}')
        s = re.sub(r'(<shape name="fs_bg_big" color=")[^"]+', r'\g<1>#00000000', s); f.write_text(s)
    edit(t / 'resources/styles.xml', (r'(<style name="fileselector_b">.*?<font resource=")body2', r'\1bigfont'), (r'(<style name="fileselector_s">.*?<font resource=")body2', r'\1menu'))


def results(t):
    """Log on a card, and a badge that says at a glance how it went."""
    f = t / 'pages/templates/base.xml'; s = f.read_text()
    for name, card in (('base_done', 'pox_log'), ('action_page_console_big', 'pox_log_big')):
        a = s.index(f'<template name="{name}">'); b = s.index('</template>', a); p = s[a:b]; i = p.index('<console>'); i = p.rindex('\n', 0, i) + 1
        body = p[i:].replace('<placement x="%col1_x%" y="%console_y%" w="%console_width%"', '<placement x="80" y="%console_y%" w="920"').replace('</console>', f'\t<color foreground="%text%" background="{CARD}" scroll="{CARD}"/>\n\t\t\t</console>')
        extra = image(card, 48, '%pox_log_y%')
        if name == 'base_done': extra = image('pox_ok', 964, '%pox_badge_y%', True, '\t\t\t\t<condition var1="tw_operation_status" var2="0"/>\n') + image('pox_fail', 964, '%pox_badge_y%', True, '\t\t\t\t<condition var1="tw_operation_status" op="!=" var2="0"/>\n') + extra
        s = s[:a] + p[:i] + extra + body + s[b:]
    f.write_text(s)
    variables(t, pox_log_y='476+%cutout_w%', pox_badge_y='368+%cutout_w%', pox_log_h='%screen_min_cut%-806', pox_log_big_h='%screen_min_cut%-560')
    v = (t / 'resources/vars.xml').read_text(); v = re.sub(r'(name="console_action_height_big" value=")[^"]+', r'\g<1>%screen_min_cut%-616', v); (t / 'resources/vars.xml').write_text(v)
    edit(t / 'resources/images.xml', (r'(\t\t<shape name="nav_empty")', f'\t\t<image name="pox_ok" filename="SVG/POX/ok.svg" retainaspect="1"/>\n\t\t<image name="pox_fail" filename="SVG/POX/fail.svg" retainaspect="1"/>\n\t\t<shape name="pox_log" color="{CARD}" radius="36" w="984" h="%pox_log_h%"/>\n\t\t<shape name="pox_log_big" color="{CARD}" radius="36" w="984" h="%pox_log_big_h%"/>\n' + r'\1'))


def about(t):
    """Who makes POX Recovery, each with their GitHub profile. OrangeFox's own people stay, on a card of their own."""
    y = lambda n: f'{n}+%cutout_w%'; v, p = {}, ''
    for i, (pic, name, role, link) in enumerate(PEOPLE):
        top = 548 + 264 * i; v |= {f'pox_c{i}': y(top), f'pox_c{i}_p': y(top + 72), f'pox_c{i}_r': y(top + 146), f'pox_c{i}_l': y(top + 204)}
        p += image(pic, 72, f'%pox_c{i}_p%') + image('card', 0, f'%pox_c{i}%') + f'\t\t\t<text style="about_name">\n\t\t\t\t<placement x="300" y="%pox_c{i}_p%"/>\n\t\t\t\t<text>{name}</text>\n\t\t\t</text>\n'
        p += f'\t\t\t<text style="about_info">\n\t\t\t\t<placement x="300" y="%pox_c{i}_r%"/>\n\t\t\t\t<text>{role}</text>\n\t\t\t</text>\n' + text(link, 'caption', '%accent%', 300, f'%pox_c{i}_l%')
    v |= dict(pox_fox_c=y(1392), pox_fox_card=y(1412), pox_fox_p=y(1484), pox_fox_n=y(1696), pox_fox_b=y(1790))
    p += text('{@pox_fox_by=OrangeFox is made by}', 'caption', '%accent%', 60, '%pox_fox_c%')
    for pic, name, x in FOX: p += image(pic, x - 96, '%pox_fox_p%')
    p += image('pox_fox_card', 0, '%pox_fox_card%') + ''.join(text(name, 'pox_small', LIGHT, x, '%pox_fox_n%', 5) for _, name, x in FOX)
    f = t / 'pages/settings.xml'; s = f.read_text(); a = s.index("<!-- Yan's Card -->"); m = re.search(r'<button style="btn_about_credits">.*?</button>\n', s[a:], re.S)
    more = re.sub(r'\t*<condition var1="of_maintainer"[^>]*/>\n', '', m[0]); more = re.sub(r'<placement [^>]*>', '<placement x="752" y="%pox_fox_b%"/>', more)
    f.write_text(s[:a] + '<!-- POX -->\n' + p + '\t\t\t' + more + s[a + m.end():])
    variables(t, pox_based_y=y(350), **v)
    edit(f, (r'(<page name="about">.*?<text>POX Recovery</text>\s*</text>)', r'\1\n\n' + text('Based on OrangeFox %fox_actual_build%', 'orangefont', '%accent%', '%about_txt_x%', '%pox_based_y%').rstrip()),
         (r'(<page name="about">.*?<template name="body"/>\n)', r'\1' + image('pox_glow', 0, 0)), (r'<text>\{@version\}: %fox_actual_build%</text>', f'<text>{{@version}}: {VERSION}</text>'))
    edit(t / 'resources/vars.xml', *((rf'(name="about_txt{i}_y" value=")\d+', rf'\g<1>{n}') for i, n in ((2, 402), (3, 452), (4, 502))))
    pics = ''.join(f'\t\t<image name="{p[0]}" filename="Default/About/{p[0]}" retainaspect="1"/>\n' for p in PEOPLE)
    edit(t / 'resources/images.xml', (r'(\t\t<image name="author_fd")', pics + '\t\t<image name="pox_fox_card" filename="SVG/About/pox_fox.svg" retainaspect="1" tint="' + CARD + '"/>\n\t\t<font name="pox_small" filename="Roboto-Medium.ttf" size="38"/>\n' + r'\1'))
