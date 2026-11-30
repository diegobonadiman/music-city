"""MUSIC CITY - kit completo (13 gêneros + Outros), isométrica 2:1, contorno, pastel, quadras a 55%.
Rode (da raiz): python tools/gen_music_city.py [caminho/AAAA.json] -> art/svg-kit/ (svg/<id>/, manifest.json, preview.html)
As chaves de ESTILOS são os ids do 2026.json; os alturas/pódio vêm dos minutos reais."""
import json, os, random, math, unicodedata, html, sys

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(RAIZ, 'art', 'svg-kit')
A, Q, GAP = 60, 108, 0.55
LN = '#3d4748'; DARK = '#8397a2'
STK = f'stroke="{LN}" stroke-width="1.2" stroke-linejoin="round"'
THIN = f'stroke="{LN}" stroke-width=".6" stroke-linejoin="round"'

def shade(c, k):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(min(255, int(v * k)) for v in (r, g, b))
def pts(p): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)
def poly(p, fill, o='', s=''): return f'<polygon points="{pts(p)}" fill="{fill}" {s} {o}/>'
def Lp(u, v, a=A): return (a * u, a / 2 + a / 2 * u + v)
def Rp(u, v, a=A): return (a + a * u, a - a / 2 * u + v)
def pt(s, u, v, a=A): return (Lp if s == 'L' else Rp)(u, v, a)
def face(s, u0, u1, v0, v1, fill, o='', a=A, st=''):
    return poly([pt(s, u0, v0, a), pt(s, u1, v0, a), pt(s, u1, v1, a), pt(s, u0, v1, a)], fill, o, st)
def fc(h, c, a=A): return face('L', 0, 1, 0, h, c, '', a, STK) + face('R', 0, 1, 0, h, shade(c, .86), '', a, STK)
def sd(s, l, r): return l if s == 'L' else r
def svg(inner, x, y, w, h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}" width="{w:.0f}" height="{h:.0f}" overflow="visible">{inner}</svg>'
def lit_(s, S): return sd(s, S['lit'], shade(S['lit'], .86))
def glass_(s, S): return sd(s, S['glass'], shade(S['glass'], .88))
def arco(s, u0, u1, vt, vb, fill, a=A, ogiva=False):
    um, ru, rv = (u0 + u1) / 2, (u1 - u0) / 2, min(12 if ogiva else 9, (vb - vt) / 2)
    if ogiva:  # arco gótico (pontiagudo)
        fs = [k / 6 for k in range(7)]
        P = ([pt(s, u0, vb, a)] + [pt(s, u0 + ru * f, vt + rv * (1 - f ** .6), a) for f in fs] +
             [pt(s, u1 - ru * f, vt + rv * (1 - f ** .6), a) for f in reversed(fs)] + [pt(s, u1, vb, a)])
    else:
        P = [pt(s, u0, vb, a)] + [pt(s, um - ru * math.cos(math.pi * k / 10), vt + rv - rv * math.sin(math.pi * k / 10), a) for k in range(11)] + [pt(s, u1, vb, a)]
    return poly(P, fill, '', THIN)

# ================= CORPOS (altura h variável) =================
def b_corrugado(h, seed, c, S):
    o = fc(h, c)
    for s in 'LR':
        for i in range(1, 16): o += face(s, i / 16, i / 16 + .02, 0, h, sd(s, shade(c, .93), shade(c, .8)))
        for u in (.2, .62): o += face(s, u, u + .08, h * .2, h * .8, sd(s, S['acc'], shade(S['acc'], .88)), '', A, THIN)
    return o
def b_fita(h, seed, c, S):
    o = fc(h, c)
    for s in 'LR':
        o += face(s, .06, .94, h * .28, h * .72, DARK, '', A, THIN)
        for i in range(8):
            if (i * 7 + seed * 3 + (s == 'R') * 5) % 4:
                o += face(s, .068 + i * .11, .162 + i * .11, h * .32, h * .68, glass_(s, S))
    return o
def b_concreto(h, seed, c, S):
    o = fc(h, c)
    for s in 'LR':
        j = sd(s, shade(c, .84), shade(c, .72))
        o += face(s, 0, 1, h * .5 - .5, h * .5 + .5, j)
        for i in range(1, 4): o += face(s, i / 4 - .004, i / 4 + .004, 0, h, j)
        k = (seed + (s == 'R')) % 3
        o += face(s, .1 + .2 * k, .18 + .2 * k, h * .1, h * .9, '#000', 'opacity=".07"')
    return o + face('L', .55, .6, h * .15, h * .85, S['acc'], '', A, THIN)
