"""Decorative SVG artwork and icons, generated in code so every color follows the theme."""
from __future__ import annotations

import math


def svg(content: str, width: float, height: float) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">{content}</svg>')


def snowflake(cx: float, cy: float, r: float, color: str, opacity: float, stroke: float = 0.9) -> str:
    arms = []
    for k in range(6):
        a = math.radians(60 * k + 90)
        x2, y2 = cx + r * math.cos(a), cy - r * math.sin(a)
        arms.append(f'<line x1="{cx}" y1="{cy}" x2="{x2:.2f}" y2="{y2:.2f}"/>')
        bx, by = cx + r * 0.55 * math.cos(a), cy - r * 0.55 * math.sin(a)
        for side in (-1, 1):
            b = a + side * math.radians(40)
            arms.append(f'<line x1="{bx:.2f}" y1="{by:.2f}" x2="{bx + r * 0.3 * math.cos(b):.2f}" '
                        f'y2="{by - r * 0.3 * math.sin(b):.2f}"/>')
    return (f'<g stroke="{color}" stroke-opacity="{opacity}" stroke-width="{stroke}" '
            f'stroke-linecap="round">{"".join(arms)}</g>')


def snowflake_pattern(color: str, opacity: float) -> str:
    """Tile used as the background of the dark pages."""
    c = snowflake(30, 34, 9, color, opacity) + snowflake(108, 92, 6, color, opacity) + snowflake(62, 128, 4, color, opacity)
    for x, y, r in ((124, 22, 1.3), (16, 104, 1.1), (84, 54, 0.9)):
        c += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" fill-opacity="{opacity}"/>'
    return svg(c, 150, 150)


def bauble(cx: float, cy: float, r: float, color: str, metal: str) -> str:
    return (f'<rect x="{cx - r * 0.32:.2f}" y="{cy - r - r * 0.34:.2f}" width="{r * 0.64:.2f}" height="{r * 0.38:.2f}" '
            f'rx="{r * 0.08:.2f}" fill="{metal}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
            f'<path d="M{cx - r},{cy} Q{cx},{cy + r * 0.35} {cx + r},{cy}" fill="none" stroke="{metal}" '
            f'stroke-width="{r * 0.12:.2f}" stroke-opacity="0.85"/>'
            f'<circle cx="{cx - r * 0.38:.2f}" cy="{cy - r * 0.38:.2f}" r="{r * 0.22:.2f}" fill="#fff" fill-opacity="0.45"/>')


def header_garland(colors: list[str], metal: str) -> str:
    """Thin garland across the top of the light pages, one bauble per category color."""
    out = f'<path d="M-5,4 Q153,26 306,10 T617,6" fill="none" stroke="{metal}" stroke-width="1"/>'
    for i, x in enumerate([40, 118, 196, 274, 352, 430, 508, 586]):
        y = 4 + 18 * (1 - ((x - 153) / 153) ** 2) if x < 306 else 8 - 2 * ((x - 306) / 306)
        y = max(5, min(18, y))
        length = 6 + (i % 3) * 5
        out += f'<line x1="{x}" y1="{y:.1f}" x2="{x}" y2="{y + length:.1f}" stroke="{metal}" stroke-width="0.6"/>'
        out += bauble(x, y + length + 7, 5.2, colors[i % len(colors)], metal)
    return svg(out, 612, 42)


def cover_ornament(accent: str, ornament: str) -> str:
    """Two outline baubles hanging on the cover."""
    out = f'<line x1="276" y1="0" x2="276" y2="96" stroke="{accent}" stroke-width="0.8"/>'
    out += f'<rect x="268" y="94" width="16" height="9" rx="2" fill="none" stroke="{accent}" stroke-width="0.9"/>'
    out += f'<circle cx="276" cy="136" r="31" fill="none" stroke="{accent}" stroke-width="1"/>'
    out += f'<path d="M245,136 Q276,151 307,136" fill="none" stroke="{accent}" stroke-width="0.7"/>'
    out += f'<line x1="322" y1="0" x2="322" y2="44" stroke="{accent}" stroke-width="0.6" stroke-opacity="0.7"/>'
    out += (f'<rect x="317" y="43" width="10" height="6" rx="1.5" fill="none" stroke="{accent}" '
            f'stroke-width="0.7" stroke-opacity="0.7"/>')
    out += f'<circle cx="322" cy="64" r="15" fill="none" stroke="{ornament}" stroke-width="0.9"/>'
    return svg(out, 360, 640)


def closing_ornament(accent: str, ornament: str, ornament2: str) -> str:
    out = f'<line x1="70" y1="0" x2="70" y2="110" stroke="{accent}" stroke-width="1"/>'
    out += f'<rect x="58" y="104" width="24" height="12" rx="2.5" fill="{accent}"/>'
    out += f'<circle cx="70" cy="160" r="46" fill="{ornament}"/>'
    out += f'<path d="M24,160 Q70,178 116,160" fill="none" stroke="{ornament2}" stroke-width="3" stroke-opacity="0.9"/>'
    out += f'<path d="M28,140 Q70,156 112,140" fill="none" stroke="{ornament2}" stroke-width="1.2" stroke-opacity="0.6"/>'
    out += '<circle cx="52" cy="140" r="9" fill="#fff" fill-opacity="0.35"/>'
    return svg(out, 140, 210)


def brand_mark(accent: str, ink: str) -> str:
    """Neutral diamond mark used in place of a brand logo."""
    return svg(f'<polygon points="20,1 39,20 20,39 1,20" fill="none" stroke="{accent}" stroke-width="2.4"/>'
               f'<polygon points="20,11 29,20 20,29 11,20" fill="{ink}"/>', 40, 40)


def icon_small(kind: str, color: str) -> str:
    stroke = f'fill="none" stroke="{color}" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "clock":
        body = f'<circle cx="6" cy="6" r="4.6" {stroke}/><path d="M6 3.4V6l1.8 1.2" {stroke}/>'
    elif kind == "pin":
        body = (f'<path d="M6 10.8s-3.7-3.6-3.7-6.1A3.7 3.7 0 0 1 9.7 4.7c0 2.5-3.7 6.1-3.7 6.1z" {stroke}/>'
                f'<circle cx="6" cy="4.8" r="1.3" {stroke}/>')
    elif kind == "ticket":
        body = (f'<path d="M1.2 3.6h9.6v1.5a1.1 1.1 0 0 0 0 2.2v1.5H1.2V7.3a1.1 1.1 0 0 0 0-2.2z" {stroke}/>'
                f'<path d="M4.4 4.2v.6M4.4 5.8v.6M4.4 7.4v.5" {stroke}/>')
    else:
        raise ValueError(f"unknown icon: {kind}")
    return f'<svg viewBox="0 0 12 12" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def icon_button(kind: str, color: str) -> str:
    stroke = f'fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "pin":
        body = (f'<path d="M12 21s-6.5-6.2-6.5-10.6A6.5 6.5 0 0 1 18.5 10.4C18.5 14.8 12 21 12 21z" {stroke}/>'
                f'<circle cx="12" cy="10.3" r="2.4" {stroke}/>')
    elif kind == "info":
        body = (f'<circle cx="12" cy="12" r="9" {stroke}/><line x1="12" y1="11" x2="12" y2="16.5" {stroke}/>'
                f'<circle cx="12" cy="7.6" r="1.1" fill="{color}"/>')
    else:
        raise ValueError(f"unknown icon: {kind}")
    return f'<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
