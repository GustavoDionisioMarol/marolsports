# Gera os letreiros dos times da coleção Maiores do Rio (substituem os escudos) como SVG com o texto em curvas.
# Uso: python3 tools/letreiros.py assets/maiores
# Fontes (OFL) em tools/fontes/: Barlow Condensed Black Italic e Yellowtail, as mesmas do site.
import sys, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = {'bc': TTFont(os.path.join(AQUI, 'fontes/BarlowCondensed-BlackItalic.ttf')),
          'yt': TTFont(os.path.join(AQUI, 'fontes/Yellowtail-Regular.ttf'))}

def texto(fonte, s, tam, track=0):
    """Desenha s em curvas; devolve (d, largura, topo, base) em unidades de tela com a linha de base em y=0."""
    f = FONTES[fonte]; gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f['head'].unitsPerEm
    k = tam / upm; x = 0; pen = SVGPathPen(gs)
    for ch in s:
        g = cmap.get(ord(ch))
        if g is None: continue
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, 0)))
        x += gs[g].width * k + track
    os2 = f['OS/2']
    return pen.getCommands(), x - track, -os2.sCapHeight * k if fonte == 'bc' else -os2.sTypoAscender * k * .8, 0

def linha(fonte, s, tam, y, cor, W, track=0, traco=None, deslocx=0, maxw=590):
    d, w, _, _ = texto(fonte, s, tam, track)
    if w > maxw:  # reduz o corpo para caber na largura
        tam = tam * maxw / w; track = track * maxw / w
        d, w, _, _ = texto(fonte, s, tam, track)
    x = (W - w) / 2 + deslocx
    st = f' stroke="{traco[0]}" stroke-width="{traco[1]}" stroke-linejoin="round" paint-order="stroke"' if traco else ''
    return f'<path transform="translate({x:.1f} {y:.1f})" d="{d}" fill="{cor}"{st}/>', w

def estrela(cx, cy, r, cor):
    import math
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * .42
        pts.append(f'{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}')
    return f'<polygon points="{" ".join(pts)}" fill="{cor}"/>'

W = 640
def svg(corpo, h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}">{corpo}</svg>'

def flamengo():
    a, _ = linha('yt', 'Esquadrão', 150, 150, '#E8213A', W, traco=('#120406', 10))
    b, w = linha('bc', 'RUBRO NEGRO', 158, 300, '#FFFFFF', W, track=2, traco=('#120406', 12))
    x0 = (W - w) / 2
    faixas = f'<rect x="{x0+8:.0f}" y="322" width="{w-16:.0f}" height="14" rx="3" fill="#E8213A" transform="skewX(-12)" transform-origin="{W/2} 329"/><rect x="{x0+40:.0f}" y="344" width="{w-80:.0f}" height="8" rx="3" fill="#FFFFFF" transform="skewX(-12)" transform-origin="{W/2} 348"/>'
    return svg(a + b + faixas, 372)

def vasco():
    a, _ = linha('yt', 'Gigante', 168, 160, '#FFFFFF', W, traco=('#0A0A0A', 10))
    faixa = '<polygon points="70,212 600,190 578,318 48,340" fill="#FFFFFF"/><polygon points="70,212 600,190 598,202 68,224" fill="#0A0A0A" opacity=".18"/>'
    b, _ = linha('bc', 'DA COLINA', 128, 304, '#0A0A0A', W, track=4)
    b = b.replace('<path transform="translate(', '<path transform="rotate(-2.4 320 265) translate(')
    return svg(a + faixa + b, 372)

def fluminense():
    a, _ = linha('yt', 'Time de', 130, 130, '#FFFFFF', W, traco=('#14060A', 9))
    b, w = linha('bc', 'GUERREIROS', 150, 282, '#FFFFFF', W, track=2, traco=('#14060A', 12))
    x0 = (W - w) / 2; seg = (w - 20) / 3
    cores = ['#8A1538', '#FFFFFF', '#00613C']
    faixas = ''.join(f'<rect x="{x0 + 10 + i * seg:.0f}" y="304" width="{seg - 6:.0f}" height="16" rx="3" fill="{c}" transform="skewX(-12)" transform-origin="{W/2} 312"/>' for i, c in enumerate(cores))
    return svg(a + b + faixas, 344)

def botafogo():
    a, wa = linha('yt', 'O', 140, 150, '#FFFFFF', W, traco=('#0A0A0A', 9))
    e = estrela(W / 2 - wa / 2 - 52, 112, 26, '#FFFFFF') + estrela(W / 2 + wa / 2 + 52, 112, 26, '#FFFFFF')
    b, w = linha('bc', 'GLORIOSO', 168, 300, '#FFFFFF', W, track=3, traco=('#0A0A0A', 13))
    x0 = (W - w) / 2
    faixas = f'<rect x="{x0+10:.0f}" y="322" width="{w-20:.0f}" height="12" rx="3" fill="#FFFFFF" transform="skewX(-12)" transform-origin="{W/2} 328"/><rect x="{x0+60:.0f}" y="342" width="{w-120:.0f}" height="8" rx="3" fill="#8E8E8E" transform="skewX(-12)" transform-origin="{W/2} 346"/>'
    return svg(e + a + b + faixas, 366)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    for nome, fn in [('flamengo', flamengo), ('vasco', vasco), ('fluminense', fluminense), ('botafogo', botafogo)]:
        open(os.path.join(out, f'letreiro-{nome}.svg'), 'w').write(fn())
        print('letreiro-' + nome + '.svg')
