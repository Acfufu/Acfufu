"""Shared terminal-card motion for the unified profile card and compact token dashboard.

Content stays visible at rest; delayed step-start entries avoid floating-point
rounding at steps(1,end)'s final boundary. Snake boot shares the route clock,
so board reset, READY/GO and the eaten counter stay synchronized each loop.
"""
import re
import xml.etree.ElementTree as E

NS = 'http://www.w3.org/2000/svg'
E.register_namespace('', NS)


def tag(n):
    return n.tag.split('}')[-1]


def node(t, **attrs):
    return E.Element('{' + NS + '}' + t, {k: str(v) for k, v in attrs.items()})


CSS = """
.card-reveal {opacity:1;animation:card-on .01s step-start backwards;animation-delay:var(--delay,0s)}
.card-bar {transform-box:fill-box;transform-origin:left center;animation:card-grow .95s ease-out backwards;animation-delay:var(--delay,0s)}
@keyframes card-on {from {opacity:0} to {opacity:1}}
/* A visible resting state avoids steps(1,end) rounding below the final step. */
.ok, .rv {opacity:1;animation-fill-mode:backwards;animation-timing-function:step-start}
@keyframes on {from {opacity:0} to {opacity:1}}
@keyframes card-grow {from {transform:scaleX(0)}}
@media(prefers-reduced-motion:reduce){.card-reveal{opacity:1;animation:none!important}.card-bar{animation:none!important}}
"""


def wrap(root, el, delay, cls='card-reveal'):
    """Delay a layer without replacing its existing sprite or snake animation."""
    i = list(root).index(el)
    root.remove(el)
    g = node('g', **{'class': cls, 'style': f'--delay:{delay * 2.2:.2f}s'})
    g.append(el)
    root.insert(i, g)


def _heatmap_cells(root):
    """Locate 10x10 heatmap cells dynamically regardless of vertical band offset."""
    return [
        e for e in root
        if tag(e) == 'rect'
        and float(e.get('width', 0)) == 10
        and float(e.get('height', 0)) == 10
        and 120 <= float(e.get('y', 0)) <= 340
    ]


