"""detail full-format chart drawings: North Indian (house-fixed diamond) and South Indian (sign-fixed grid), plain SVG, no images."""
from ..render_pdf import ITEMPOS, NUMPOS
INK = '#1d1d1f'; LINE = '#5E1224'; SOFT = '#6b6b6b'
# South Indian grid: sign index -> (row, col)
SOUTH = {11: (0, 0), 0: (0, 1), 1: (0, 2), 2: (0, 3), 3: (1, 3), 4: (2, 3), 5: (3, 3), 6: (3, 2), 7: (3, 1), 8: (3, 0), 9: (2, 0), 10: (1, 0)}
SIGN_AB_EN = ['Ar', 'Ta', 'Ge', 'Cn', 'Le', 'Vi', 'Li', 'Sc', 'Sg', 'Cp', 'Aq', 'Pi']
SIGN_AB_HI = ['मेष', 'वृष', 'मिथु', 'कर्क', 'सिंह', 'कन्या', 'तुला', 'वृश्चि', 'धनु', 'मकर', 'कुंभ', 'मीन']

def _esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;')

def north(ref_sign, items, title='', size=250):
    """ref_sign: sign index in house 1. items: {sign_index: [label, ...]} (labels already include markers)."""
    s = size / 300; X = lambda v: v * s
    o = [f'<svg class="ch" viewBox="0 0 {size} {size + 16}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{_esc(title)}">',
         f'<rect x="1" y="1" width="{size - 2}" height="{size - 2}" fill="#fff" stroke="{LINE}" stroke-width="1.4"/>',
         f'<line x1="1" y1="1" x2="{size - 1}" y2="{size - 1}" stroke="{LINE}" stroke-width=".9"/>',
         f'<line x1="{size - 1}" y1="1" x2="1" y2="{size - 1}" stroke="{LINE}" stroke-width=".9"/>',
         f'<polygon points="{size / 2},1 {size - 1},{size / 2} {size / 2},{size - 1} 1,{size / 2}" fill="none" stroke="{LINE}" stroke-width=".9"/>']
    for h in range(1, 13):
        sg = (ref_sign + h - 1) % 12
        nx, ny = NUMPOS[h]
        o.append(f'<text x="{X(nx):.1f}" y="{X(ny) + 3.5:.1f}" font-size="9.5" fill="{SOFT}" text-anchor="middle">{sg + 1}</text>')
        labs = items.get(sg, [])
        if not labs: continue
        x, y = ITEMPOS[h]; side = h in (3, 5, 9, 11)
        per = 1 if side else 3
        rows = [labs[i:i + per] for i in range(0, len(labs), per)]
        fs = 10.5 if len(rows) <= 2 else 9
        y0 = X(y) - (len(rows) - 1) * fs * 0.6 + fs * 0.35
        for i, r in enumerate(rows):
            o.append(f'<text x="{X(x):.1f}" y="{y0 + i * fs * 1.15:.1f}" font-size="{fs}" font-weight="700" fill="{INK}" text-anchor="middle">{_esc(" ".join(r))}</text>')
    if title: o.append(f'<text x="{size / 2}" y="{size + 12}" font-size="10" fill="{LINE}" text-anchor="middle" font-weight="700">{_esc(title)}</text>')
    o.append('</svg>'); return ''.join(o)

def south(ref_sign, items, title='', size=250, hi=False):
    """Signs fixed; the reference sign (house 1) is marked with a diagonal stroke in its corner."""
    c = size / 4; ab = SIGN_AB_HI if hi else SIGN_AB_EN
    o = [f'<svg class="ch" viewBox="0 0 {size} {size + 16}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{_esc(title)}">',
         f'<rect x="1" y="1" width="{size - 2}" height="{size - 2}" fill="#fff" stroke="{LINE}" stroke-width="1.4"/>']
    for sg, (r, k) in SOUTH.items():
        x, y = k * c, r * c
        o.append(f'<rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="{c - 1:.1f}" height="{c - 1:.1f}" fill="none" stroke="{LINE}" stroke-width=".8"/>')
        o.append(f'<text x="{x + c - 4:.1f}" y="{y + c - 4:.1f}" font-size="8" fill="{SOFT}" text-anchor="end">{ab[sg]}</text>')
        if sg == ref_sign:
            o.append(f'<line x1="{x + 1:.1f}" y1="{y + 14:.1f}" x2="{x + 14:.1f}" y2="{y + 1:.1f}" stroke="{LINE}" stroke-width="1.6"/>')
        labs = items.get(sg, [])
        rows = [labs[i:i + 2] for i in range(0, len(labs), 2)]
        fs = 10 if len(rows) <= 2 else 8.6
        for i, rr in enumerate(rows):
            o.append(f'<text x="{x + c / 2:.1f}" y="{y + 22 + i * fs * 1.2:.1f}" font-size="{fs}" font-weight="700" fill="{INK}" text-anchor="middle">{_esc(" ".join(rr))}</text>')
    if title: o.append(f'<text x="{size / 2}" y="{size / 2 + 4}" font-size="10.5" fill="{LINE}" text-anchor="middle" font-weight="700">{_esc(title)}</text>')
    o.append('</svg>'); return ''.join(o)