def b_grade(h, seed, c, S):
    o = fc(h, c); rows = max(1, round(h / 24)); rh = h / rows
    for s in 'LR':
        for r in range(rows):
            for k in range(3):
                lit = (r * 5 + k * 3 + seed + (s == 'R')) % 3 == 0
                o += face(s, .1 + k * .3, .3 + k * .3, r * rh + rh * .2, r * rh + rh * .8, lit_(s, S) if lit else DARK, '', A, THIN)
    return o
def b_tijolo(h, seed, c, S):
    o = fc(h, c); rows = max(1, round(h / 24)); rh = h / rows
    for s in 'LR':
        for v in range(3, int(h), 4): o += face(s, 0, 1, v, v + .5, sd(s, shade(c, .86), shade(c, .74)))
        for r in range(rows):
            for u0, u1 in ((.16, .38), (.62, .84)):
                lit = (r * 3 + int(u0 * 10) + seed + (s == 'R')) % 3 == 0
                o += face(s, u0, u1, r * rh + rh * .22, r * rh + rh * .78, lit_(s, S) if lit else DARK, '', A, THIN)
    return o
def b_colunas(h, seed, c, S):
    o = fc(h, c)
    for s in 'LR':
        for u0, u1 in ((.12, .41), (.59, .88)):
            lit = (seed + int(u0 * 10) + (s == 'R')) % 3 == 0
            o += face(s, u0, u1, h * .14, h * .86, lit_(s, S) if lit else DARK, '', A, THIN)
        for u0 in (0, .47, .94): o += face(s, u0, u0 + .06, 0, h, sd(s, shade(c, 1.07), shade(c, .93)), '', A, THIN)
    return o
def b_cobogo(h, seed, c, S):
    o = fc(h, c); rows = max(2, round(h / 8)); rh = h * .76 / rows
    for s in 'LR':
        o += face(s, .08, .92, h * .12, h * .88, shade(c, .9 if s == 'L' else .8), '', A, THIN)
        for r in range(rows):
            for k in range(6):
                u = .08 + k * .14
                f = sd(s, shade(c, .7), shade(c, .6)) if (r + k + seed) % 5 else lit_(s, S)
                o += face(s, u + .025, u + .115, h * .12 + r * rh + rh * .18, h * .12 + r * rh + rh * .82, f)
    return o
def b_vidro(h, seed, c, S):
    o = fc(h, c); rows = max(1, round(h / 20))
    for s in 'LR':
        o += face(s, .05, .95, h * .08, h * .92, glass_(s, S), '', A, THIN)
        for k in range(1, 4): o += face(s, .05 + k * .225 - .006, .05 + k * .225 + .006, h * .08, h * .92, shade(c, .7))
        for r in range(1, rows):
            y = h * .08 + r * (h * .84 / rows); o += face(s, .05, .95, y - .4, y + .4, shade(c, .7))
        o += poly([pt(s, .12, h * .1), pt(s, .3, h * .1), pt(s, .24, h * .9), pt(s, .06, h * .9)], '#fff', 'opacity=".3"')
    return o
def b_madeira(h, seed, c, S):
    o = fc(h, c); rows = max(1, round(h / 24)); rh = h / rows
    for s in 'LR':
        for v in range(2, int(h), 3): o += face(s, 0, 1, v, v + .45, sd(s, shade(c, .88), shade(c, .76)))
        for r in range(rows):
            for u0, u1 in ((.18, .4), (.6, .82)):
                lit = (r * 3 + int(u0 * 10) + seed + (s == 'R')) % 3 == 0
                o += face(s, u0 - .02, u1 + .02, r * rh + rh * .18, r * rh + rh * .82, sd(s, '#f6f2ea', '#e2dccf'), '', A, THIN)
                o += face(s, u0, u1, r * rh + rh * .24, r * rh + rh * .76, lit_(s, S) if lit else DARK, '', A, THIN)
    return o
def _janelas_arco(h, seed, c, S, ogiva):
    o = fc(h, c); rows = max(1, round(h / 24)); rh = h / rows
    for s in 'LR':
        for u0 in (0, .47, .94): o += face(s, u0, u0 + .06, 0, h, sd(s, shade(c, 1.07), shade(c, .93)), '', A, THIN)
        for r in range(rows):
            for u0, u1 in ((.14, .4), (.6, .86)):
                lit = (r * 3 + int(u0 * 10) + seed + (s == 'R')) % 3 == 0
                o += arco(s, u0, u1, r * rh + rh * .12, r * rh + rh * .9, lit_(s, S) if lit else DARK, A, ogiva)
    return o
def b_gotico(h, seed, c, S): return _janelas_arco(h, seed, c, S, True)
def b_arqueada(h, seed, c, S): return _janelas_arco(h, seed, c, S, False)
BODY = dict(corrugado=b_corrugado, fita=b_fita, concreto=b_concreto, grade=b_grade, tijolo=b_tijolo,
            colunas=b_colunas, cobogo=b_cobogo, vidro=b_vidro, madeira=b_madeira, gotico=b_gotico, arqueada=b_arqueada)

