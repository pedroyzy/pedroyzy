"""Desenha todas as imagens do perfil (SVG animado) e atualiza os links do README. Só usa o que já vem no Python.

    python perfil/gerar.py                 agora
    python perfil/gerar.py 2026-12-29T03   como fica em outra hora (horário do Recife)
"""
import base64, hashlib, json, math, re, sys
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fonte import largura, pixel, posicoes, quebrar
from textos import ACORDA, BOTOES, DORME, FERRAMENTAS, IDADE, IDADE_MEL, TEXTOS, XP_POR_META

AQUI = Path(__file__).parent
RAIZ, IMG, SPRITES = AQUI.parent, AQUI / 'img', AQUI / 'sprites'
ESTADO = AQUI / 'estado.json'
RECIFE = timezone(timedelta(hours=-3))
W, WC = 846, 360                                           # largura do README no computador e no celular

SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,'Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'Cascadia Code',Menlo,Consolas,monospace"
CORES = {
    'escuro': dict(cartao='#161B22', borda='#30363D', fundo='#0D1117', titulo='#F0F6FC', texto='#C9D1D9', fraco='#9198A1',
                   ouro='#F2B84B', verde='#5CD6BE', rosa='#F3A0C4', azul='#5CC8F5', vermelho='#FF7A85', verde_fundo='#0E2A2A', verde_borda='#23615A'),
    'claro': dict(cartao='#FFFFFF', borda='#D1D9E0', fundo='#F6F8FA', titulo='#1F2328', texto='#31363C', fraco='#59636E',
                  ouro='#8A5A00', verde='#0F6E64', rosa='#B03A74', azul='#0B6394', vermelho='#B4232F', verde_fundo='#E6F6F3', verde_borda='#8CCFC4'),
}
CREME, TINTA, TINTA2 = '#FFF6E3', '#33222E', '#8A6A72'
POR_DO_SOL = ['#633F82', '#9A4C86', '#D4617A', '#F08A5D', '#F7B267']
PARADO = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'


# ------------------------------------------------------------------ peças básicas
def svg(w, h, rotulo, corpo, css=''):
    r = escape(rotulo, quote=True)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{r}"><title>{r}</title>'
            f'<style>image{{image-rendering:crisp-edges;image-rendering:pixelated}}{css}{PARADO}</style>{corpo}</svg>\n')


def ret(x, y, w, h, cor, borda=None, raio=0, grosso=1, extra=''):
    b = f' stroke="{borda}" stroke-width="{grosso}"' if borda else ''
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{f" rx=\"{raio}\"" if raio else ""} fill="{cor}"{b}{extra}/>'


def letra(x, y, texto, tam, cor, peso=400, mono=False, meio=False, espaco=0):
    return (f'<text x="{x:g}" y="{y:g}" font-family="{MONO if mono else SANS}" font-size="{tam}" font-weight="{peso}" fill="{cor}"'
            f'{" text-anchor=\"middle\"" if meio else ""}{f" letter-spacing=\"{espaco}\"" if espaco else ""}>{escape(texto)}</text>')


def ficha(x, y, texto, c, tam=12, alt=26):
    w = round(len(texto) * tam * .61 + 18)
    return w, ret(x + .5, y + .5, w - 1, alt - 1, c['fundo'], c['borda'], 6) + letra(x + w / 2, y + alt / 2 + tam * .36, texto, tam, c['texto'], 500, True, True)


def fichas(x, y, textos, c, tam=12, alt=26):
    corpo = ''
    for t in textos:
        w, s = ficha(x, y, t, c, tam, alt)
        corpo += s
        x += w + 6
    return x - 6, corpo


def degraus(x, y, w, h, s):
    """Caixa com os cantos em degraus de pixel."""
    return f'M{x + s} {y}h{w - 2 * s}v{s}h{s}v{h - 2 * s}h-{s}v{s}h-{w - 2 * s}v-{s}h-{s}v-{h - 2 * s}h{s}z'


def balao(linhas, x, y, bico, k=2):
    """Balão de fala creme. bico: lado do rabinho ('esquerda', 'direita' ou 'baixo'). Linhas entre parênteses ficam mais claras."""
    w, h = max(largura(l) for l in linhas) * k + 28, len(linhas) * 12 * k + 14
    corpo = f'<path d="{degraus(x + 3, y + 4, w, h, 4)}" fill="#010409" fill-opacity=".35"/><path d="{degraus(x, y, w, h, 4)}" fill="{TINTA}"/>'
    m = y + h // 2
    if bico == 'esquerda':
        corpo += f'<path d="M{x} {m - 8}h-4v4h-4v4h-4v4h4v2h4v2h4z" fill="{TINTA}"/><path d="M{x + 2} {m - 4}h-4v4h-4v2h4v2h4z" fill="{CREME}"/>'
    if bico == 'direita':
        corpo += f'<path d="M{x + w} {m - 8}h4v4h4v4h4v4h-4v2h-4v2h-4z" fill="{TINTA}"/><path d="M{x + w - 2} {m - 4}h4v4h4v2h-4v2h-4z" fill="{CREME}"/>'
    if bico == 'baixo':
        corpo += f'<path d="M{x + w - 40} {y + h}h20v4h-4v4h-4v4h-4v-4h-4v-4h-4z" fill="{TINTA}"/><path d="M{x + w - 38} {y + h - 2}h16v4h-4v4h-4v2h-2v-2h-2v-4h-4z" fill="{CREME}"/>'
    corpo += f'<path d="{degraus(x + 2, y + 2, w - 4, h - 4, 4)}" fill="{CREME}"/>'
    if bico == 'direita':
        corpo += ret(x + w - 4, m - 4, 6, 8, CREME)
    if bico == 'esquerda':
        corpo += ret(x - 2, m - 4, 6, 6, CREME)
    for i, l in enumerate(linhas):
        corpo += pixel(l, x + 14, y + 12 + i * 12 * k, TINTA2 if l[0] == '(' else TINTA, k)
    return w, h, corpo


