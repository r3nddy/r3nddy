#!/usr/bin/env python3
"""Render the dynamic README art (GPU telemetry + network-map HUD).

Produces two SMIL-animated SVGs in ./dist:
  art-light.svg  (for light GitHub themes)
  art-dark.svg   (for dark GitHub themes)

No external dependencies. Run:  python .github/scripts/render_art.py
"""

from __future__ import annotations

import math
import os
import random

W, H = 1000, 360
OUT_DIR = "dist"

# Deterministic randomness so every render looks identical until we change it.
RNG = random.Random(1337)

THEMES = {
    "dark": {
        "bg": "#05080f",
        "panel": "#0a101c",
        "grid": "#16233a",
        "text": "#d7e6ff",
        "dim": "#5d7698",
        "accent": "#ff6a00",   # orange HUD accent
        "alt": "#22d3ee",      # cyan telemetry
        "hot": "#ff2d55",
        "node": "#9fd0ff",
    },
    "light": {
        "bg": "#f4f7fc",
        "panel": "#ffffff",
        "grid": "#d8e3f2",
        "text": "#0d1b2a",
        "dim": "#5a6b82",
        "accent": "#e85d00",
        "alt": "#0a84a8",
        "hot": "#d9264a",
        "node": "#2a5fa8",
    },
}


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def monogram(cx: float, cy: float, s: float, t: dict) -> str:
    """Geometric diamond mark (original shape, not a real logo)."""
    return f"""
  <g transform="translate({cx},{cy})">
    <path d="M0,{-s} L{s*0.78},0 L0,{s} L{-s*0.78},0 Z" fill="none" stroke="{t['accent']}" stroke-width="2.2"/>
    <path d="M0,{-s*0.55} L{s*0.43},0 L0,{s*0.55} L{-s*0.43},0 Z" fill="{t['accent']}" fill-opacity="0.22" stroke="{t['alt']}" stroke-width="1.4"/>
    <path d="M{-s*0.43},0 L{s*0.43},0 M0,{-s*0.55} L0,{s*0.55}" stroke="{t['alt']}" stroke-width="1.2" stroke-opacity="0.8"/>
    <circle r="{s*0.14}" fill="{t['accent']}">
      <animate attributeName="r" values="{s*0.14};{s*0.2};{s*0.14}" dur="2.4s" repeatCount="indefinite"/>
      <animate attributeName="fill-opacity" values="1;0.55;1" dur="2.4s" repeatCount="indefinite"/>
    </circle>
  </g>"""


def gpu_block(cx: float, cy: float, t: dict) -> str:
    """Die + HBM stacks + pins, with an animated core pulse."""
    p = [
        f'<rect x="{cx-26}" y="{cy-26}" width="52" height="52" rx="4" fill="{t["accent"]}" fill-opacity="0.18" stroke="{t["accent"]}" stroke-width="1.6"/>',
        f'<rect x="{cx-15}" y="{cy-15}" width="30" height="30" rx="2" fill="{t["alt"]}" fill-opacity="0.35">'
        f'<animate attributeName="fill-opacity" values="0.2;0.75;0.2" dur="1.8s" repeatCount="indefinite"/></rect>',
    ]
    for i in range(5):
        off = -22 + i * 11
        p.append(f'<line x1="{cx+off}" y1="{cy-26}" x2="{cx+off}" y2="{cy-36}" stroke="{t["accent"]}" stroke-width="1.4" stroke-opacity="0.7"/>')
        p.append(f'<line x1="{cx+off}" y1="{cy+26}" x2="{cx+off}" y2="{cy+36}" stroke="{t["accent"]}" stroke-width="1.4" stroke-opacity="0.7"/>')
        p.append(f'<line x1="{cx-26}" y1="{cy+off}" x2="{cx-36}" y2="{cy+off}" stroke="{t["accent"]}" stroke-width="1.4" stroke-opacity="0.7"/>')
        p.append(f'<line x1="{cx+26}" y1="{cy+off}" x2="{cx+36}" y2="{cy+off}" stroke="{t["accent"]}" stroke-width="1.4" stroke-opacity="0.7"/>')
    for sx in (cx - 66, cx + 52):
        for k in range(2):
            p.append(f'<rect x="{sx + k*7}" y="{cy-22}" width="5" height="44" rx="1" fill="{t["node"]}" fill-opacity="0.55"/>')
    return "\n".join(p)