# ================= CABEÇA / PÉ / TOPOS =================
def laje(h, c, topc=None, a=68):  # laje/beiral que avança além da fachada
    o = fc(h, c, a)
    if topc: o += poly([(a, 0), (2 * a, a / 2), (a, a), (0, a / 2)], topc, '', STK)
    return f'<g transform="translate({60 - a},{30 - a / 2})">{o}</g>'
def cabeca(S, acc=False):
    c = S['pod']
    if S.get('beiral'): return laje(8, S['beiral'], shade(S['beiral'], 1.12))
    o = fc(8, shade(c, .97)) + face('L', 0, 1, 0, 1.5, '#f4efe2') + face('R', 0, 1, 0, 1.5, '#e2dccd')
    if acc: o += face('L', 0, 1, 3, 4.5, S['acc']) + face('R', 0, 1, 3, 4.5, shade(S['acc'], .88))
    return o
def pe(S):
    return fc(6, shade(S['pod'], .92)) + face('L', 0, 1, 0, 6, '#000', 'opacity=".12"') + face('R', 0, 1, 0, 6, '#000', 'opacity=".12"')
TOP = [(60, 0), (120, 30), (60, 60), (0, 30)]
def tb(S): return fc(6, shade(S['pod'], .97)) + poly(TOP, S['teto'], '', STK)
def cc(S, i): return S['corpos'][i % len(S['corpos'])][1]
def box(cx, cy, a, h, l, r, t):
    return (poly([(cx - a, cy), (cx, cy + a / 2), (cx, cy + a / 2 - h), (cx - a, cy - h)], l, '', STK) +
            poly([(cx, cy + a / 2), (cx + a, cy), (cx + a, cy - h), (cx, cy + a / 2 - h)], r, '', STK) +
            poly([(cx, cy - a / 2 - h), (cx + a, cy - h), (cx, cy + a / 2 - h), (cx - a, cy - h)], t, '', STK))
def mast(x, y0, y1, S):
    return poly([(x - 1, y0), (x + 1, y0), (x + 1, y1), (x - 1, y1)], '#a8b0b6', '', THIN) + f'<circle cx="{x}" cy="{y1 - 1}" r="2.8" fill="{S["acc"]}" {THIN}/>'
def spike(x, y, L, c, w=7):
    return poly([(x - w, y), (x, y + w / 2), (x, y - L)], c, '', STK) + poly([(x, y + w / 2), (x + w, y), (x, y - L)], shade(c, .86), '', STK)
def t_coroa(S):
    o = tb(S); c = cc(S, 0)
    for x, y, L in [(60, 14, 26), (34, 30, 40), (86, 30, 40), (60, 30, 64), (60, 46, 30)]: o += spike(x, y, L, c)
    return o
def t_antena(S):
    c = cc(S, 1)
    return tb(S) + box(60, 34, 34, 14, c, shade(c, .86), S['teto']) + box(60, 20, 28, 6, S['acc'], shade(S['acc'], .88), S['teto']) + mast(60, 14, -52, S)
def t_gable(S):
    c, w = S['acc'], shade(cc(S, 0), .9); o = tb(S)
    o += poly([(60, 60), (120, 30), (90, 23)], w, '', STK) + poly([(0, 30), (60, 60), (90, 23), (30, -7)], c, '', STK)
    for t in (.25, .5, .75):
        a = (0 + 30 * t, 30 - 37 * t); b = (60 + 30 * t, 60 - 37 * t)
        o += f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{shade(c, .78)}" stroke-width=".8"/>'
    return o + box(34, 14, 10, 14, shade(w, 1.05), shade(w, .88), shade(w, 1.1))
def t_cupula(S):
    c = cc(S, 0)
    o = tb(S) + f'<path d="M20,30 A40,20 0 0 0 100,30 L100,12 C100,-30 20,-30 20,12 Z" fill="{c}" {STK}/>'
    o += f'<path d="M20,12 A40,20 0 0 0 100,12" fill="none" stroke="{LN}" stroke-width=".8"/>'
    return o + f'<path d="M60,-16 L60,-32" stroke="{LN}" stroke-width="1.2"/><circle cx="60" cy="-33" r="3" fill="{S["acc"]}" {THIN}/>'
def t_caixa(S):
    c = cc(S, 2)
    o = tb(S) + f'<path d="M38,28 L38,-4 A22,11 0 0 0 82,-4 L82,28 A22,11 0 0 1 38,28 Z" fill="{c}" {STK}/>'
    o += f'<path d="M38,10 A22,11 0 0 0 82,10" fill="none" stroke="{S["acc"]}" stroke-width="3"/>'
    return o + f'<ellipse cx="60" cy="-4" rx="22" ry="11" fill="{shade(c, 1.06)}" {STK}/>'
