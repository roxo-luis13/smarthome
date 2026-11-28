#!/usr/bin/env python3
"""Gera a planta 3D (SVG) usada no painel "Casa 3D" do Home Assistant.

Baseada no mapa do robô aspirador Xiaomi (coordenadas em pixels do print do
mapa, 1206x1036). Saída: homeassistant/www/casa3d/*.svg, servidos pelo HA em
/local/casa3d/. Também imprime a posição (%) de cada ícone para o YAML do
painel (docs/12-painel-3d.md).

Uso: python3 tools/casa3d/gerar.py
"""
from pathlib import Path

SAIDA = Path(__file__).resolve().parents[2] / "homeassistant" / "www" / "casa3d"

# --- Projeção "3D" (oblíqua): planta achatada + altura deslocada --------
ACHATA = 0.62          # profundidade (y) achatada
DESLOCA_X = 0.30       # altura também desloca um pouco para a direita
H_PAREDE = 26          # altura das paredes (px do mapa)
ESCALA = 1.4
MIN_X, MAX_X, MIN_Y, MAX_Y = 70, 1175, 0, 610   # janela (já projetada)


def proj(x, y, z=0.0):
    px = x + DESLOCA_X * z
    py = y * ACHATA - z
    return ((px - MIN_X) * ESCALA, (py - MIN_Y + 40) * ESCALA)


W = (MAX_X - MIN_X) * ESCALA
H = (MAX_Y - MIN_Y + 40) * ESCALA

# --- Cômodos (polígonos simplificados do mapa) --------------------------
COMODOS = {
    "quintal": dict(nome="Quintal", cor="#5f9e5a", pts=[
        (115, 240), (345, 240), (345, 130), (410, 45), (490, 210), (490, 235),
        (1120, 240), (1120, 300), (900, 430), (850, 470), (600, 500), (115, 500)]),
    "cozinha": dict(nome="Cozinha", cor="#d9d2c3", pts=[
        (105, 510), (355, 510), (355, 945), (150, 945), (150, 620), (105, 620)]),
    "sala": dict(nome="Sala", cor="#c89b6d", pts=[
        (355, 510), (605, 510), (605, 590), (640, 590), (640, 762), (805, 762),
        (805, 945), (355, 945)]),
    "banheiro": dict(nome="Banheiro", cor="#a9c7d6", pts=[
        (645, 508), (838, 508), (838, 762), (645, 762)]),
    "quarto": dict(nome="Quarto", cor="#b98a63", pts=[
        (845, 515), (1130, 515), (1130, 935), (805, 935), (805, 840), (845, 840)]),
}

# Móveis (caixas): (x1, y1, x2, y2, altura, cor)
MOVEIS = [
    (372, 572, 462, 788, 22, "#6d6f78"),     # bloco da sala (sofá/bancada do mapa)
    (930, 750, 1100, 860, 18, "#e8e4dc"),    # cama do quarto
    (170, 522, 340, 562, 24, "#9a9a9a"),     # bancada da cozinha
]

# Brilho de cada luz: cômodo (polígono) e centro do brilho (planta)
LUZES = {
    "sala": ("sala", (560, 740)),
    "cozinha": ("cozinha", (240, 730)),
    "quarto": ("quarto", (980, 720)),
    "quintal": ("quintal", (720, 360)),
    "corredor": ("sala", (560, 545)),
    "lavanderia": ("quintal", (240, 330)),
}

# Ícones do painel (posição na planta)
ICONES = {
    "luz_sala": (520, 680), "tv": (430, 880), "ventilador_sala": (700, 880),
    "luz_corredor": (560, 545), "luz_cozinha": (240, 730),
    "luz_quarto": (980, 640), "ventilador_quarto": (985, 820),
    "luz_quintal": (720, 360), "luz_lavanderia": (240, 330),
    "irrigacao": (930, 300),
}


def poly(pts, z=0.0):
    return " ".join(f"{proj(x, y, z)[0]:.1f},{proj(x, y, z)[1]:.1f}" for x, y in pts)


def svg(conteudo, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" '
            f'viewBox="0 0 {W:.0f} {H:.0f}"><defs>{defs}</defs>{conteudo}</svg>\n')


def faces_caixa(x1, y1, x2, y2, h, cor):
    """Caixa extrudada: face da frente, lateral direita e topo."""
    frente = [(x1, y2, 0), (x2, y2, 0), (x2, y2, h), (x1, y2, h)]
    lado = [(x2, y1, 0), (x2, y2, 0), (x2, y2, h), (x2, y1, h)]
    topo = [(x1, y1, h), (x2, y1, h), (x2, y2, h), (x1, y2, h)]
    out = []
    for f, esc in ((lado, 0.72), (frente, 0.85), (topo, 1.0)):
        p = " ".join(f"{proj(*v)[0]:.1f},{proj(*v)[1]:.1f}" for v in f)
        out.append(f'<polygon points="{p}" fill="{cor}" style="filter:brightness({esc})" '
                   f'stroke="#00000040" stroke-width="1"/>')
    return out