_folhas = json.loads((SPRITES / 'sprites.json').read_text(encoding='utf-8'))


def tamanho(nome, k=2):
    w, h, _ = _folhas[nome]
    return w * k, h * k


def sprite(nome, x, y, segundos, k=2):
    """Uma folha de quadros lado a lado, vista por uma janela do tamanho de um quadro. Devolve (css, desenho)."""
    w, h, n = _folhas[nome]
    dados = base64.b64encode((SPRITES / f'{nome}.png').read_bytes()).decode()
    ident = 'q-' + nome
    css = f'.{ident}{{animation:{ident} {segundos}s steps({n}) infinite}}@keyframes {ident}{{to{{transform:translateX(-{w * n}px)}}}}' if n > 1 else ''
    return css, (f'<svg x="{x:g}" y="{y:g}" width="{w * k:g}" height="{h * k:g}" viewBox="0 0 {w} {h}">'
                 f'<image class="{ident}" width="{w * n}" height="{h}" href="data:image/png;base64,{dados}"/></svg>')


def pintar(linhas, cores, x, y, k):
    """Desenho em pixels escrito com letras; cada letra é uma cor."""
    d = {}
    for j, linha in enumerate(linhas):
        for i, ch in enumerate(linha):
            if ch in cores:
                d.setdefault(ch, []).append(f'M{i} {j}h1v1h-1z')
    return f'<g transform="translate({x:g} {y:g}) scale({k})" shape-rendering="crispEdges">' + ''.join(f'<path fill="{cores[ch]}" d="{"".join(p)}"/>' for ch, p in d.items()) + '</g>'


CORACAO = ['.kk.kk.', 'kpWkppk', 'kpppppk', 'kpppppk', '.kpppk.', '..kpk..', '...k...']
PATA = ['..##.##..', '..##.##..', '##.....##', '##.###.##', '..#####..', '.#######.', '.#######.', '..##.##..']


def coracoes(x, y, k=3):
    css = '.co{opacity:0;animation:co 2.4s ease-out infinite}@keyframes co{0%{opacity:0;transform:translateY(8px)}20%{opacity:1}75%{opacity:1}100%{opacity:0;transform:translateY(-22px)}}@media (prefers-reduced-motion:reduce){.co{opacity:1}}'
    um = lambda dx, dy, t: f'<g class="co" style="animation-delay:{t}s">{pintar(CORACAO, {"k": TINTA, "p": "#EE5D8F", "W": "#FFD6E5"}, x + dx, y + dy, k)}</g>'
    return css, um(0, 0, 0) + um(20, 12, 1.2)


def roncos(x, y, k=3, cor='#A7F3E0'):
    css = '.z{opacity:0;animation:z 4.5s ease-out infinite}@keyframes z{0%{opacity:0;transform:translate(0,0)}20%{opacity:1}100%{opacity:0;transform:translate(20px,-44px)}}@media (prefers-reduced-motion:reduce){.z{opacity:1}}'
    return css, ''.join(f'<g class="z" style="animation-delay:{i * 1.5}s">{pixel("Z" if i % 2 == 0 else "z", x, y, cor, k)}</g>' for i in range(3))


# ------------------------------------------------------------------ digitação
def digitar(linhas, x, y, passo, k, cor, fundo, ini, fim, ciclo, nome):
    """Linhas que aparecem letra por letra entre os segundos ini e fim de um ciclo."""
    total, feito, css, corpo = sum(map(len, linhas)), 0, '', ''
    for i, l in enumerate(linhas):
        w, h = largura(l) * k + 2, 12 * k
        quadros = [f'0%{{transform:translateX(0)}}']
        for n, px in enumerate(posicoes(l)):
            t = ini + (fim - ini) * (feito + n + 1) / total
            quadros.append(f'{t / ciclo * 100:.2f}%{{transform:translateX({px * k}px)}}')
        feito += len(l)
        ident = f'{nome}{i}'
        css += f'.{ident}{{transform:translateX({w + 4}px);animation:{ident} {ciclo}s steps(1,end) infinite}}@keyframes {ident}{{{"".join(quadros)}100%{{transform:translateX({w + 4}px)}}}}'
        topo = 3 * k                                       # espaço para os acentos
        corpo += f'<svg x="{x:g}" y="{y + i * passo - topo:g}" width="{w}" height="{h}">{pixel(l, 0, topo, cor, k)}<rect class="{ident}" width="{w + 4}" height="{h}" fill="{fundo}"/></svg>'
    return css, corpo