def arcade_boot(root, theme):
    """Reserve 3.4 seconds of every snake loop for board fill and READY/GO.

    Shift original fill/stroke events and counter timing together. Leave the
    route and its occupancy rules intact, including tail-escape effects.
    """
    boot = 3.4
    base_color = '#161b22' if theme == 'dark' else '#ebedf0'
    head_color = '#c9e4ff' if theme == 'dark' else '#54aeff'
    cells = _heatmap_cells(root)
    if not cells:
        return
    xs = sorted({float(e.get('x')) for e in cells})
    ys = sorted({float(e.get('y')) for e in cells})
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    orig = '\n'.join((e.text or '' for e in root if tag(e) == 'style'))
    match = re.search(r'animation:\s*km\d+_\d+\s+([\d.]+)s', orig)
    if not match:
        return
    dur = float(match[1])
    total = dur + boot
    offset = boot / total * 100
    rules = []
    seed = None
    for style in [e for e in root if tag(e) == 'style']:

        def remap(m):
            nonlocal seed
            name, body = (m.group(1), m.group(2))
            if not re.fullmatch(r'[ks]m\d+_\d+|r\d+', name):
                return m.group(0)
            if name.startswith('km') and re.search(
                r'(?:^|\s)0(?:\.0+)?%\s*\{\s*fill:\s*' + re.escape(head_color), body
            ):
                seed = name[1:]
            body = re.sub(
                r'([\d.]+)%',
                lambda n: f'{offset + float(n[1]) * dur / total:.4f}%',
                body,
            )
            if name.startswith('km'):
                cls = name[1:]
                el = next((c for c in cells if c.get('class') == cls), None)
                if el is not None:
                    sweep = (0.75 + (float(el.get('x')) - xmin) / max(xmax - xmin, 1) * 1.3) / total * 100
                    body = f"0%{{fill:{base_color}}} {sweep:.4f}%{{fill:{el.get('fill')}}} " + body
            elif name.startswith('r'):
                body = '0%{opacity:0} ' + body
            else:
                body = '0%{stroke:transparent} ' + body
            return '@keyframes ' + name + '{' + body + '}'

        style.text = re.sub(
            r'@keyframes\s+(\w+)\s*\{((?:[^{}]|\{[^{}]*\})*)\}',
            remap,
            style.text or '',
        )
        style.text = re.sub(
            r'((?:km\d+_\d+|sm\d+_\d+|r\d+)\s+)' + re.escape(f'{dur:.1f}s'),
            lambda m: m[1] + f'{total:.3f}s',
            style.text,
        )

    for e in cells:
        cls = e.get('class', '')
        if cls.startswith('h'):
            col = xs.index(float(e.get('x')))
            sweep = (0.75 + col / max(len(xs) - 1, 1) * 1.3) / total * 100
            key = f"boot{col}_{int(float(e.get('y')))}"
            rules.append(
                f"@keyframes {key}{{0%,{sweep:.4f}%{{fill:{base_color}}}"
                f"{sweep + 0.01:.4f}%,100%{{fill:{e.get('fill')}}}}}"
            )
            e.set('style', f'animation:{key} {total:.3f}s steps(1,end) infinite')

    if seed:
        e = next((c for c in cells if c.get('class') == seed))
        indicator = node('rect', x=e.get('x'), y=e.get('y'), width=10, height=10, rx=2, fill=head_color)
        indicator.set('class', 'arcade-seed')
        root.append(indicator)
        points = [(0, 0), (2.15, 1), (2.38, 0), (2.6, 1), (2.83, 0), (3.05, 1), (boot, 0), (total, 0)]
        rules.append(
            '@keyframes arcade-seed{' + ' '.join(f'{t / total * 100:.4f}%{{opacity:{v}}}' for t, v in points) + '}'
        )
        rules.append(f'.arcade-seed{{opacity:0;animation:arcade-seed {total:.3f}s steps(1,end) infinite}}')

    mid_y = (ymin + ymax + 10) / 2 + 4
    ready = node(
        'text',
        x=(xmin + xmax + 10) / 2,
        y=f'{mid_y:.1f}',
        **{
            'text-anchor': 'middle',
            'font-family': 'monospace',
            'font-size': 12,
            'font-weight': 700,
            'fill': head_color,
            'class': 'arcade-ready',
            'stroke': '#0a0e14' if theme == 'dark' else '#ffffff',
            'stroke-width': 4,
            'paint-order': 'stroke',
        },
    )
    ready.text = 'READY'
    root.append(ready)
    rules.append(
        f'@keyframes arcade-ready{{0%,{2.12 / total * 100:.4f}%{{opacity:0}}'
        f'{2.13 / total * 100:.4f}%,{3.15 / total * 100:.4f}%{{opacity:1}}'
        f'{3.16 / total * 100:.4f}%,100%{{opacity:0}}}}'
    )
    rules.append(f'.arcade-ready{{opacity:0;animation:arcade-ready {total:.3f}s steps(1,end) infinite}}')

    go = node('text', **dict(ready.attrib))
    go.set('class', 'arcade-go')
    go.text = 'GO'
    root.append(go)
    rules.append(
        f'@keyframes arcade-go{{0%,{3.15 / total * 100:.4f}%{{opacity:0}}'
        f'{3.16 / total * 100:.4f}%,{boot / total * 100:.4f}%{{opacity:1}}'
        f'{boot / total * 100 + 0.01:.4f}%,100%{{opacity:0}}}}'
    )
    rules.append(f'.arcade-go{{opacity:0;animation:arcade-go {total:.3f}s steps(1,end) infinite}}')

    counter = next((e for e in root if tag(e) == 'text' and re.fullmatch(r'r\d+', e.get('class', ''))), None)
    if counter is not None:
        zero = node(
            'text',
            x=counter.get('x'),
            y=counter.get('y'),
            fill=counter.get('fill'),
            **{
                'font-size': counter.get('font-size', '11'),
                'font-weight': counter.get('font-weight', '600'),
                'font-family': counter.get('font-family', 'monospace'),
                'class': 'arcade-zero',
            },
        )
        zero.text = '0/' + ''.join(counter.itertext()).split('/')[-1]
        root.append(zero)
        rules.append(f'@keyframes arcade-zero{{0%{{opacity:1}}{offset:.4f}%,100%{{opacity:0}}}}')
        rules.append(f'.arcade-zero{{animation:arcade-zero {total:.3f}s steps(1,end) infinite}}')

    rules.append(
        '@media(prefers-reduced-motion:reduce){.arcade-seed,.arcade-ready,.arcade-go,.arcade-zero{display:none}rect{animation:none!important}}'
    )
    style = node('style')
    style.text = '\n'.join(rules)
    root.append(style)