def base():
    partes = []
    # sombra
    for c in COMODOS.values():
        partes.append(f'<polygon points="{poly([(x + 10, y + 14) for x, y in c["pts"]])}" '
                      f'fill="#000" opacity="0.35" filter="url(#sombra)"/>')
    # pisos
    for c in COMODOS.values():
        partes.append(f'<polygon points="{poly(c["pts"])}" fill="{c["cor"]}" '
                      f'stroke="#00000055" stroke-width="2"/>')
    # paredes (de trás para frente)
    paredes = []
    for c in COMODOS.values():
        p = c["pts"]
        cy = sum(y for _, y in p) / len(p)
        for i in range(len(p)):
            a, b = p[i], p[(i + 1) % len(p)]
            # parede "da frente" (horizontal, abaixo do centro do cômodo): mais transparente
            frente = abs(a[1] - b[1]) < abs(a[0] - b[0]) and min(a[1], b[1]) > cy
            paredes.append((max(a[1], b[1]), a, b, frente))
    elementos = []
    for _, a, b, frente in sorted(paredes):
        face = [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], H_PAREDE), (a[0], a[1], H_PAREDE)]
        pts = " ".join(f"{proj(*v)[0]:.1f},{proj(*v)[1]:.1f}" for v in face)
        horizontal = abs(a[1] - b[1]) < abs(a[0] - b[0])
        cor = "#eceae4" if horizontal else "#cfccc4"
        topo = f"{proj(*face[2])[0]:.1f},{proj(*face[2])[1]:.1f} {proj(*face[3])[0]:.1f},{proj(*face[3])[1]:.1f}"
        elementos.append((max(a[1], b[1]),
                          f'<polygon points="{pts}" fill="{cor}" fill-opacity="{0.35 if frente else 0.8}" stroke="#00000030"/>'
                          f'<polyline points="{topo}" stroke="#fafafa" stroke-width="5" stroke-linecap="round"/>'))
    for m in MOVEIS:
        elementos.append((m[3], "".join(faces_caixa(*m))))
    partes += [e for _, e in sorted(elementos, key=lambda t: t[0])]
    # nomes
    centros = {"quintal": (420, 300), "cozinha": (240, 860), "sala": (560, 840),
               "banheiro": (742, 640), "quarto": (900, 590)}
    for k, (x, y) in centros.items():
        X, Y = proj(x, y)
        partes.append(f'<text x="{X:.0f}" y="{Y:.0f}" font-family="Helvetica, Arial, sans-serif" '
                      f'font-size="26" font-weight="700" fill="#ffffff" fill-opacity="0.9" '
                      f'stroke="#00000080" stroke-width="3" paint-order="stroke" '
                      f'text-anchor="middle">{COMODOS[k]["nome"]}</text>')
    defs = '<filter id="sombra"><feGaussianBlur stdDeviation="8"/></filter>'
    return svg("".join(partes), defs)


def brilho(nome):
    comodo, (cx, cy) = LUZES[nome]
    X, Y = proj(cx, cy)
    r = 110 if nome in ("corredor", "lavanderia") else 260
    defs = (f'<radialGradient id="g" cx="{X:.0f}" cy="{Y:.0f}" r="{r * ESCALA:.0f}" '
            f'gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="#ffd54a" stop-opacity="0.75"/>'
            f'<stop offset="0.55" stop-color="#ffc400" stop-opacity="0.35"/>'
            f'<stop offset="1" stop-color="#ffb300" stop-opacity="0"/></radialGradient>')
    if True:
        defs += f'<clipPath id="c"><polygon points="{poly(COMODOS[comodo]["pts"])}"/></clipPath>'
        corpo = f'<rect width="{W:.0f}" height="{H:.0f}" fill="url(#g)" clip-path="url(#c)"/>'
    else:
        corpo = f'<rect width="{W:.0f}" height="{H:.0f}" fill="url(#g)"/>'
    return svg(corpo, defs)


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    (SAIDA / "base.svg").write_text(base())
    (SAIDA / "vazio.svg").write_text(svg(""))
    for n in LUZES:
        (SAIDA / f"luz_{n}.svg").write_text(brilho(n))
    print(f"SVGs em {SAIDA} ({W:.0f}x{H:.0f})")
    print("Posições dos ícones (left%, top%):")
    for k, (x, y) in ICONES.items():
        X, Y = proj(x, y)
        print(f"  {k}: left {X / W * 100:.1f}%  top {Y / H * 100:.1f}%")


if __name__ == "__main__":
    main()
