"""Animated SVGs for the walkthrough (SMIL animations; GitHub plays them inline).

Regenerate:
    cd docs && python3 animations.py
Writes anim-control-plane.svg, anim-ecmp.svg, anim-dot1q.svg and anim-vrf.svg.
Every value shown comes from the console output in evidence/ or the configs in configs/.
Set DEBUG=1 to render every element visible (for checking layout with rsvg-convert).
"""
import os
import pathlib

HERE = pathlib.Path(__file__).parent
DEBUG = os.environ.get("DEBUG") == "1"
FONT = "Inter, -apple-system, Segoe UI, Helvetica, Arial, sans-serif"
MONO = "IBM Plex Mono, SFMono-Regular, Menlo, Consolas, monospace"
BG, LINE, MUTED, TEXT = "#0b1220", "#33415c", "#9fb1cc", "#cdd7e6"
CISCO, DIRECT, VIA, SW, VRF, GOLD, BAD = "#049fd9", "#22c55e", "#38bdf8", "#a78bfa", "#fb923c", "#facc15", "#ef4444"
EPS = 0.001


def svg(w, h, body):
    grid = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#fff" stroke-opacity="0.025"/>'
                   for x in range(0, w, 48))
    grid += "".join(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#fff" stroke-opacity="0.025"/>'
                    for y in range(0, h, 48))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}"><rect width="{w}" height="{h}" rx="18" fill="{BG}"/>{grid}{body}</svg>\n')


def t(x, y, s, size, fill=TEXT, weight=400, anchor="start", mono=False):
    fam = f' font-family="{MONO}"' if mono else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{fam}>{s}</text>')


def rect(x, y, w, h, stroke, fill, op=0.85, sw=3, rx=16):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" fill-opacity="{op}" '
            f'stroke="{stroke}" stroke-width="{sw}"/>')


def line(d, color, width=6, dash="", op=1.0):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-linejoin="round" stroke-opacity="{op}"{da}/>')