def t_escal(S):
    c = cc(S, 1)
    return (tb(S) + box(60, 30, 46, 16, c, shade(c, .86), S['teto']) + box(60, 14, 30, 12, shade(c, .96), shade(c, .82), S['teto']) + mast(60, 2, -36, S))
def t_palmeira(S):
    o = tb(S) + poly([(58, 26), (63, 26), (66, -26), (62, -26)], '#d9bfa0', '', THIN)
    for a, k in ((-25, 0), (25, 1), (75, 0), (140, 1), (195, 0), (245, 1)):
        o += f'<g transform="translate(64,-26) rotate({a})"><ellipse cx="15" cy="0" rx="16" ry="4.5" fill="{"#a8d8b0" if k else "#8fc9a0"}" {STK}/></g>'
    return o
def t_radome(S):
    c = cc(S, 0)
    o = tb(S) + box(60, 30, 20, 8, c, shade(c, .86), S['teto'])
    o += f'<circle cx="60" cy="2" r="22" fill="{S["glass"]}" {STK}/><ellipse cx="52" cy="-6" rx="8" ry="5" fill="#fff" opacity=".55"/>'
    return o + mast(60, -20, -50, S)
def t_chamine(S):
    c = cc(S, 0); k = shade(c, .95)
    o = tb(S) + box(36, 36, 22, 10, c, shade(c, .86), S['teto'])
    o += f'<path d="M58,26 L58,-40 A10,5 0 0 0 78,-40 L78,26 A10,5 0 0 1 58,26 Z" fill="{k}" {STK}/><ellipse cx="68" cy="-40" rx="10" ry="5" fill="{shade(c, .7)}" {STK}/>'
    o += f'<path d="M58,-30 A10,5 0 0 0 78,-30 L78,-24 A10,5 0 0 1 58,-24 Z" fill="{S["acc"]}"/>'
    return o + f'<circle cx="72" cy="-52" r="7" fill="#ece9f0" {STK}/><circle cx="82" cy="-63" r="9" fill="#f3f1f6" {STK}/>'
def t_pagoda(S):
    w, c = cc(S, 0), S['acc']; o = tb(S)
    for cy, ab, hb, ar in ((30, 34, 10, 50), (15, 24, 8, 38), (2, 14, 7, 26)):
        o += box(60, cy, ab, hb, w, shade(w, .86), S['teto']) + box(60, cy - hb, ar, 5, c, shade(c, .86), shade(c, 1.08))
    return o + mast(60, -10, -46, S)
def t_bulbo(S):
    c = cc(S, 0)
    o = tb(S) + box(60, 30, 36, 10, shade(c, 1.03), shade(c, .88), S['teto'])
    o += f'<path d="M36,20 C36,2 56,6 60,-34 C64,6 84,2 84,20 Z" fill="{S["acc"]}" {STK}/>'
    return o + f'<circle cx="60" cy="-36" r="2.6" fill="{S["teto"]}" {THIN}/>'
def t_mansarda(S):
    r = cc(S, 2); o = tb(S)
    o += poly([(0, 30), (60, 60), (60, 34), (24, 16)], r, '', STK) + poly([(60, 60), (120, 30), (96, 16), (60, 34)], shade(r, .86), '', STK)
    o += poly([(60, -2), (96, 16), (60, 34), (24, 16)], shade(r, 1.1), '', STK)
    lerp = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for (o0, o1, i0, i1) in (((0, 30), (60, 60), (24, 16), (60, 34)), ((60, 60), (120, 30), (60, 34), (96, 16))):
        for s0, s1 in ((.15, .32), (.62, .79)):
            q = [lerp(lerp(o0, o1, s0), lerp(i0, i1, s0), .3), lerp(lerp(o0, o1, s1), lerp(i0, i1, s1), .3),
                 lerp(lerp(o0, o1, s1), lerp(i0, i1, s1), .7), lerp(lerp(o0, o1, s0), lerp(i0, i1, s0), .7)]
            o += poly(q, S['lit'], '', THIN)
    return o + box(86, 16, 8, 14, shade(r, 1.05), shade(r, .85), shade(r, 1.15))
def t_plano(S):
    c = cc(S, 0)
    o = laje(6, shade(S['pod'], .97), S['teto']) + box(70, 28, 22, 12, c, shade(c, .86), S['teto']) + box(40, 34, 14, 5, '#e4f0f1', '#c5d9dd', '#f4fafb')
    return o + mast(44, 22, -22, S)
TOPOS = dict(coroa=t_coroa, antena=t_antena, gable=t_gable, cupula=t_cupula, caixa=t_caixa, escalonado=t_escal,
             palmeira=t_palmeira, radome=t_radome, chamine=t_chamine, pagoda=t_pagoda, bulbo=t_bulbo, mansarda=t_mansarda, plano=t_plano)