def network(t: dict) -> str:
    """Background telemetry graph: nodes, links and travelling packets."""
    nodes = []
    for c in range(12):
        for r in range(5):
            if RNG.random() < 0.35:
                continue
            x = 40 + c * 82 + RNG.randint(-14, 14)
            y = 50 + r * 62 + RNG.randint(-12, 12)
            nodes.append((x, y))
    edges = []
    for i, (x1, y1) in enumerate(nodes):
        dists = sorted((math.hypot(x1 - x2, y1 - y2), j) for j, (x2, y2) in enumerate(nodes) if j != i)
        for _, j in dists[:2]:
            if j > i:
                edges.append((i, j))

    out = []
    for i, j in edges:
        x1, y1 = nodes[i]
        x2, y2 = nodes[j]
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{t["grid"]}" stroke-width="1"/>')
    for i, j in RNG.sample(edges, min(16, len(edges))):
        x1, y1 = nodes[i]
        x2, y2 = nodes[j]
        dur = RNG.uniform(2.2, 5.0)
        begin = RNG.uniform(0, 4)
        color = t["accent"] if RNG.random() < 0.5 else t["alt"]
        out.append(
            f'<circle r="2.4" fill="{color}">'
            f'<animate attributeName="cx" values="{x1:.1f};{x2:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{y1:.1f};{y2:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    for x, y in nodes:
        r = RNG.choice([1.6, 2.0, 2.8])
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t["node"]}" fill-opacity="0.55"/>')
    return "\n".join(out)