# ------------------------------------------------------------------ topo
def idioma(t):
    w = largura('▸ ' + t['idioma']) * 2 + 24
    return svg(w, 30, t['idioma_alt'], f'<path d="{degraus(0, 0, w, 30, 2)}M2 4v22h2v2h{w - 8}v-2h2v-22h-2v-2h-{w - 8}v2z" fill="#8B949E" fill-opacity=".7" fill-rule="evenodd"/>' + pixel('▸ ' + t['idioma'], 12, 8, '#8B949E'))


def tracejado(y, w):
    return ''.join(ret(x, y, 6, 2, '#8B949E', extra=' fill-opacity=".45"') for x in range(0, w, 10))


def oi(t, humor):
    linhas = t['oi_noite'] if humor == 'sono' else t['oi']
    nome, seg = {'sono': ('soneca', 3.2), 'carinho': ('carinho', .6), 'petisco': ('comendo', .9)}.get(humor, ('sentada', 3.6))
    dw, dh = tamanho(nome)
    alt = 108
    css, dog = sprite(nome, 4, alt - 6 - dh + (4 if nome == 'comendo' else 2), seg)
    bw, bh, bal = balao(linhas, dw + 26, 14, 'esquerda')
    w = dw + 26 + bw + 6
    extra = ''
    if humor == 'carinho':
        c2, extra = coracoes(dw - 30, 6, 2)
        css += c2
    if humor == 'sono':
        c2, extra = roncos(dw - 26, alt - dh - 12, 2, '#5FB8AE')
        css += c2
    return svg(w, alt, f'{t["dona"]}: {" ".join(linhas)}', tracejado(alt - 6, w) + dog + bal + extra, css)


def cartao(t, tema, est):
    c, P, L = CORES[tema], 24, WC - 48
    noite, humor, xp = est['noite'], est['humor'], est['xp']
    dentro = xp % XP_POR_META
    b = [ret(.5, .5, WC - 1, 427, c['cartao'], c['borda'], 12), letra(P, 40, t['cargo'], 12, c['fraco'], 700, True, espaco=1.2),
         pixel('PEDRO', P, 54, c['titulo'], 7)]
    b += [letra(P, 128 + i * 20, l, 15, c['texto']) for i, l in enumerate(t['resumo'])]
    status = t['dormindo'] if noite else t['acordado']
    sw = round(len(status) * 7.2 + 48)
    cor = dict(f=c['fundo'], b=c['borda'], p=c['fraco'], x=c['texto']) if noite else dict(f=c['verde_fundo'], b=c['verde_borda'], p=c['verde'], x=c['verde'])
    b += [ret(P + .5, 160.5, sw, 31, cor['f'], cor['b'], 16), f'<circle class="{"" if noite else "vivo"}" cx="{P + 17}" cy="176" r="4" fill="{cor["p"]}"/>',
          letra(P + 30, 181, status, 14, cor['x'], 500), fichas(P, 200, t['fichas'], c)[1]]
    # janela de nível
    y = 236
    cheio = round((L - 32 - 4) * dentro / XP_POR_META)
    b += [f'<path d="{degraus(P, y, L, 86, 4)}" fill="{c["titulo"]}"/><path d="{degraus(P + 3, y + 3, L - 6, 80, 4)}" fill="{c["fundo"]}"/>',
          pixel('LV', P + 16, y + 14, c['fraco']), pixel(str(IDADE), P + 44, y + 14, c['titulo']),
          pixel(f'{xp}', P + L - 16, y + 14, c['titulo'], lado='direita'), pixel('XP', P + L - 24 - largura(str(xp)) * 2, y + 14, c['fraco'], lado='direita'),
          ret(P + 16, y + 36, L - 32, 14, c['borda']), ret(P + 18, y + 38, max(4, cheio), 10, c['ouro'] if tema == 'escuro' else '#E0A02E'),
          '' if noite else ret(P + 18 + max(4, cheio) - 4, y + 38, 4, 10, '#FFF6E3', extra=' class="ponta"'),
          pixel(t['faltam'], P + 16, y + 60, c['fraco']), pixel(f'{xp - dentro + XP_POR_META} XP', P + L - 16, y + 60, c['ouro'], lado='direita')]
    # a Mel, companheira de equipe
    y, X = 334, P + 70 + 14
    nome, seg = {'sono': ('rosto-sono', 1), 'carinho': ('rosto-carinho', .6), 'petisco': ('rosto-petisco', .9)}.get(humor, ('rosto-ok', 3))
    css, rosto = sprite(nome, P + 9, y + 9, seg)
    b += [f'<path d="{degraus(P, y, 70, 70, 4)}" fill="{TINTA if tema == "claro" else "#E8D8BF"}"/><path d="{degraus(P + 2, y + 2, 66, 66, 4)}" fill="#CFEDE6"/>', rosto,
          pixel(t['dona'], X, y + 4, c['titulo']), pixel(f'LV {IDADE_MEL}', X + largura(t['dona']) * 2 + 12, y + 4, c['rosa'])]
    bx = X + max(largura(t['fofura']), largura(t['sono'])) * 2 + 10
    bw = P + L - bx - 46
    sono = {'sono': (.95, 'ZZZ'), 'carinho': (.2, '♥'), 'petisco': (.1, '♥')}.get(humor, (.4, 'OK'))
    for i, (rot, valor, txt, tinta) in enumerate(((t['fofura'], 1, t['maximo'], c['rosa']), (t['sono'], sono[0], sono[1], c['verde']))):
        yy = y + 28 + i * 24
        b += [pixel(rot, X, yy, c['fraco']), ret(bx, yy, bw, 14, c['borda']), ret(bx + 2, yy + 2, round((bw - 4) * valor), 10, tinta), pixel(txt, P + L, yy, tinta, lado='direita')]
    css += '.ponta{animation:ponta 1s steps(2,end) infinite}@keyframes ponta{50%{opacity:0}}.vivo{animation:vivo 2s ease-in-out infinite}@keyframes vivo{50%{opacity:.35}}'
    return svg(WC, 428, f'Pedro. {t["cargo"].capitalize()}. {" ".join(t["resumo"])} {status}. LV {IDADE}, {xp} XP.', ''.join(b), css)