# ================= PÓDIO ("Outros" - altura hp variável) =================
def podio(S, hp=34):
    a, c, h = 72, S['pod'], hp
    o = fc(h, c, a) + poly([(72, 0), (144, 36), (72, 72), (0, 36)], shade(c, 1.05), '', STK)
    k = S['podio']
    if k == 'docas':
        for u0, u1 in ((.12, .38), (.58, .84)):
            o += face('L', u0, u1, h * .35, h, DARK, '', a, THIN) + face('L', u0, u1, h * .28, h * .36, S['acc'], '', a, THIN)
        o += face('R', .2, .8, h * .35, h, '#9fb0b8', '', a, THIN)
        for i in range(1, 4): o += face('R', .2, .8, h * .35 + i * h * .16, h * .35 + i * h * .16 + .7, '#7d909a', '', a)
    elif k == 'vitrine':
        for s, (u0, u1) in (('L', (.06, .94)), ('R', (.1, .9))):
            o += face(s, u0, u1, h * .4, h - 1, glass_(s, S), '', a, THIN)
            for m in range(1, 5): o += face(s, u0 + m * (u1 - u0) / 5 - .004, u0 + m * (u1 - u0) / 5 + .004, h * .4, h - 1, shade(c, .7))
            o += face(s, u0 - .02, u1 + .02, h * .2, h * .4, sd(s, S['acc'], shade(S['acc'], .88)), '', a, THIN)
            for m in range(0, 12, 2):
                w = (u1 - u0 + .04) / 12; o += face(s, u0 - .02 + m * w, u0 - .02 + (m + 1) * w, h * .2, h * .4, '#fff', 'opacity=".5"', a)
    elif k in ('arcadas', 'ogivas'):
        og = k == 'ogivas'
        for u0 in (.1, .4, .7): o += arco('L', u0, u0 + .2, h * .22, h, DARK, a, og)
        for u0 in (.15, .55): o += arco('R', u0, u0 + .3, h * .22, h, DARK, a, og)
    elif k == 'pilotis':
        for s in 'LR':
            o += face(s, .03, .97, h * .22, h - 1, DARK, '', a, THIN)
            for u0 in (.1, .36, .62, .88): o += face(s, u0, u0 + .05, h * .18, h, sd(s, shade(c, 1.04), shade(c, .9)), '', a, THIN)
    return o

# ================= MONTAGEM =================
def building_inner(S, alturas, seed=1, hp=34):
    r = random.Random(seed); g = [f'<g>{podio(S, hp)}</g>']; cur = 36; last = None
    def place(inner, h):
        nonlocal cur
        g.append(f'<g transform="translate(12,{cur - 30 - h})">{inner}</g>'); cur -= h
    for h in alturas:
        idx = last
        while idx == last: idx = r.choices(range(len(S['corpos'])), [3, 3, 2, 2][:len(S['corpos'])])[0]
        last = idx; nome, cor = S['corpos'][idx]
        place(pe(S), 6); place(BODY[nome](h, r.randint(0, 9), cor, S), h); place(cabeca(S, r.random() < .35), 8)
    ty = cur - 36
    g.append(f'<g transform="translate(12,{ty})">{TOPOS[S["topo"]](S)}</g>')
    return ''.join(g), ty - 70

def dia(cx, cy, hw): return [(cx, cy - hw / 2), (cx + hw, cy), (cx, cy + hw / 2), (cx - hw, cy)]
VERDES = [('#a6c9b3', '#c6dfc2'), ('#b9d3a8', '#d3e6c0'), ('#9fc4b0', '#bcdcc6'), ('#c0d9a6', '#dbeabf')]
def tree(x, y, k=1, cor=VERDES[0], r=None):
    ex = ''
    if r and r.random() < .55:  # copa com "gomo" extra, só em algumas árvores
        ex = f'<circle cx="{x + r.choice((-1, 1)) * 6 * k:.1f}" cy="{y - 21 * k:.1f}" r="{6.5 * k:.1f}" fill="{cor[0]}" {STK}/>'
    return (poly([(x - 1.6 * k, y), (x + 1.6 * k, y), (x + 1.6 * k, y - 9 * k), (x - 1.6 * k, y - 9 * k)], '#cdb9a0', '', THIN) + ex +
            f'<circle cx="{x:.1f}" cy="{y - 17 * k:.1f}" r="{10 * k:.1f}" fill="{cor[0]}" {STK}/><circle cx="{x - 3 * k:.1f}" cy="{y - 20 * k:.1f}" r="{5 * k:.1f}" fill="{cor[1]}"/>')