def animate_card(svg, kind, theme):
    """Add paced card motion while preserving content and canvas dimensions."""
    root = E.fromstring(svg)
    labels = {''.join(e.itertext()): float(e.get('y', 0)) for e in root if tag(e) == 'text'}
    tool_y = labels.get('BY TOOL', labels.get('按工具', 334))
    model_y = labels.get('TOP MODELS', labels.get('模型榜', 397))
    foot_y = float(root.get('viewBox').split()[-1]) - 42
    hm_cells = _heatmap_cells(root) if kind == 'token' else []
    hm_ymin = min((float(e.get('y', 0)) for e in hm_cells), default=190)
    hm_ymax = max((float(e.get('y', 0)) for e in hm_cells), default=280)
    hm_xmin = min((float(e.get('x', 0)) for e in hm_cells), default=200)
    hm_span = max(max((float(e.get('x', 0)) for e in hm_cells), default=700) - hm_xmin, 1)

    if kind == 'token':
        arcade_boot(root, theme)
    if kind == 'profile':
        for e in root.iter():
            if e.get('style') and 'animation-delay:' in e.get('style'):
                e.set(
                    'style',
                    re.sub(
                        r'animation-delay:([\d.]+)s',
                        lambda m: f'animation-delay:{float(m[1]) * 2.2:.3f}s',
                        e.get('style'),
                    ),
                )
        for e in root:
            if tag(e) == 'style':
                e.text = (e.text or '').replace('growx .45s', 'growx .95s')

    for el in list(root):
        t = tag(el)
        if kind == 'profile':
            if t == 'text' and 40 < float(el.get('y', 0)) < 194:
                wrap(root, el, 0.10 + (float(el.get('y')) - 62) / 140 * 0.45)
            elif t == 'g' and 'translate(20,' in el.get('transform', ''):
                wrap(root, el, 0.05)
        elif kind == 'token' and t not in ('style', 'defs', 'clipPath'):
            children = list(el.iter())
            ys = [
                float(n.get('y', n.get('cy', n.get('y1', '0'))))
                for n in children
                if tag(n) not in ('clipPath', 'title')
            ]
            y = max(ys, default=0)
            x = float(el.get('x', el.get('cx', '36')))
            if y <= 38:
                continue
            if y < 148:
                delay = 0.10
            elif y < tool_y - 16:
                delay = 0.30
            elif y < model_y - 14:
                delay = 0.55
            elif y < foot_y:
                delay = 0.75
            else:
                delay = 1.00
            cls = 'card-reveal'
            if t == 'rect' and float(el.get('width', 0)) == 10 and hm_ymin <= y <= hm_ymax:
                delay = 0.16 + max(0, x - hm_xmin) / hm_span * 0.24
            elif t == 'g' and any((tag(n) == 'rect' and float(n.get('height', 0)) == 10 for n in el)):
                cls = 'card-bar'
            wrap(root, el, delay, cls)

    style = node('style')
    style.text = CSS
    root.append(style)
    return E.tostring(root, encoding='unicode') + '\n'
