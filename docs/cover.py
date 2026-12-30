"""cisco-isis-ecmp-lab README cover, 2560 x 1280 (same style as EdgeLock / CloudBridge / TradeHunt).

Regenerate:
    cd docs && python3 cover.py && rsvg-convert cover.svg -o cover.png
"""
import pathlib

OUT = pathlib.Path(__file__).with_name("cover.svg")
W, H = 2560, 1280
FONT = "Inter, Helvetica Neue, Helvetica, Arial, sans-serif"
CISCO, DIRECT, VIA, SW, GOLD = "#049fd9", "#22c55e", "#38bdf8", "#a78bfa", "#facc15"
VRF = "#fb923c"
MUTED, SOFT = "#8ea3c4", "#cdd7e6"
parts = []


def text(x, y, s, size, fill, weight=400, anchor="start", spacing=0, extra=""):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
                 f'text-anchor="{anchor}"{ls}{extra}>{s}</text>')


def box(x, y, w, h, stroke, fill, op=0.8, sw=4, rx=26, extra=""):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')


def link(d, color, width=7, dash="", op=1):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
                 f'stroke-opacity="{op}"{da}/>')


def label(cx, cy, s, color, size=24):
    w = size * len(s) * 0.55 + 40
    box(cx - w / 2, cy - 24, w, 48, color, "#0b1220", 0.95, 2.5, 24)
    text(cx, cy + size * 0.36, s, size, "#ffffff", 600, "middle")


def router(x, y, name, sub, color, fill):
    box(x, y, 320, 140, color, fill, 0.9)
    text(x + 160, y + 64, name, 40, "#ffffff", 700, "middle")
    text(x + 160, y + 106, sub, 24, "#b9cbe3", 400, "middle")


# ---------- background ----------
parts.append(f'<rect width="{W}" height="{H}" fill="#0b1220"/>')
parts.append(f'<rect width="{W}" height="{H}" fill="url(#gBg)"/>')
for x in range(0, W, 64):
    parts.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="#ffffff" stroke-opacity="0.025"/>')
for y in range(0, H, 64):
    parts.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#ffffff" stroke-opacity="0.025"/>')

# ---------- left: title block ----------
text(128, 160, "PHYSICAL CISCO LAB · IS-IS LEVEL 2 · ECMP", 34, MUTED, 700, spacing=5)
parts.append('<text x="122" y="350" font-size="164" font-weight="800" letter-spacing="-3">'
             '<tspan fill="#ffffff">IS-IS</tspan><tspan fill="url(#gTitle)" dx="44">ECMP</tspan></text>')
text(128, 452, "A two-hop path through R2 ties with", 48, SOFT)
text(128, 516, "<tspan font-weight='700' fill='#ffffff'>a direct link at cost 20.</tspan>", 48, SOFT)
text(128, 590, "Both next hops sit in R1's CEF table, built on", 38, MUTED)
text(128, 638, "real Cisco routers, plus a VRF-Lite overlap test.", 38, MUTED)
px = 128
for lbl, dot in (("3 × Cisco 1921", CISCO), ("Catalyst 3560", SW), ("IS-IS · CEF", DIRECT), ("VRF-Lite", VRF)):
    w = 24 * len(lbl) * 0.56 + 76
    box(px, 690, w, 64, "#33415c", "#121c30", 1, 2, 32)
    parts.append(f'<circle cx="{px + 32}" cy="722" r="8" fill="{dot}"/>')
    text(px + 50, 731, lbl, 25, SOFT, 500)
    px += w + 16
text(128, 830, "Jeevanandh Ravi · Network Engineer", 30, MUTED)

# ---------- right: topology ----------
parts.append(f'<circle cx="1960" cy="480" r="420" fill="url(#gGlow)"/>')

# links first so boxes sit on top
link("M1960,210 L1960,330", SW, 8, "18 12")                       # R2 - SW1 trunk
link("M1820,460 L1690,610", VIA, 8)                               # SW1 - R1 (VLAN 12)
link("M2100,460 L2230,610", VIA, 8)                               # SW1 - R3 (VLAN 23)
link("M1660,750 L1660,880 L2260,880 L2260,750", DIRECT, 8)        # R1 - R3 direct
link("M1500,680 L1440,680 L1440,140 L1800,140", VRF, 6, "14 12", 0.85)  # R1 - R2 VRF trunk

router(1800, 70, "R2", "Gi0/0.12 · Gi0/0.23", VIA, "#0f2a52")
box(1740, 330, 440, 130, SW, "#221a3d", 0.9)
text(1960, 390, "SW1 · Catalyst 3560", 36, "#ffffff", 700, "middle")
text(1960, 432, "VLAN 12 · VLAN 23 · trunk to R2", 24, "#d6ccf5", 400, "middle")
router(1500, 610, "R1", "10.255.0.1/32", CISCO, "#0c2a3d")
router(2100, 610, "R3", "10.255.0.3/32", CISCO, "#0c2a3d")

text(2000, 278, "dot1Q trunk", 24, "#d6ccf5", 600)
label(1640, 520, "VLAN 12 · cost 10", VIA)
label(2280, 520, "VLAN 23 · cost 10", VIA)
label(1960, 880, "direct Gi0/1 · cost 20", DIRECT)
label(1612, 140, "VRF trunk · VLAN 100 / 200", VRF, 22)

# the question, between R1 and R3
text(1960, 672, "2 next hops", 26, MUTED, 500, "middle")
text(1960, 722, "cost 20", 40, "#ffffff", 800, "middle")

# ---------- bottom: status cards ----------
cards = [
    (f'<tspan fill="{DIRECT}">2</tspan><tspan fill="{MUTED}" dx="18">paths</tspan>', "Equal cost in CEF",
     "direct + via R2, traffic share 1 each", DIRECT),
    (f'<tspan fill="{VIA}">src IP</tspan>', "Picks the next hop",
     "exact-route: Gi0/1 vs Gi0/0 to R3", VIA),
    (f'<tspan fill="{VRF}">2</tspan><tspan fill="{MUTED}" dx="18">VRFs</tspan>', "Same /30, two customers",
     "global table control: no replies", VRF),
    (f'<tspan fill="{GOLD}">Next</tspan>', "Failover timing",
     "no link-down captured yet", GOLD),
]
for i, (big, title, sub, color) in enumerate(cards):
    x = 128 + i * 584
    box(x, 1000, 556, 216, "#33415c", "#121c30", 1, 2, 24)
    parts.append(f'<rect x="{x + 24}" y="1000" width="120" height="6" rx="3" fill="{color}"/>')
    text(x + 36, 1094, big, 78, "#ffffff", 800)
    text(x + 36, 1152, title, 32, "#ffffff", 700)
    text(x + 36, 1192, sub, 25, "#9fb1cc", 400)

defs = f"""<defs>
<radialGradient id="gBg" cx="0.15" cy="0.1" r="0.9"><stop offset="0" stop-color="#16233d"/><stop offset="1" stop-color="#0b1220" stop-opacity="0"/></radialGradient>
<linearGradient id="gTitle" gradientUnits="userSpaceOnUse" x1="600" y1="0" x2="1100" y2="0"><stop offset="0" stop-color="{DIRECT}"/><stop offset="1" stop-color="{VIA}"/></linearGradient>
<radialGradient id="gGlow"><stop offset="0" stop-color="{CISCO}" stop-opacity="0.18"/><stop offset="1" stop-color="{CISCO}" stop-opacity="0"/></radialGradient>
</defs>"""
OUT.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
               f'font-family="{FONT}">{defs}{"".join(parts)}</svg>\n')
print("wrote", OUT)