def dica(t):
    w = (largura('▸ ' + t['dica'] + ' ' + t['dica_xp'])) * 2 + 4
    css = '.seta{animation:seta 1s steps(1,end) infinite}@keyframes seta{50%{opacity:0}}'
    return svg(w, 28, f'{t["dica"]} {t["dica_xp"]}', f'<g class="seta">{pixel("▸", 0, 8, "#D4617A")}</g>' + pixel(t['dica'], 16, 8, '#8B949E') + pixel(t['dica_xp'], w - 2, 8, '#C98A1B', lado='direita'), css)


# ------------------------------------------------------------------ seções
def titulo(t, chave, tema, celular=False):
    c, w = CORES[tema], WC if celular else W
    n, nome = list(t['secoes']).index(chave) + 1, t['secoes'][chave]
    x = 44 + largura(nome) * 3 + 18
    fim = w - 30
    grad = ''.join(f'<stop offset="{i / 4}" stop-color="{cor}"/>' for i, cor in enumerate(POR_DO_SOL))
    css = f'.luz{{animation:luz 7s linear infinite}}@keyframes luz{{0%{{transform:translateX(-90px)}}60%,100%{{transform:translateX({fim - x + 20}px)}}}}'
    corpo = (f'<defs><linearGradient id="s">{grad}</linearGradient></defs>' + pixel(f'0{n}', 0, 25, c['ouro']) + pixel('/', 28, 25, c['fraco'])
             + pixel(nome, 44, 18, c['titulo'], 3) + ret(x, 29, fim - x, 2, c['borda']) + ret(x, 28, 48, 4, 'url(#s)')
             + f'<svg x="{x}" y="28" width="{fim - x}" height="4"><rect class="luz" x="0" y="1" width="80" height="2" fill="url(#s)"/></svg>'
             + pintar(PATA, {'#': c['rosa']}, w - 20, 22, 2))
    return svg(w, 54, f'0{n} / {nome}', corpo, css)


def etiquetas(t, tema):
    fim, corpo = fichas(0, 0, t['etiquetas'], CORES[tema], 13, 28)
    return svg(math.ceil(fim), 28, ', '.join(t['etiquetas']), corpo)


def janela(x, y, w, h, aba, c):
    aw = largura(aba) * 2 + 16
    return (ret(x + 3, y + 4, w - 3, h - 4, '#010409', extra=' fill-opacity=".3"') + ret(x + 1, y + 1, w - 5, h - 6, c['cartao'], c['borda'], grosso=2)
            + ret(x + 14, y - 8, aw, 18, c['cartao']) + pixel(aba, x + 22, y - 6, c['ouro']))


def carregando(x, y, w, cor):
    n, vao = 12, 3
    s = (w - vao * (n - 1)) / n
    return ''.join(f'<rect class="seg" style="animation-delay:{i * .18:.2f}s" x="{x + i * (s + vao):.1f}" y="{y}" width="{s:.1f}" height="6" fill="{cor}"/>' for i in range(n))


SEG = '.seg{opacity:.3;animation:seg 2.16s steps(1,end) infinite}@keyframes seg{0%{opacity:1}17%,100%{opacity:.3}}'