def show(start, end, dur):
    """Opacity: visible from start to end (seconds) in a loop of dur seconds."""
    if DEBUG:
        return ""
    a, b = start / dur, min(end / dur, 1 - 2 * EPS)
    return (f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{a:.4f};{a + EPS:.4f};{b:.4f};{b + EPS:.4f};1" dur="{dur}s" repeatCount="indefinite"/>')


def timed(start, end, dur, inner):
    return f'<g opacity="{1 if DEBUG else 0}">{show(start, end, dur)}{inner}</g>'


def mover(path, start, end, dur, inner):
    """Move a group along path between start and end seconds; hidden otherwise."""
    a, b = start / dur, end / dur
    motion = (f'<animateMotion path="{path}" keyPoints="0;0;1;1" keyTimes="0;{a:.4f};{b:.4f};1" '
              f'calcMode="linear" dur="{dur}s" repeatCount="indefinite"/>')
    return f'<g opacity="{1 if DEBUG else 0}">{motion}{show(start, end, dur)}{inner}</g>'


def dot(color, r=10):
    return f'<circle r="{r}" fill="{color}" stroke="#fff" stroke-width="2"/>'


def pill(text, color, w, dy=0, dx=0, size=16):
    return (f'<g transform="translate({dx},{dy})">{rect(-w / 2, -18, w, 36, color, BG, 0.95, 2.5, 18)}'
            f'{t(0, 6, text, size, "#fff", 700, "middle", mono=True)}</g>')


def box(x, y, w, h, title, sub, color, fill, tsize=22, ssize=15):
    return (rect(x, y, w, h, color, fill) + t(x + w / 2, y + h / 2 - 4, title, tsize, "#fff", 700, "middle")
            + t(x + w / 2, y + h / 2 + 22, sub, ssize, "#b9cbe3", 400, "middle"))


def header(title, sub):
    return t(40, 52, title, 26, "#fff", 700) + t(40, 84, sub, 17, MUTED)


# ------------------------------------------------------------------ 1. control plane to CEF
def control_plane():
    D = 12.0
    b = [header("From hellos to hardware: how R1 ended up with two next hops",
                "The IS-IS control plane builds the routing table; CEF turns it into the forwarding table.")]
    stages = [
        ("1  Adjacency", ["IS-IS hellos on", "point-to-point links", "R2 · Gi0/0 · UP", "R3 · Gi0/1 · UP"], CISCO),
        ("2  Link-state DB", ["each router floods", "its LSP (Level 2)", "every router holds", "the same map"], SW),
        ("3  SPF", ["shortest-path tree", "direct: 20", "via R2: 10 + 10 = 20", "→ a tie"], GOLD),
        ("4  RIB", ["10.255.0.3/32", "[115/20] via 10.0.13.2", "[115/20] via 10.0.12.2", "traffic share 1 : 1"], VIA),
        ("5  CEF / FIB", ["per-destination", "sharing", "nexthop Gi0/0", "nexthop Gi0/1"], DIRECT),
    ]
    W, G, X0, Y0, H = 252, 30, 50, 120, 230
    for i, (title, rows, color) in enumerate(stages):
        x = X0 + i * (W + G)
        b.append(rect(x, Y0, W, H, LINE, "#121c30", 1, 2))
        lit = rect(x, Y0, W, H, color, color, 0.10, 3.5)
        b.append(timed(i * 1.6 + 0.3, D - 0.3, D, lit))
        b.append(t(x + 20, Y0 + 40, title, 21, "#fff", 700))
        b.append(f'<rect x="{x + 20}" y="{Y0 + 54}" width="70" height="4" rx="2" fill="{color}"/>')
        for j, r in enumerate(rows):
            mono = i >= 3 or (i == 2 and j in (1, 2)) or (i == 0 and j >= 2)
            b.append(t(x + 20, Y0 + 96 + j * 30, r, 15.5, TEXT, 500 if mono else 400, mono=mono))
        if i < 4:
            ax = x + W + 4
            b.append(f'<path d="M{ax},{Y0 + H / 2} l{G - 10},0" stroke="{MUTED}" stroke-width="3" '
                     f'marker-end="url(#arr)" fill="none"/>')
            b.append(mover(f"M{x + W - 10},{Y0 + H / 2} L{x + W + G + 10},{Y0 + H / 2}",
                           i * 1.6 + 1.0, i * 1.6 + 1.9, D, dot(stages[i + 1][2], 7)))
    # metric comparison
    y = 395
    b.append(t(50, y, "Why I changed the metrics", 20, "#fff", 700))
    rows = [
        ("Default: every link 10", [("direct", 10, DIRECT, 0.95), ("via R2", 20, VIA, 0.95)], "direct wins alone · R2 path idle", BAD),
        ("My design: direct 20", [("direct", 20, DIRECT, 0.95), ("via R2", 20, VIA, 0.95)], "tie at 20 · both paths installed", DIRECT),
    ]
    PX = 15
    for k, (label, bars, verdict, vcol) in enumerate(rows):
        yy = y + 30 + k * 85
        inner = t(50, yy + 26, label, 17, TEXT, 600)
        for m, (name, cost, col, op) in enumerate(bars):
            by = yy + m * 30
            inner += t(330, by + 19, name, 14, MUTED, 500, "end")
            inner += f'<rect x="345" y="{by + 4}" width="{cost * PX}" height="20" rx="5" fill="{col}" fill-opacity="{op}"/>'
            if name == "via R2":
                inner += f'<line x1="{345 + 10 * PX}" y1="{by + 4}" x2="{345 + 10 * PX}" y2="{by + 24}" stroke="{BG}" stroke-width="3"/>'
            inner += t(345 + cost * PX + 10, by + 20, str(cost), 15, "#fff", 700, mono=True)
        inner += t(1060, yy + 32, verdict, 18, vcol, 700)
        b.append(inner if k == 0 else timed(7.5, D - 0.2, D, inner))
    defs = (f'<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" '
            f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{MUTED}"/></marker></defs>')
    return svg(1480, 600, defs + "".join(b))


# ------------------------------------------------------------------ 2. ECMP and CEF hashing
def topo(b, r2=(560, 115), sw=(540, 245)):
    """R1, R2, SW1, R3 and their links (shared by the ECMP view)."""
    b.append(line("M190,440 L190,520 L1130,520 L1130,440", DIRECT, 7))
    b.append(line("M300,365 L540,300", VIA, 7))
    b.append(line("M780,300 L1020,365", VIA, 7))
    b.append(line("M660,245 L660,195", SW, 7, "12 10"))
    b.append(box(560, 115, 200, 80, "R2", "Gi0/0.12 · Gi0/0.23", VIA, "#0f2a52", 22, 14))
    b.append(box(540, 245, 240, 80, "SW1 · Catalyst 3560", "VLAN 12 · VLAN 23", SW, "#221a3d", 19, 14))
    b.append(box(80, 330, 220, 110, "R1", "10.255.0.1", CISCO, "#0c2a3d"))
    b.append(box(1020, 330, 220, 110, "R3", "10.255.0.3", CISCO, "#0c2a3d"))
    b.append(pill("Gi0/1 · cost 20", DIRECT, 190, 520, 660, 15))
    b.append(pill("VLAN 12 · cost 10", VIA, 200, 300, 395, 15))
    b.append(pill("VLAN 23 · cost 10", VIA, 200, 300, 925, 15))


def ecmp():
    D = 13.0
    b = [header("Same destination, different source: CEF picks the path per flow",
                "Three real lookups on R1 (show ip cef exact-route). Both paths cost 20, so a hash of the addresses decides.")]
    topo(b)
    b.append(t(660, 425, "both paths cost 20", 17, MUTED, 600, "middle"))
    direct = "M190,440 L190,520 L1130,520 L1130,440"
    via = "M300,365 L540,300 L650,285 L650,195 L670,195 L670,285 L780,300 L1020,365"
    looks = [
        ("10.255.0.1", "Gi0/1", "direct", direct, DIRECT, 0.3, 3.6),
        ("10.0.12.1", "Gi0/0", "via R2", via, VIA, 4.4, 8.2),
        ("10.0.13.1", "Gi0/0", "via R2", via, VIA, 9.0, 12.6),
    ]
    # results panel
    b.append(rect(1262, 120, 196, 300, LINE, "#121c30", 1, 2, 14))
    b.append(t(1280, 152, "source → exit", 15, MUTED, 700))
    for k, (src, port, name, path, col, s, e) in enumerate(looks):
        b.append(mover(path, s, e - 0.4, D, dot(col, 11)))
        cmd = t(40, 578, f"R1# show ip cef exact-route {src} 10.255.0.3", 17, "#fff", 600, mono=True)
        res = t(700, 578, f"→ {port} ({name})", 17, col, 700, mono=True)
        b.append(timed(s, e, D, cmd + res))
        row = (t(1280, 196 + k * 74, src, 15.5, "#fff", 600, mono=True)
               + t(1280, 222 + k * 74, f"→ {port} {name}", 15, col, 700, mono=True))
        b.append(timed(e - 0.5, D - 0.15, D, row))
    b.append(t(1280, 404, "repeat: same answer", 13.5, MUTED, 500))
    return svg(1480, 600, "".join(b))


# ------------------------------------------------------------------ 3. router-on-a-stick
def dot1q():
    D = 13.0
    b = [header("Router-on-a-stick: one cable to R2 carries two networks",
                "A packet from R1 to R3 through R2. Watch the 802.1Q tag change on the trunk.")]
    b.append(line("M300,365 L590,365", VIA, 7))
    b.append(line("M890,365 L1180,365", VIA, 7))
    b.append(line("M740,320 L740,190", SW, 9, "14 10"))
    b.append(box(600, 110, 280, 80, "R2 · Gi0/0", ".12 → 10.0.12.2   ·   .23 → 10.0.23.1", VIA, "#0f2a52", 21, 14))
    b.append(box(590, 320, 300, 90, "SW1 · Catalyst 3560", "access 12 · trunk 12, 23 · access 23", SW, "#221a3d", 20, 14))
    b.append(box(80, 320, 220, 90, "R1 · Gi0/0", "10.0.12.1/30", CISCO, "#0c2a3d", 21, 15))
    b.append(box(1180, 320, 220, 90, "R3 · Gi0/0", "10.0.23.2/30", CISCO, "#0c2a3d", 21, 15))
    b.append(t(445, 400, "Fa0/1 · access VLAN 12", 14.5, MUTED, 600, "middle"))
    b.append(t(1035, 400, "Fa0/3 · access VLAN 23", 14.5, MUTED, 600, "middle"))
    b.append(t(760, 262, "Fa0/2 · 802.1Q trunk", 14.5, MUTED, 600))
    steps = [
        ("M300,365 L590,365", 0.3, 2.4, "untagged", VIA, -34, 0,
         "1  R1 sends a normal Ethernet frame. SW1 port Fa0/1 places it in VLAN 12."),
        ("M720,320 L720,190", 2.8, 4.6, "tag 12", SW, 0, -86,
         "2  On the trunk, SW1 adds an 802.1Q tag 12, so R2 knows which network it came from."),
        ("M740,150 L740,150", 4.6, 6.6, "route 12 → 23", GOLD, -64, 0,
         "3  Subinterface Gi0/0.12 receives it. R2 routes it out Gi0/0.23 (a Layer 3 hop)."),
        ("M760,190 L760,320", 6.8, 8.6, "tag 23", SW, 0, 86,
         "4  Back down the same cable with tag 23. SW1 switches it inside VLAN 23."),
        ("M890,365 L1180,365", 9.0, 11.2, "untagged", VIA, -34, 0,
         "5  SW1 port Fa0/3 removes the tag. R3 receives a normal frame."),
    ]
    for path, s, e, tag, col, dy, dx, text in steps:
        b.append(mover(path, s, e - 0.05, D, dot(col, 9) + pill(tag, col, 150 if len(tag) < 9 else 190, dy, dx, 15)))
        b.append(timed(s, e + (0.4 if e < 11 else 0), D, t(40, 500, text, 19, "#fff", 600)))
    note = ("Both VLANs share R2's one port and one trunk: equal IS-IS cost, but a shared 100 Mb/s "
            "bottleneck and a single point of failure.")
    b.append(timed(11.2, D - 0.15, D, t(40, 500, note, 18, GOLD, 600)))
    b.append(t(40, 560, "interface GigabitEthernet0/0.12 · encapsulation dot1Q 12 · ip address 10.0.12.2 255.255.255.252",
               15, MUTED, 500, mono=True))
    return svg(1480, 600, "".join(b))


# ------------------------------------------------------------------ 4. VRF-Lite
def vrf():
    D = 14.0
    b = [header("VRF-Lite: two customers, the same IP addresses, no conflict",
                "R1 and R2 each hold three routing tables. The VLAN and VRF decide which customer a packet belongs to.")]

    def router(x, name, ip):
        g = rect(x, 115, 330, 400, LINE, "#121c30", 1, 2, 18)
        g += t(x + 165, 150, name, 22, "#fff", 700, "middle")
        g += rect(x + 20, 170, 290, 100, VIA, "#0f2a52", 0.9, 2.5, 12)
        g += t(x + 40, 202, "VRF TEST · Vlan100", 17, "#fff", 700)
        g += t(x + 40, 234, ip, 17, VIA, 600, mono=True)
        g += t(x + 40, 258, "customer A", 14, MUTED)
        g += rect(x + 20, 290, 290, 100, VRF, "#3a2410", 0.9, 2.5, 12)
        g += t(x + 40, 322, "VRF CUSTOMER-B · Vlan200", 17, "#fff", 700)
        g += t(x + 40, 354, ip, 17, VRF, 600, mono=True)
        g += t(x + 40, 378, "customer B", 14, MUTED)
        g += rect(x + 20, 410, 290, 84, LINE, "#0b1220", 0.9, 2, 12)
        g += t(x + 40, 442, "global table", 17, "#fff", 700)
        g += t(x + 40, 470, "control: should not reach", 15, MUTED, 500)
        return g

    b.append(router(70, "R1", "172.16.0.1/30"))
    b.append(router(1080, "R2", "172.16.0.2/30"))
    b.append(line("M400,220 L1080,220", VIA, 7))
    b.append(line("M400,340 L1080,340", VRF, 7))
    b.append(t(740, 205, "VLAN 100 (tag 100)", 15, VIA, 700, "middle"))
    b.append(t(740, 325, "VLAN 200 (tag 200)", 15, VRF, 700, "middle"))
    b.append(t(740, 448, "one HWIC-4ESW trunk · Fa0/0/0 ↔ Fa0/0/0", 15, MUTED, 600, "middle"))
    # TEST: ping out and back
    b.append(mover("M400,220 L1080,220", 0.3, 1.8, D, dot(VIA)))
    b.append(mover("M1080,220 L400,220", 1.9, 3.4, D, dot(VIA, 8)))
    b.append(timed(3.4, D - 0.15, D, pill("TEST 10/10", VIA, 150, 260, 740, 15)))
    # CUSTOMER-B: ARP first, then the ping
    b.append(mover("M400,340 L1080,340", 3.8, 5.3, D, pill("ARP: who has .2?", VRF, 200, 0, 0, 14)))
    b.append(mover("M1080,340 L400,340", 5.4, 6.9, D, pill("ARP reply", VRF, 140, 0, 0, 14)))
    b.append(mover("M400,340 L1080,340", 7.1, 8.4, D, dot(VRF)))
    b.append(mover("M1080,340 L400,340", 8.5, 9.8, D, dot(VRF, 8)))
    b.append(timed(9.8, D - 0.15, D, pill("CUSTOMER-B 9/10", VRF, 200, 375, 740, 15)))
    b.append(timed(3.8, 7.1, D, t(740, 560, "First CUSTOMER-B probe timed out while ARP resolved; the next nine replied.", 17, "#fff", 600, "middle")))
    # global table: nowhere to go
    b.append(mover("M330,452 L420,452", 10.2, 11.0, D, dot(BAD)))
    b.append(timed(11.0, D - 0.15, D, pill("global 0/5 ✗", BAD, 160, 495, 500, 15)))
    b.append(timed(10.2, D - 0.15, D, t(740, 560, "From the global table, 172.16.0.2 is unreachable (0/5): the control test fails, as it should.", 17, "#fff", 600, "middle")))
    return svg(1480, 600, "".join(b))


# ------------------------------------------------------------------ 5. rack view
def rack():
    D = 12.0
    b = [header("The rack: what is cabled to what",
                "Schematic front view. Port names and cables match the lab; unit order and port positions are illustrative.")]
    RX, RW, Y0, U, GAP, N = 150, 760, 125, 70, 32, 5
    H = N * (U + GAP)
    b.append(rect(RX - 30, Y0 - 20, RW + 60, H + 14, LINE, "#0e1626", 1, 2, 10))
    for x in (RX - 18, RX + RW + 6):
        b.append(f'<rect x="{x}" y="{Y0 - 12}" width="12" height="{H - 2}" rx="3" fill="#1b2740"/>')
        for k in range(13):
            b.append(f'<circle cx="{x + 6}" cy="{Y0 + 8 + k * 38}" r="2.6" fill="#33415c"/>')
    ports, trays = {}, {}

    def unit(i, name, model, color, layout, soon=False):
        y = Y0 + i * (U + GAP)
        trays[name] = y + U
        dash = ' stroke-dasharray="10 8"' if soon else ""
        b.append(f'<rect x="{RX}" y="{y}" width="{RW}" height="{U}" rx="8" fill="#141f36" '
                 f'fill-opacity="{0.45 if soon else 1}" stroke="{color}" stroke-width="2.5"{dash}/>')
        b.append(f'<rect x="{RX}" y="{y}" width="8" height="{U}" rx="4" fill="{color}" fill-opacity="{0.4 if soon else 1}"/>')
        b.append(t(RX + 24, y + 32, name, 20, "#fff" if not soon else MUTED, 700))
        b.append(t(RX + 24, y + 54, model, 13.5, MUTED, 500))
        for label, px, kind in layout:
            cx, cy = RX + px, y + 46
            if kind == "plate":
                b.append(f'<rect x="{cx}" y="{y + 8}" width="{label}" height="{U - 16}" rx="5" fill="none" stroke="#33415c" stroke-width="1.5"/>')
                continue
            fill = "#0b1220" if kind != "con" else "#1e293b"
            b.append(f'<rect x="{cx - 15}" y="{cy - 11}" width="30" height="22" rx="3" fill="{fill}" stroke="#4b5b78" stroke-width="1.5"/>')
            b.append(t(cx, y + 24, label, 10.5, MUTED, 500, "middle", mono=True))
            ports[(name, label)] = (cx, cy)
            if kind == "used" and not soon:
                d = 0.5 + (px % 7) * 0.13
                anim = "" if DEBUG else f'<animate attributeName="opacity" values="1;0.2;1" dur="{d:.2f}s" repeatCount="indefinite"/>'
                b.append(f'<rect x="{cx + 9}" y="{cy - 9}" width="4" height="4" rx="1" fill="{DIRECT}">{anim}</rect>')

    def rtr(kind):
        base = [("CON", 300, "con"), ("Gi0/0", 360, "used"), ("Gi0/1", 410, "used" if kind != "r2" else "port")]
        if kind == "r3":
            return base + [(190, 482, "plate")]
        return base + [(190, 482, "plate"), ("0/0/0", 510, "used"), ("0/0/1", 552, "port"),
                       ("0/0/2", 594, "port"), ("0/0/3", 636, "port")]

    sw_ports = [("CON", 300, "con")] + [(f"Fa0/{k}", 340 + k * 44, "used" if k <= 3 else "port") for k in range(1, 9)]
    unit(0, "SW1", "Catalyst 3560-8PC", SW, sw_ports)
    unit(1, "R1", "Cisco 1921 · HWIC-4ESW", CISCO, rtr("r1"))
    unit(2, "R2", "Cisco 1921 · HWIC-4ESW", CISCO, rtr("r2"))
    unit(3, "R3", "Cisco 1921", CISCO, rtr("r3"))
    unit(4, "FW", "FortiGate 40F · next", "#64748b", [], soon=True)
    b.append(t(RX + 482 + 95, Y0 + 3 * (U + GAP) + 41, "empty HWIC slot", 12, "#4b5b78", 500, "middle"))

    cables = [  # a, b, color, lane, label
        (("R1", "Gi0/0"), ("SW1", "Fa0/1"), VIA, 0, "VLAN 12"),
        (("R2", "Gi0/0"), ("SW1", "Fa0/2"), SW, 1, "trunk 12, 23"),
        (("R3", "Gi0/0"), ("SW1", "Fa0/3"), VIA, 2, "VLAN 23"),
        (("R1", "Gi0/1"), ("R3", "Gi0/1"), DIRECT, 3, "direct · cost 20"),
        (("R1", "0/0/0"), ("R2", "0/0/0"), VRF, 4, "VRF trunk 100, 200"),
    ]
    for k, (pa, pb, col, lane, label) in enumerate(cables):
        (ax, ay), (bx, by) = ports[pa], ports[pb]
        ya, yb = trays[pa[0]] + 7 + lane * 5, trays[pb[0]] + 7 + lane * 5
        sx = RX + RW + 40 + lane * 16
        d = f"M{ax},{ay + 11} V{ya} H{sx} V{yb} H{bx} V{by + 11}"
        b.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="4.5" stroke-linejoin="round" stroke-opacity="0.95"/>')
        flow = "" if DEBUG else '<animate attributeName="stroke-dashoffset" from="0" to="-40" dur="1.4s" repeatCount="indefinite"/>'
        b.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity="0.5" stroke-width="1.6" stroke-dasharray="4 16">{flow}</path>')
        for (px, py) in ((ax, ay), (bx, by)):
            b.append(f'<circle cx="{px}" cy="{py}" r="6" fill="{col}"/>')
        ly = 160 + k * 48
        b.append(f'<rect x="1160" y="{ly - 12}" width="34" height="6" rx="3" fill="{col}"/>')
        b.append(t(1206, ly - 3, label, 15, "#fff", 600))
        b.append(t(1206, ly + 16, f"{pa[0]} {pa[1]} ↔ {pb[0]} {pb[1]}", 12.5, MUTED, 500, mono=True))
    # one USB console cable, moved between devices
    b.append(box(1160, 450, 280, 74, "MacBook", "one USB console cable", "#64748b", "#141f36", 18, 13))
    for k, dev in enumerate(["SW1", "R1", "R2", "R3"]):
        cx, cy = ports[(dev, "CON")]
        ty = trays[dev] + 30
        d = f"M1160,487 H{RX + RW + 135} V{ty} H{cx} V{cy + 11}"
        inner = (f'<path d="{d}" fill="none" stroke="#cbd5e1" stroke-width="3" stroke-dasharray="8 7" stroke-linejoin="round"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="6" fill="#cbd5e1"/>'
                 + t(1300, 548, f"console on {dev}", 14, "#cbd5e1", 600, "middle", mono=True))
        b.append(timed(k * D / 4, (k + 1) * D / 4 - 0.05, D, inner))
    return svg(1480, Y0 + H + 20, "".join(b))


if __name__ == "__main__":
    for name, fn in (("anim-rack", rack), ("anim-control-plane", control_plane), ("anim-ecmp", ecmp), ("anim-dot1q", dot1q), ("anim-vrf", vrf)):
        (HERE / f"{name}.svg").write_text(fn())
        print("wrote", name)