def bars(x: float, y: float, w: float, n: int, t: dict, label: str) -> str:
    """Animated utilization bars growing upward from baseline y."""
    hmax = 46
    out = [f'<text x="{x}" y="{y-hmax-10}" font-size="10" fill="{t["dim"]}" letter-spacing="2">{esc(label)}</text>']
    gap = 6
    bw = (w - gap * (n - 1)) / n
    for i in range(n):
        lo = RNG.uniform(6, 14)
        mid = RNG.uniform(18, hmax)
        hi = RNG.uniform(10, hmax)
        dur = RNG.uniform(1.4, 3.2)
        bx = x + i * (bw + gap)
        col = t["accent"] if i % 3 == 0 else t["alt"]
        # ground track + growing bar anchored to the baseline
        out.append(
            f'<rect x="{bx:.1f}" y="{y-hmax}" width="{bw:.1f}" height="{hmax}" fill="{t["grid"]}" fill-opacity="0.5"/>'
            f'<rect x="{bx:.1f}" y="{y-lo:.1f}" width="{bw:.1f}" height="{lo:.1f}" fill="{col}" fill-opacity="0.85">'
            f'<animate attributeName="height" values="{lo:.1f};{mid:.1f};{hi:.1f};{lo:.1f}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{y-lo:.1f};{y-mid:.1f};{y-hi:.1f};{y-lo:.1f}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )
    return "\n".join(out)


def radar(cx: float, cy: float, r: float, t: dict) -> str:
    """Radar sweep with blips."""
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["accent"]}" stroke-width="1.2" stroke-opacity="0.6"/>']
    for k in (0.66, 0.33):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r*k:.1f}" fill="none" stroke="{t["alt"]}" stroke-width="0.9" stroke-opacity="0.35" stroke-dasharray="3 5"/>')
    out.append(f'<line x1="{cx-r}" y1="{cy}" x2="{cx+r}" y2="{cy}" stroke="{t["alt"]}" stroke-width="0.8" stroke-opacity="0.3"/>')
    out.append(f'<line x1="{cx}" y1="{cy-r}" x2="{cx}" y2="{cy+r}" stroke="{t["alt"]}" stroke-width="0.8" stroke-opacity="0.3"/>')
    out.append(f'<g transform="rotate(-90 {cx} {cy})">')
    out.append(
        f'<path d="M{cx},{cy} L{cx},{cy-r} A{r},{r} 0 0 1 {cx+r},{cy} Z" fill="url(#sweep)" opacity="0.55">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="6s" repeatCount="indefinite"/>'
        f'</path>'
    )
    out.append('</g>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="2.4" fill="{t["accent"]}"/>')
    for _ in range(7):
        a = RNG.uniform(0, math.tau)
        d = RNG.uniform(0.25, 0.92) * r
        bx, by = cx + math.cos(a) * d, cy + math.sin(a) * d
        delay = RNG.uniform(0, 3)
        out.append(
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.2" fill="{t["hot"]}">'
            f'<animate attributeName="opacity" values="0;1;0.2;0" keyTimes="0;0.05;0.4;1" dur="3s" begin="{delay:.2f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )
    return "\n".join(out)


def render(theme: str) -> str:
    global RNG
    RNG = random.Random(1337)
    t = THEMES[theme]

    grid_lines = []
    for gx in range(0, W + 1, 40):
        grid_lines.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="{H}" stroke="{t["grid"]}" stroke-width="0.6" stroke-opacity="0.55"/>')
    for gy in range(0, H + 1, 40):
        grid_lines.append(f'<line x1="0" y1="{gy}" x2="{W}" y2="{gy}" stroke="{t["grid"]}" stroke-width="0.6" stroke-opacity="0.55"/>')

    panels = [
        (24, 20, 300, 128),   # GPU chip
        (24, 162, 300, 170),  # utilization
        (348, 20, 628, 312),  # network map
    ]
    panel_svg = []
    for (px, py, pw, ph) in panels:
        panel_svg.append(
            f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="6" fill="{t["panel"]}" fill-opacity="0.82" '
            f'stroke="{t["accent"]}" stroke-opacity="0.35"/>'
        )
        for (cx, cy, dx, dy) in ((px, py, 1, 1), (px + pw, py, -1, 1), (px, py + ph, 1, -1), (px + pw, py + ph, -1, -1)):
            panel_svg.append(
                f'<path d="M{cx + dx*14},{cy} L{cx},{cy} L{cx},{cy + dy*14}" fill="none" stroke="{t["accent"]}" '
                f'stroke-width="1.6" stroke-opacity="0.9"/>'
            )

    defs = f"""
    <style>.mono {{ font-family: 'JetBrains Mono','Fira Code','Cascadia Code',Consolas,monospace; }}</style>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="1" stop-color="{t['accent']}" stop-opacity="0.55"/>
    </linearGradient>
    <radialGradient id="vignette" cx="50%" cy="50%" r="75%">
      <stop offset="55%" stop-color="{t['bg']}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0.9"/>
    </radialGradient>
    <clipPath id="ticker-clip"><rect x="0" y="0" width="{W}" height="{H}"/></clipPath>"""

    ticker = (
        "GPU COMPUTE CLUSTER ONLINE  //  TELEMETRY STREAM NOMINAL  //  MEMORY 24GB HBM  //  "
        "CUDA CORES ACTIVE  //  FABRIC LINK STABLE  //  "
    )
    ticker_len = len(ticker) * 6.4

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Dynamic GPU and telemetry dashboard art">
  <defs>{defs}
  </defs>

  <rect width="{W}" height="{H}" fill="{t['bg']}"/>
  <g>{''.join(grid_lines)}</g>
  <g>{network(t)}</g>
  <rect width="{W}" height="{H}" fill="url(#vignette)"/>

  <g>{''.join(panel_svg)}</g>

  <!-- Header -->
  <g class="mono">
    <text x="48" y="46" font-size="12" fill="{t['accent']}" letter-spacing="3">R3NDDY // COMPUTE NODE</text>
    <text x="48" y="66" font-size="18" fill="{t['text']}" letter-spacing="1">GPU TELEMETRY</text>
    <text x="48" y="82" font-size="9" fill="{t['dim']}" letter-spacing="2">LIVE SYSTEM MONITOR</text>
  </g>

  <!-- GPU panel -->
  {gpu_block(228, 104, t)}
  <text x="44" y="118" class="mono" font-size="11" fill="{t['text']}">GPU-0</text>
  <text x="44" y="134" class="mono" font-size="9" fill="{t['dim']}">24GB HBM3e</text>

  <!-- Utilization bars -->
  {bars(44, 310, 260, 10, t, "UTILIZATION")}

  <!-- Telemetry map -->
  {radar(884, 104, 62, t)}
  <text x="372" y="50" class="mono" font-size="11" fill="{t['accent']}" letter-spacing="2">TELEMETRY MAP</text>
  <text x="372" y="66" class="mono" font-size="9" fill="{t['dim']}" letter-spacing="1">NODES: 47  ·  PACKETS: 1.2M/s</text>

  <!-- Mark -->
  {monogram(884, 262, 44, t)}

  <!-- Scrolling ticker -->
  <g clip-path="url(#ticker-clip)">
    <text x="0" y="350" class="mono" font-size="10" fill="{t['dim']}" letter-spacing="1.5">
      {esc(ticker)}{esc(ticker)}
      <animateTransform attributeName="transform" type="translate" from="0 0" to="{-ticker_len:.1f} 0" dur="18s" repeatCount="indefinite"/>
    </text>
  </g>
</svg>"""


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    for theme in ("light", "dark"):
        path = os.path.join(OUT_DIR, f"art-{theme}.svg")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(render(theme))
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