def missoes(t, tema, celular=False):
    c, k = CORES[tema], 2
    rot = f'{t["missoes_titulo"]}: ' + '; '.join(f'{a} {b} ({s})' for a, b, s in t['missoes'])
    w, topo = (WC if celular else W), 70
    dw, dh = tamanho('deitada')
    css, dog = sprite('deitada', w - dw - 14, topo + 5 - dh, 3.2)
    bw, bh, _ = balao(t['minha'], 0, 0, '')
    bal = balao(t['minha'], w - dw - 14 - bw - 6, 8, 'direita')[2]
    if celular:
        alt = topo + 20 + 78 * 3
        corpo = janela(0, topo, w, alt - topo, t['missoes_titulo'], c)
        for i, (a, b, s) in enumerate(t['missoes']):
            y = topo + 16 + i * 78
            corpo += (ret(16, y, w - 36, 1, c['borda']) if i else '') + letra(18, y + 24, a, 14.5, c['titulo'], 700) + letra(18, y + 43, b, 14.5, c['titulo'], 700)
            corpo += letra(18, y + 63, s, 11.5, c['fraco'], mono=True) + carregando(w - 130, y + 56, 108, c['ouro'])
    else:
        alt, cw = topo + 146, 270
        corpo = ''
        for i, (a, b, s) in enumerate(t['missoes']):
            x = i * (cw + 18)
            corpo += janela(x, topo, cw, 146, t['missao'], c) + letra(x + 20, topo + 42, a, 16, c['titulo'], 700) + letra(x + 20, topo + 64, b, 16, c['titulo'], 700)
            corpo += letra(x + 20, topo + 92, s, 12, c['fraco'], mono=True) + carregando(x + 20, topo + 112, cw - 44, c['ouro'])
    return svg(w, alt, rot, corpo + dog + bal, css + SEG)


ACENTO = {'remaster': 'ouro', 'mobile': 'azul', 'primeiro': 'rosa', 'perfil': 'verde'}


def projeto(t, chave, tema):
    c, w, h, P = CORES[tema], 412, 186, 20
    tipo, nome, desc, tags = t['projetos'][chave]
    cor, n = c[ACENTO[chave]], list(t['projetos']).index(chave) + 1
    bw = largura(t['codigo']) * 2 + 18
    linhas, atual = [], ''
    for palavra in desc.split():
        if len(atual) + len(palavra) > 52:
            linhas.append(atual)
            atual = ''
        atual = (atual + ' ' + palavra).strip()
    linhas.append(atual)
    s = (w - 2 * P - 23 * 2) / 24
    corpo = [ret(.5, .5, w - 1, h - 1, c['cartao'], c['borda'], 12), pixel(f'0{n} · {tipo}', P, 24, cor),
             ret(w - P - bw, 17, bw, 28, c['verde_fundo'], c['verde_borda'], grosso=2), pixel(t['codigo'], w - P - bw + 9, 25, c['verde']),
             letra(P, 74, nome, 20, c['titulo'], 700)]
    corpo += [letra(P, 98 + i * 19, l, 14, c['fraco']) for i, l in enumerate(linhas)]
    corpo.append(fichas(P, 130, tags, c)[1])
    corpo += [ret(round(P + i * (s + 2), 2), h - 18, round(s, 2), 4, cor, extra=f' class="b" style="animation-delay:{i * .07:.2f}s"') for i in range(24)]
    css = '.b{opacity:.28;animation:b 3.4s linear infinite}@keyframes b{0%{opacity:1}30%,100%{opacity:.28}}'
    return svg(w, h, f'{nome}: {desc}', ''.join(corpo), css)


ICONES = {
    'cartucho': (['..............', '.kkkkkkkkkkkk.', '.kggggggggggk.', '.kgkkkkkkkkgk.', '.kgkssssyskgk.', '.kgkspppsykgk.', '.kgkpppppykgk.',
                  '.kgkssdssskgk.', '.kgkdddddskgk.', '.kgkkkkkkkkgk.', '.kggggggggggk.', '.kggkgkgkgggk.', '.kkkkkkkkkkkk.', '..............'],
                 dict(k='#1B1420', g='#8E8AA0', s='#3D3270', p='#D4617A', y='#F7B267', d='#4FC0A8')),
    'celular': (['...kkkkkkkk...', '...kbbkkbbk...', '...kssssssk...', '...ksssyysk...', '...kpssyysk...', '...kppppssk...', '...kppppppk...', '...kooooook...',
                 '...kdooddok...', '...kddddddk...', '...kddddddk...', '...kbbwwbbk...', '...kkkkkkkk...', '..............'],
                dict(k='#8E8AA0', w='#E6E4EE', b='#1B1420', s='#633F82', p='#D4617A', y='#FFE9B0', o='#F7B267', d='#1597A2')),
}


def conquista(t, chave, tema):
    c, w, h = CORES[tema], 412, 88
    nome, desc = t['conquistas'][chave]
    corpo = (ret(.5, .5, w - 1, h - 1, c['cartao'], c['borda'], 12) + pintar(*ICONES[chave], 16, 16, 4) + pixel(t['desbloqueada'], 88, 18, c['ouro'])
             + letra(88, 54, nome, 16.5, c['titulo'], 700) + letra(88, 74, desc, 13.5, c['fraco']))
    return svg(w, h, f'{t["desbloqueada"][2:].capitalize()}: {nome}. {desc}', corpo)


def segredo(t, tema):
    c, w, h = CORES[tema], 412, 88
    nome, desc = t['segredo']
    dw, dh = tamanho('soneca', 1.5)
    css, dog = sprite('soneca', 12, h - 18 - dh, 3.2, 1.5)
    c2, z = roncos(66, 22, 2, c['rosa'])
    corpo = (ret(1, 1, w - 2, h - 2, '#1D1420' if tema == 'escuro' else '#FFF4F8', c['rosa'], 12, 2, ' stroke-dasharray="8 6"') + dog + z
             + pixel(t['secreta'], 100, 18, c['rosa']) + letra(100, 54, nome, 16.5, c['titulo'], 700) + letra(100, 74, desc, 13.5, c['rosa']))
    return svg(w, h, f'{t["secreta"][2:].capitalize()}: {nome}. {desc}', corpo, css + c2)


