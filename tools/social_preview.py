#!/usr/bin/env python3
"""social_preview.py - docs/social-preview.svg (1280 x 640) from the skull in skull.py.
   rsvg-convert -w 1280 docs/social-preview.svg -o docs/social-preview.png"""
import os
import skull

FULL = [r[::-1] + r for r in skull.HALF]


def runs(rows, x0=0, x1=48):
    """the picture as one path: a rectangle per run of bone in a row"""
    d = []
    for y, r in enumerate(rows):
        x = x0
        while x < x1:
            if r[x]:
                e = x
                while e < x1 and r[e]:
                    e += 1
                d.append("M%d %dh%dv1h-%dz" % (x, y, e - x, e - x))
                x = e
            else:
                x += 1
    return "".join(d)


S = 460 / 640.0                       # the screen in the panel
SX, SY = 80, 78
tiles = "".join('<use href="#sk" x="%d" y="%d"/>' % (x, y) for y in (-150, 106, 362) for x in (-90, 166, 422))
pins = "".join('<rect x="%d" y="30" width="14" height="16" rx="2"/><rect x="%d" y="594" width="14" height="16" rx="2"/>' % (x, x)
               for x in range(120, 520, 62))
svg = """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="640" viewBox="0 0 1280 640">
<defs>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#12203a" stroke-width="1"/></pattern>
  <radialGradient id="glowL" cx="24%%" cy="52%%" r="60%%"><stop offset="0" stop-color="#0b2a55" stop-opacity=".9"/><stop offset=".55" stop-color="#070d22" stop-opacity=".5"/><stop offset="1" stop-color="#04060f" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowR" cx="88%%" cy="8%%" r="55%%"><stop offset="0" stop-color="#4a1050" stop-opacity=".55"/><stop offset="1" stop-color="#04060f" stop-opacity="0"/></radialGradient>
  <linearGradient id="title" x1="0" x2="1"><stop offset="0" stop-color="#22e6ff"/><stop offset="1" stop-color="#ff4fd8"/></linearGradient>
  <linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1226"/><stop offset="1" stop-color="#060a17"/></linearGradient>
  <filter id="tglow" x="-10%%" y="-30%%" width="120%%" height="160%%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="sglow" x="-5%%" y="-5%%" width="110%%" height="110%%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="screen"><rect x="0" y="0" width="640" height="480"/></clipPath>
  <g id="sk" transform="scale(4)"><path d="%(full)s" fill="#f4f8ff"/></g>
  <style>.t{font-family:Menlo,'SF Mono',Monaco,monospace} .b{font-weight:bold}</style>
</defs>
<rect width="1280" height="640" fill="#04060f"/>
<rect width="1280" height="640" fill="url(#grid)" opacity=".55"/>
<rect width="1280" height="640" fill="url(#glowL)"/>
<rect width="1280" height="640" fill="url(#glowR)"/>

<g fill="#1b3358">%(pins)s</g>
<rect x="56" y="44" width="508" height="552" rx="22" fill="url(#panel)" stroke="#1f3a66" stroke-width="2"/>
<rect x="68" y="56" width="484" height="528" rx="14" fill="none" stroke="#12233f"/>

<rect x="%(sx)d" y="%(sy)d" width="460" height="345" fill="#000" stroke="#2b5490" stroke-width="2"/>
<g transform="translate(%(sx)d %(sy)d) scale(%(s).5f)" clip-path="url(#screen)" filter="url(#sglow)">%(tiles)s</g>
<text x="80" y="446" class="t b" font-size="12" fill="#22e6ff" letter-spacing="3">VGA 640 x 480 · 60 Hz</text><text x="540" y="446" class="t" font-size="11" fill="#5b6b8c" letter-spacing="2" text-anchor="end">25.175 MHz</text>
<line x1="80" y1="458" x2="540" y2="458" stroke="#1f3a66"/>

<g transform="translate(92 474) scale(2)"><path d="%(left)s" fill="#ff4fd8"/><path d="%(right)s" fill="#ff4fd8" fill-opacity=".16"/><path d="M24 -2V50" stroke="#22e6ff" stroke-width=".6" stroke-dasharray="2 1.5"/></g>
<text class="t b" font-size="13" letter-spacing="2"><tspan x="212" y="498" fill="#ffe1f8">ONLY HALF IS STORED</tspan></text>
<text class="t" font-size="12" letter-spacing="1.5" fill="#7c88a3"><tspan x="212" y="522">24 x 48 pixels as logic,</tspan><tspan x="212" y="542">mirrored about the centre line</tspan><tspan x="212" y="562">and shown at 4x</tspan></text>

<text x="624" y="138" class="t b" font-size="17" fill="#22e6ff" letter-spacing="5.5">TINY TAPEOUT · ttgf26e · MICRO TILE</text>
<path d="M564 196 H600 L624 172 H1232" fill="none" stroke="#1f3a66" stroke-width="2"/><circle cx="1238" cy="172" r="5" fill="none" stroke="#2b5490" stroke-width="2"/>
<text x="618" y="282" class="t b" font-size="92" fill="url(#title)" filter="url(#tglow)" opacity=".55"><tspan>Micro</tspan><tspan>Skulls</tspan></text>
<text x="618" y="282" class="t b" font-size="92"><tspan fill="#f4f8ff">Micro</tspan><tspan fill="url(#title)">Skulls</tspan></text>
<rect x="624" y="312" width="72" height="5" rx="2.5" fill="#22e6ff"/><rect x="704" y="312" width="24" height="5" rx="2.5" fill="#ff4fd8"/>
<text class="t" font-size="24" fill="#c3cde0"><tspan x="624" y="366">Skulls drifting across a VGA display,</tspan><tspan x="624" y="400">from a quarter of a tile.</tspan></text>
<text class="t b" font-size="15" letter-spacing="2"><tspan x="624" y="448" fill="#5b6b8c">PICTURE</tspan><tspan x="713" y="448" fill="#22e6ff">48 x 48</tspan><tspan x="812" y="448" fill="#5b6b8c">ROM</tspan><tspan x="860" y="448" fill="#ff4fd8">1152 BITS, ~100 GATES</tspan></text>
<text class="t b" font-size="15" letter-spacing="2"><tspan x="624" y="480" fill="#5b6b8c">MOVES</tspan><tspan x="695" y="480" fill="#22e6ff">LEFT / RIGHT · UP / DOWN</tspan></text>
<text class="t" font-size="10.5" letter-spacing="1.5" fill="#5b6b8c"><tspan x="624" y="502">NO POSITION REGISTER · NO ADDER · THE COUNTERS WAIT IN THE BLANKING</tspan></text>

<path d="M564 560 H636 L660 538 H1232" fill="none" stroke="#1f3a66" stroke-width="2"/><circle cx="1238" cy="538" r="5" fill="none" stroke="#2b5490" stroke-width="2"/>
<g class="t b" font-size="15" letter-spacing="1.5" text-anchor="middle">
  <rect x="624" y="562" width="176" height="36" rx="18" fill="#081a2c" stroke="#22e6ff" stroke-opacity=".6"/><text x="712" y="585" fill="#d9fbff">39 FLIP-FLOPS</text>
  <rect x="814" y="562" width="156" height="36" rx="18" fill="#081a2c" stroke="#22e6ff" stroke-opacity=".6"/><text x="892" y="585" fill="#d9fbff">~240 GATES</text>
  <rect x="984" y="562" width="100" height="36" rx="18" fill="#1c0a22" stroke="#ff4fd8" stroke-opacity=".6"/><text x="1034" y="585" fill="#ffe1f8">GF180</text>
</g>
<text x="1238" y="622" class="t" font-size="15" fill="#7c88a3" text-anchor="end" letter-spacing="2">Ken Pettit</text>
</svg>
""" % dict(full=runs(FULL), left=runs(FULL, 0, 24), right=runs(FULL, 24, 48), pins=pins, tiles=tiles, sx=SX, sy=SY, s=S)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "social-preview.svg")
open(out, "w").write(svg)