def slab():
    return (poly([(0, 54), (108, 108), (108, 113), (0, 59)], '#cdc6b8', '', STK) + poly([(108, 108), (216, 54), (216, 59), (108, 113)], '#b6af9f', '', STK) +
            poly(dia(108, 54, 108), '#e8e3d6', '', STK) + poly(dia(108, 54, 92), '#d4dcb3', '', THIN))
def quadra_inner(S=None, alturas=None, seed=1, hp=34):
    rr = random.Random(seed * 31 + 7)  # árvores: tamanho (±25%), posição (±4px), tom de verde e copa variam por quadra
    T = lambda x, y, k: tree(x + rr.uniform(-4, 4), y + rr.uniform(-3, 3), k * rr.uniform(.75, 1.3), rr.choice(VERDES), rr)
    o = slab() + T(24, 60, 1) + T(192, 60, .95); ymin = 0
    if alturas:
        g, y0 = building_inner(S, alturas, seed, hp)
        o += f'<g transform="translate(36,{18 - hp})">{g}</g>'; ymin = y0 + 18 - hp
    else: o += T(70, 44, 1.1) + T(150, 40, 1) + T(108, 70, 1.2)
    return o + T(108, 100, 1), min(ymin, -2)

def cidade(dados, n=4, m=4, gap=GAP, rotulos=True):
    g = Q * gap; s = Q + g
    scr = lambda u, v: (u - v, (u + v) / 2)
    lo, hu, hv = -(Q / 2 + g / 2), (n - 1) * s + Q / 2 + g / 2, (m - 1) * s + Q / 2 + g / 2
    gnd = [scr(lo, lo), scr(hu, lo), scr(hu, hv), scr(lo, hv)]
    o = poly(gnd, '#b3aebd', '', STK)
    ln = 'stroke="#f1ecdf" stroke-width="2" stroke-dasharray="10 9" stroke-linecap="round"'
    for k in range(n - 1):
        a, b = scr((k + .5) * s, lo), scr((k + .5) * s, hv); o += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" {ln}/>'
    for k in range(m - 1):
        a, b = scr(lo, (k + .5) * s), scr(hu, (k + .5) * s); o += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" {ln}/>'
    todas = [(i, j) for i in range(n) for j in range(m)]
    praças = {(0, m - 1), (n - 1, 0)}  # cantos laterais viram praça
    livres = sorted([c for c in todas if c not in praças], key=lambda t: (t[0] + t[1], t[0]))  # de trás p/ frente
    mapa = {c: d for c, d in zip(livres, sorted(dados, key=lambda d: -d['altura_total']))}  # mais altos ao fundo
    ymin, rot = gnd[0][1], []
    for i, j in sorted(todas, key=lambda t: (t[0] + t[1], t[0])):
        d = mapa.get((i, j))
        inner, qy = quadra_inner(ESTILOS[d['id']], d['alturas'], d['seed'], d['hp']) if d else quadra_inner(seed=i * 7 + j + 3)
        cx, cy = scr(i * s, j * s)
        o += f'<g transform="translate({cx - 108:.1f},{cy - 54:.1f})">{inner}</g>'; ymin = min(ymin, cy - 54 + qy)
        if d and rotulos: rot.append((cx, cy - 54 + qy - 6, d['nome']))  # rótulo flutua acima do topo de cada torre
    for x, y, t in rot:
        base = f'x="{x:.1f}" y="{y:.1f}" font-size="10" font-family="system-ui,sans-serif" text-anchor="middle"'
        o += f'<text {base} fill="none" stroke="#f4efe3" stroke-width="3" stroke-linejoin="round">{html.escape(t)}</text><text {base} fill="{LN}">{html.escape(t)}</text>'
    x0, x1, y1 = min(p[0] for p in gnd) - 6, max(p[0] for p in gnd) + 6, gnd[2][1] + 10
    return svg(o, x0, ymin - 6, x1 - x0, y1 - ymin + 6)

# ================= ESTILOS (ids = 2026.json) =================
def E(nome, corpos, acc, pod, topo, podio, lit='#f6f0dd', glass='#e4f0f1', teto='#f2ecdc', beiral=None):
    return dict(nome=nome, corpos=corpos, acc=acc, pod=pod, topo=topo, podio=podio, lit=lit, glass=glass, teto=teto, beiral=beiral)