def corrida(t, celular=False):
    w = WC if celular else W
    dw, dh = tamanho('correndo')
    alt = dh + 8
    css, dog = sprite('correndo', 0, alt - 5 - dh, .54)
    seg = 5 if celular else 9
    css += (f'.vai{{animation:vai {seg}s linear infinite}}@keyframes vai{{from{{transform:translateX(-{dw + 70}px)}}to{{transform:translateX({w + 10}px)}}}}'
            '.pula{animation:pula .62s cubic-bezier(.2,.6,.4,1) infinite alternate}@keyframes pula{from{transform:translateY(0)}to{transform:translateY(-34px)}}'
            f'@media (prefers-reduced-motion:reduce){{.vai{{transform:translateX({w // 2 - 60}px)}}}}')
    bola = ['..kkkk..', '.kyyywk.', 'kyyywyyk', 'kyywyyyk', 'kywyyygk', 'kwyyyygk', '.kyygggk'[:7] + '.', '..kkkk..']
    corpo = tracejado(alt - 4, w) + f'<g class="vai">{dog}<g class="pula">{pintar(bola, dict(k=TINTA, y="#D8EE4F", w="#FFFFFF", g="#A8C22E"), dw + 26, alt - 20, 2)}</g></g>'
    return svg(w, alt, t['alt_corrida'], corpo, css)