ESTILOS = {
    'indie': E('Indie', [('cobogo', '#f0d9a6'), ('vidro', '#bfdcdc'), ('madeira', '#e9b99a'), ('fita', '#e6d8b8')], '#e9a58c', '#e6dcc2', 'plano', 'vitrine', beiral='#e4d3ae'),               # midcentury
    'rock': E('Rock', [('corrugado', '#c3cbd6'), ('grade', '#d9c0b3'), ('tijolo', '#cfa99c'), ('fita', '#bfc9cf')], '#e07f6e', '#cfcac2', 'chamine', 'docas'),                                     # industrial
    'asia': E('K-pop, J-pop & J-rock', [('colunas', '#efd0c4'), ('cobogo', '#f3e6c8'), ('madeira', '#eeb0a6'), ('grade', '#f0d9b8')], '#e9857a', '#f0e2cc', 'pagoda', 'pilotis', glass='#dff0ea', beiral='#e8998d'),  # pagoda
    'metal': E('Metal & Hardcore', [('corrugado', '#bfbbd3'), ('fita', '#c6d8d4'), ('gotico', '#d3cde0'), ('gotico', '#bfc7d9')], '#e8978c', '#dcd6c8', 'coroa', 'ogivas'),                            # gothic
    'mpb': E('MPB & Brasil', [('cobogo', '#f0d9a6'), ('fita', '#f2c4a3'), ('colunas', '#cfe2c7'), ('madeira', '#bcdbe0')], '#e98f6f', '#efe3c8', 'caixa', 'pilotis'),                               # modernismo brasileiro
    'pop': E('Pop', [('vidro', '#f4c1d3'), ('grade', '#c9d8f1'), ('cobogo', '#f7e3a8'), ('fita', '#cdeadf')], '#f08fb0', '#f3d7e2', 'escalonado', 'vitrine', glass='#e8f2fb'),                    # pós-moderno
    'dreampop': E('Dream pop & Shoegaze', [('arqueada', '#d8cdea'), ('arqueada', '#cfe6dc'), ('arqueada', '#f2d5d9'), ('colunas', '#e4dcf0')], '#b9a6dc', '#e6e0f0', 'bulbo', 'arcadas', glass='#e6f0f5'),  # art nouveau
    'folk': E('Folk & Singer-songwriter', [('madeira', '#e6d2b0'), ('tijolo', '#d9c3a0'), ('madeira', '#cde0c4'), ('grade', '#e9c9bd')], '#c97f6b', '#e0d3b8', 'gable', 'pilotis'),             # rústico
    'rock_brasil': E('Rock Brasil', [('concreto', '#d4d0c8'), ('concreto', '#c8cdd0'), ('grade', '#d9cfc4'), ('cobogo', '#cfcac2')], '#e8978c', '#c9c5bd', 'escalonado', 'docas'),              # brutalista
    'emo': E('Emo & Post-hardcore', [('madeira', '#cdbfd6'), ('tijolo', '#c9a9b5'), ('arqueada', '#b9bdd4'), ('colunas', '#d9c9d6')], '#a87fa3', '#d3c9d6', 'mansarda', 'arcadas'),             # vitoriano
    'eletronica': E('Eletrônica', [('vidro', '#bfe0e8'), ('fita', '#cfc8ee'), ('vidro', '#c3ecd9'), ('cobogo', '#dad3f2')], '#e7a0e6', '#d6dde8', 'radome', 'vitrine', glass='#d7ecf8'),         # high-tech
    'classica_trilhas': E('Clássica & Trilhas', [('colunas', '#efe8d8'), ('colunas', '#e3dcec'), ('grade', '#dfe8e4'), ('fita', '#f1e0d6')], '#c9b27c', '#ece6d6', 'cupula', 'arcadas'),       # neoclássico
    'jazz_soul': E('Jazz, Soul & Funk', [('colunas', '#a9b8d6'), ('vidro', '#9fcfcf'), ('colunas', '#d9b5c0'), ('grade', '#c9b8a0')], '#d9b45e', '#d3d6e4', 'escalonado', 'vitrine'),           # art déco
    'outros': E('Outros', [('grade', '#d8d4cc'), ('fita', '#cfd3d4'), ('grade', '#ddd0c4'), ('fita', '#d4cfc9')], '#b9b3a8', '#d6d1c8', 'plano', 'docas'),                                       # neutro
}

def slug(t): return ''.join(ch if ch.isalnum() else '_' for ch in unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()).strip('_')
def altura(minutos, maximo, hmin=8, hmax=36): return round(hmin + (hmax - hmin) * math.sqrt(minutos / maximo))  # raiz: o #1 não engole o resto

def dados_reais(path):
    J = json.load(open(path, encoding='utf-8')); gs = J['genres']
    eh_outros = lambda a: a['name'].startswith('Outros')
    mx = max(a['minutes'] for g in gs for a in g['artists'] if not eh_outros(a))  # escala GLOBAL, só artistas reais
    resto = {g['id']: sum(a['minutes'] for a in g['artists'] if eh_outros(a)) for g in gs}; mr = max(resto.values()) or 1  # "Outros (N artistas)" = pódio
    out = []
    for g in gs:
        arts = sorted([a for a in g['artists'] if not eh_outros(a)], key=lambda a: -a['minutes'])
        alts = [altura(a['minutes'], mx) for a in reversed(arts)]  # artista #1 no topo
        out.append(dict(id=g['id'], nome=g['name'], estilo_json=g.get('style'), alturas=alts, hp=round(16 + 30 * math.sqrt(resto[g['id']] / mr)),
                        seed=sum(map(ord, g['id'])), altura_total=sum(alts) + 14 * len(alts)))
    return J, out