# ------------------------------------------------------------------ frases e conversa
def frases(t, celular=False):
    w, k, fundo = (WC if celular else W), 2, '#0B1020'
    cada = 7
    ciclo = cada * len(t['frases'])
    blocos = [quebrar(f, (w - 60) // k) for f in t['frases']]
    alt = 60 + max(map(len, blocos)) * 26
    css, corpo = ESTRELAS_CSS + '.fr{opacity:0}.fr0{opacity:1}', ceu(w, alt, 26 if celular else 40)
    for i, linhas in enumerate(blocos):
        ini = i * cada
        a, b = ini / ciclo * 100, (ini + cada) / ciclo * 100
        quadros = f'0%{{opacity:{1 if i == 0 else 0}}}' + (f'{a:.2f}%{{opacity:1}}' if i else '') + (f'{b:.2f}%{{opacity:0}}100%{{opacity:0}}' if b < 100 else '100%{opacity:1}')
        css += f'.fr{i}{{animation:fr{i} {ciclo}s steps(1,end) infinite}}@keyframes fr{i}{{{quadros}}}'
        y0 = (alt - (len(linhas) - 1) * 26 - 14) / 2
        largo = max(largura(l) for l in linhas) * k
        c2, s = digitar(linhas, round((w - largo) / 2), round(y0), 26, k, '#F7E9C8', fundo, ini + .2, ini + 3.6, ciclo, f'f{i}l')
        css += c2
        corpo += f'<g class="fr fr{i}">{s}</g>'
    return svg(w, alt, ' '.join(t['frases']), corpo, css)


def conversa(t, celular=False):
    w, k, fundo, ciclo = (WC if celular else W), (2 if celular else 3), '#0D1117', 14
    pw, ph, _ = _folhas['pedro']
    pk = 2 if celular else 3
    px, x = (18, 20) if celular else (24, 24 + pw * pk + 28)
    linhas = quebrar(t['conversa'], (w - x - 24) // k)
    passo = 12 * k
    topo = 26
    y = topo + ph * pk + 14 if celular else topo + 62
    alt = max(y + len(linhas) * passo + 26, topo + ph * pk + 8)
    css, texto = digitar(linhas, x, y, passo, k, '#F0F6FC', fundo, .4, 6, ciclo, 'c')
    dados = base64.b64encode((SPRITES / 'pedro.png').read_bytes()).decode()
    folha = f'<defs><image id="p" width="{pw * 4}" height="{ph}" href="data:image/png;base64,{dados}"/></defs>'
    quadro = lambda n, classe: f'<g class="{classe}"><svg x="{px}" y="8" width="{pw * pk}" height="{ph * pk}" viewBox="{pw * n} 0 {pw} {ph}"><use href="#p"/></svg></g>'
    css += (f'.fala{{opacity:0;animation:fala {ciclo}s steps(1,end) infinite}}@keyframes fala{{0%{{opacity:0}}3%{{opacity:1}}43%,100%{{opacity:0}}}}'
            '.meia{animation:meia .28s steps(1,end) infinite}@keyframes meia{50%{opacity:0}}'
            '.pisca{opacity:0;animation:pisca 4.7s steps(1,end) infinite}@keyframes pisca{0%{opacity:0}95%{opacity:1}98%,100%{opacity:0}}'
            f'.fim{{animation:fim {ciclo}s steps(1,end) infinite}}@keyframes fim{{0%{{opacity:0}}46%,100%{{opacity:1}}}}.sobe{{animation:sobe .9s steps(1,end) infinite}}@keyframes sobe{{50%{{transform:translateY(4px)}}}}')
    mold = f'<path d="{degraus(px - 4, 4, pw * pk + 8, ph * pk + 8, 4)}" fill="#F2B84B"/><path d="{degraus(px - 2, 6, pw * pk + 4, ph * pk + 4, 4)}" fill="{TINTA}"/>'
    nx, ny = (px + pw * pk + 20, topo + 34) if celular else (x, topo + 22)
    corpo = (folha + f'<path d="{degraus(0, topo, w, alt - topo, 6)}" fill="#E6EDF3"/><path d="{degraus(4, topo + 4, w - 8, alt - topo - 8, 6)}" fill="{fundo}"/>'
             + mold + quadro(0, '') + quadro(3, 'pisca') + f'<g class="fala">{quadro(1, "")}{quadro(2, "meia")}</g>'
             + pixel('Pedro', nx, ny, '#F2B84B', 3) + texto + f'<g class="fim"><g class="sobe">{pixel("▼", w - 34, alt - 28, "#F0F6FC")}</g></g>')
    return svg(w, alt, f'Pedro: {t["conversa"]}', corpo, css)


def latido(t):
    dw, dh = tamanho('latindo')
    bw, bh, bal = balao(t['latido'], 2, 6, 'direita')
    css, dog = sprite('latindo', bw + 22, 4, .7)
    w = bw + 22 + dw + 22
    som = ''.join(f'<path class="som" transform="translate({bw + 22 + dw - 8} {30 + i * 11}) rotate({(-28, 0, 28)[i]})" d="M0 0h10v3h-10z" fill="#F2B84B"/>' for i in range(3))
    css += '.som{animation:som .7s steps(1,end) infinite}@keyframes som{0%{opacity:0}50%{opacity:1}}'
    return svg(w, dh + 6, f'{t["dona"]}: {" ".join(t["latido"])}', bal + dog + som, css)


def botao(chave):
    sel, w, h = chave == 'email', 176, 52
    css = '.seta{animation:seta .9s steps(1,end) infinite}@keyframes seta{50%{opacity:0}}'
    corpo = (f'<path d="{degraus(0, 0, w, h, 4)}" fill="{"#F2B84B" if sel else "#3D444D"}"/><path d="{degraus(4, 4, w - 8, h - 8, 4)}" fill="#0D1117"/>'
             + (f'<g class="seta">{pixel("▸", 16, 19, "#F2B84B")}</g>' if sel else '') + pixel(BOTOES[chave], w / 2 + (6 if sel else 0), 19, '#F0F6FC' if sel else '#C9D1D9', 2, 'meio'))
    return svg(w, h, BOTOES[chave].capitalize(), corpo, css if sel else '')


# ------------------------------------------------------------------ céu e rodapé
ESTRELAS_CSS = '.es{animation:es 2.6s steps(1,end) infinite}@keyframes es{50%{opacity:.25}}'


def ceu(w, h, n):
    corpo = ret(1, 1, w - 2, h - 2, '#0B1020', '#232D4F', grosso=2)
    for i in range(n):
        a, b = (int.from_bytes(hashlib.sha256(f'{eixo}{i}'.encode()).digest()[:4], 'big') for eixo in 'xy')
        x, y, s = a % (w - 24) + 10, b % (h - 20) + 8, 3 if i % 5 == 0 else 2
        corpo += f'<rect class="es" style="animation-delay:{i * .37 % 2.6:.2f}s" x="{x}" y="{y}" width="{s}" height="{s}" fill="{"#F7D9A0" if i % 4 == 0 else "#DCE3F5"}" fill-opacity=".75"/>'
    return corpo


def saturno(x, y, k):
    """Saturno em tons de areia, com a falha escura no meio dos anéis."""
    aneis, faixas = 'abcdef', 'PQPRQP'
    linhas = []
    for j in range(27):
        linha = ''
        for i in range(43):
            dx, dy = i - 21, j - 13
            a = math.radians(24)
            u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
            r, d = math.hypot(u / 21, v / 6.2), math.hypot(dx, dy)
            anel = aneis[min(5, int((r - .56) / .075))] if .56 < r <= 1 else '.'
            planeta = 'S' if dx + dy > 8 else faixas[int(v + 9) % 6] if d <= 9 else '.'
            planeta = planeta if d <= 9.2 else '.'
            linha += (anel if anel != '.' and v > 0 else planeta) if planeta != '.' else anel
        linhas.append(linha)
    return pintar(linhas, dict(a='#7A6350', b='#C9A56B', c='#F0D9A0', d='#2A2A44', e='#DDBF88', f='#8F7650', P='#E8BE78', Q='#D9A25F', R='#F3D59B', S='#A8703F'), x, y, k)


def rodape(t, celular=False):
    w, alt, chao = (WC, 262, 40) if celular else (W, 206, 38)
    dw, dh = tamanho('soneca', 3)
    dx, dy = round((w - dw) / 2) + (30 if celular else 40), alt - chao - dh + 8
    css, dog = sprite('soneca', dx, dy, 3.2, 3)
    c2, z = roncos(dx + dw - 40, dy - 6)
    k = 3 if not celular else 2
    corpo = (ceu(w, alt - chao, 24 if celular else 46) + ret(1, alt - chao, w - 2, chao - 1, '#1A2144') + ret(1, alt - chao, w - 2, 2, '#34407A')
             + saturno(w - 43 * k - 26, 18, k) + dog + z + balao(t['rodape'], 18, 18, 'baixo')[2]
             + letra(18, alt - 14, t['nota'], 9 if celular else 12, '#97A0BD', mono=True))
    return svg(w, alt, f'{" ".join(t["rodape"])} {t["nota"]}', corpo, css + c2 + ESTRELAS_CSS)


def pata(t, chave):
    nome = {'carinho': 'carinho', 'petisco': 'comendo'}[chave]
    texto = t['patas'][chave]
    dw, dh = tamanho(nome, 1)
    w, h = dw + largura(texto) * 2 + 46, 58
    css, dog = sprite(nome, 12, 6 + (44 - dh) / 2, .8, 1)
    corpo = (f'<path d="{degraus(3, 4, w - 3, h - 4, 4)}" fill="#010409" fill-opacity=".35"/><path d="{degraus(0, 0, w - 3, h - 4, 4)}" fill="{TINTA}"/>'
             f'<path d="{degraus(2, 2, w - 7, h - 8, 4)}" fill="{CREME}"/>' + dog + pixel(texto, dw + 24, 20, TINTA))
    if chave == 'carinho':
        corpo += pintar(CORACAO, {'k': TINTA, 'p': '#EE5D8F', 'W': '#FFD6E5'}, dw + 2, 7, 1.5)
    return svg(w, h, texto, corpo, css)


# ------------------------------------------------------------------ estado e montagem
def ler_estado():
    e = json.loads(ESTADO.read_text(encoding='utf-8'))
    xp = {f: max(0, int(e.get('xp', {}).get(f, 0))) for f in FERRAMENTAS}
    return {'xp': xp, 'humor': e.get('humor'), 'ate': e.get('ate')}


def situacao(e, agora):
    """O que aparece no perfil nesta hora."""
    noite = DORME <= agora.astimezone(RECIFE).hour < ACORDA
    vale = e['humor'] and e['ate'] and datetime.fromisoformat(e['ate']) > agora
    return {'noite': noite, 'humor': 'sono' if noite else e['humor'] if vale else 'ok', 'xp': sum(e['xp'].values())}


def desenhar(est):
    f = {f'botao-{b}': botao(b) for b in BOTOES}
    for lingua, t in TEXTOS.items():
        s = '' if lingua == 'pt' else '-' + lingua
        f.update({f'idioma{s}': idioma(t), f'oi{s}': oi(t, est['humor']), f'dica{s}': dica(t), f'latido{s}': latido(t)})
        for nome, fn in dict(corrida=corrida, frases=frases, conversa=conversa, rodape=rodape).items():
            f[f'{nome}{s}'], f[f'{nome}-cel{s}'] = fn(t), fn(t, True)
        f.update({f'pata-{p}{s}': pata(t, p) for p in t['patas']})
        for tema in CORES:
            z = f'-{tema}{s}'
            f.update({f'cartao{z}': cartao(t, tema, est), f'etiquetas{z}': etiquetas(t, tema), f'missoes{z}': missoes(t, tema), f'missoes-cel{z}': missoes(t, tema, True), f'segredo{z}': segredo(t, tema)})
            f.update({f'projeto-{p}{z}': projeto(t, p, tema) for p in t['projetos']})
            f.update({f'conquista-{p}{z}': conquista(t, p, tema) for p in t['conquistas']})
            for x in t['secoes']:
                f[f'titulo-{x}{z}'], f[f'titulo-{x}-cel{z}'] = titulo(t, x, tema), titulo(t, x, tema, True)
    return f


def carimbar(texto, noite, t):
    """Troca a cena de dia ou de noite e marca a versão de cada imagem, para o GitHub não mostrar uma antiga."""
    texto = re.sub(r'(perfil/img/)cena(?:-noite)?\.gif(\?v=\w+)?(" width="\d+" alt=")[^"]*', rf'\1cena{"-noite" if noite else ""}.gif\3{t["alt_cena"][noite]}', texto)

    def versao(m):
        h = hashlib.sha256((IMG / m[1]).read_bytes()).hexdigest()[:8]
        return f'perfil/img/{m[1]}?v={h}'
    return re.sub(r'perfil/img/([\w-]+\.(?:svg|gif))(?:\?v=\w+)?', versao, texto)


def gerar(agora=None):
    est = situacao(ler_estado(), agora or datetime.now(timezone.utc))
    IMG.mkdir(exist_ok=True)
    for nome, conteudo in desenhar(est).items():
        (IMG / f'{nome}.svg').write_text(conteudo, encoding='utf-8', newline='\n')
    for lingua, arquivo in (('pt', 'README.md'), ('en', 'README.en.md')):
        p = RAIZ / arquivo
        if p.exists():
            p.write_text(carimbar(p.read_text(encoding='utf-8'), est['noite'], TEXTOS[lingua]), encoding='utf-8', newline='\n')
    return est


if __name__ == '__main__':
    quando = datetime.fromisoformat(sys.argv[1]).replace(tzinfo=RECIFE) if len(sys.argv) > 1 else None
    print(gerar(quando))