JSON_PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'data', 'processed', '2026.json')
J, dados = dados_reais(JSON_PATH)
faltam = [d['id'] for d in dados if d['id'] not in ESTILOS]
assert not faltam, f'gêneros sem estilo em ESTILOS: {faltam}'

# ================= EXPORT =================
def save(path, s):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w', encoding='utf-8').write(s)
manifest = dict(projecao='isometrica 2:1', tijolo=[120, 60], contorno=dict(cor=LN, grosso=1.2, fino=.6),
                quadra=dict(largura=216, altura=118, centro_do_lote=[108, 54], predio_translate='[36, 18 - hp]'),
                espacamento=dict(gap_ratio=GAP, formula='passo = 108*(1+gap); centro(i,j) = ((i-j)*passo, (i+j)*passo/2); desenhar por i+j crescente'),
                altura_andar=dict(formula='h = 8 + 28*sqrt(min/min_max_global), 8..36; artista #1 no topo; 8 andares + pódio Outros', corpo_passo=24),
                podio=dict(altura='hp = 16 + 30*sqrt(resto/maior_resto), onde resto = minutos do item Outros (N artistas) do genero'),
                regra_empilhar='fatia de altura h: ty = y_base_esq - 30 - h; depois y_base_esq -= h (x=12 sobre o podio); ordem pe -> corpo -> cabeca',
                generos={})
for d in dados:
    gid, S = d['id'], ESTILOS[d['id']]; pasta = f'{OUT}/svg/{gid}'; arqs = []
    def w(n_, s_): save(f'{pasta}/{n_}.svg', s_); arqs.append(f'{gid}/{n_}.svg')
    w('podio', svg(podio(S, d['hp']), 0, 0, 144, 72 + d['hp'])); w('pe', svg(pe(S), 0, 30, 120, 36))
    w('cabeca_v1', svg(cabeca(S), 0, 30, 120, 38)); w('cabeca_v2_acc', svg(cabeca(S, True), 0, 30, 120, 38))
    for i, (b, cor) in enumerate(S['corpos']):
        for h in (24, 48): w(f'corpo{i + 1}_{b}_h{h}', svg(BODY[b](h, 3, cor, S), 0, 30, 120, h + 30))
    w('topo', svg(TOPOS[S['topo']](S), 0, -70, 120, 136))
    inner, qy = quadra_inner(S, d['alturas'], d['seed'], d['hp']); w('quadra_real', svg(inner, 0, qy - 4, 216, 118 - qy + 4))
    manifest['generos'][gid] = dict(nome=d['nome'], estilo_json=d['estilo_json'], hp=d['hp'], alturas_andares=d['alturas'], corpos=[dict(modo=b, cor=c) for b, c in S['corpos']],
                                    topo=S['topo'], podio=S['podio'], beiral=S['beiral'], acento=S['acc'], arquivos=arqs)
save(f'{OUT}/svg/quadra_vazia.svg', svg(quadra_inner()[0], 0, -2, 216, 118)); save(f'{OUT}/svg/cidade_2026.svg', cidade(dados, rotulos=False))
json.dump(manifest, open(OUT + '/manifest.json', 'w'), indent=2, ensure_ascii=False)

rd = lambda pth: open(f'{OUT}/svg/{pth}.svg', encoding='utf-8').read()
fig = ''.join(f'<figure>{rd(d["id"] + "/quadra_real")}<figcaption>{html.escape(d["nome"])} · {d["estilo_json"]}</figcaption></figure>' for d in dados)
open(OUT + '/preview.html', 'w', encoding='utf-8').write(f'''<!doctype html><meta charset="utf-8"><title>Music City 2026</title>
<style>body{{background:#f4efe3;color:#5d6667;font:13px system-ui;margin:24px}}h2{{color:#33403f;font-weight:500}}
.row{{display:flex;gap:20px;flex-wrap:wrap}}figure{{margin:0;text-align:center}}.row figure svg{{width:230px;height:auto}}
.big svg{{width:100%;max-width:1400px;height:auto}}</style>
<h2>Cidade 2026 com os dados reais - quadras a {int(GAP * 100)}%</h2><div class="big">{rd("cidade_2026")}</div>
<h2>Um prédio por gênero (estilo do 2026.json)</h2><div class="row">{fig}</div>''')
print('ok', sum(len(v['arquivos']) for v in manifest['generos'].values()) + 2, 'svgs')
