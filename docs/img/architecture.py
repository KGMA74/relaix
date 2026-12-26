"""Draws Relaix's architecture as an animated SVG, in a light and a dark theme.

usage: python3 docs/img/architecture.py docs/img
Writes architecture-light.svg and architecture-dark.svg. The motion is SMIL (it
plays inside an <img>, as GitHub shows a README's pictures); a reader who asked
for less motion gets the still drawing.
"""
import sys
from html import escape as esc

W, H = 1280, 760
LOOP = 9  # seconds for one message's round trip

THEMES = {
    "light": dict(
        bg="#F6F4EF", card="#FFFFFF", stroke="#DDD8CD", ink="#1B1A17", sub="#66625A", lane="#A39E93",
        plane="#FBFAF7", plane_stroke="#C9C4B8", chip="#F1EEE7", chip_stroke="#D6D1C6",
        edge="#8F8A80", ok="#1D6B45", ok_soft="#E6F0EA", info="#2C5A8A", info_soft="#E5ECF4",
        warn="#8F5A00", warn_soft="#F5ECDD", danger="#B3261E", danger_soft="#F6E4E2", dot_glow="0.18",
    ),
    "dark": dict(
        bg="#121210", card="#1B1B18", stroke="#2F2E2A", ink="#E9E6DF", sub="#9C978C", lane="#6E6A62",
        plane="#161614", plane_stroke="#3D3C37", chip="#23231F", chip_stroke="#34332E",
        edge="#77736A", ok="#62C08D", ok_soft="#16261D", info="#7FB0E0", info_soft="#15202B",
        warn="#E0A840", warn_soft="#2A2114", danger="#F2786C", danger_soft="#2C1715", dot_glow="0.28",
    ),
}


def card(x, y, w, h, title, sub=None, accent=None, mono_sub=False, cls="card"):
    title, sub = esc(title), esc(sub) if sub else sub
    bar = f'<rect x="{x}" y="{y}" width="3" height="{h}" fill="{accent}"/>' if accent else ""
    s = f'<text x="{x + 16}" y="{y + 44}" class="s{" mono" if mono_sub else ""}">{sub}</text>' if sub else ""
    return (f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" class="{cls}"/>{bar}'
            f'<text x="{x + 16}" y="{y + 25}" class="t">{title}</text>{s}</g>')


def chip(x, y, text, w=None):
    w = w or 14 + len(text) * 6.7
    text = esc(text)
    return (f'<g><rect x="{x}" y="{y}" width="{w}" height="20" rx="3" class="chip"/>'
            f'<text x="{x + 7}" y="{y + 14}" class="ct">{text}</text></g>')


def label(x, y, text, cls="lbl", anchor="start"):
    text = esc(text)
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{text}</text>'


def step(x, y, n, colour):
    return (f'<g><circle cx="{x}" cy="{y}" r="9" fill="{colour}"/>'
            f'<text x="{x}" y="{y + 4}" class="num" text-anchor="middle">{n}</text></g>')


def traveller(path, start, end, colour, r=5):
    """A dot that runs along `path` between `start` and `end` seconds of the loop, hidden otherwise."""
    a, b = start / LOOP, end / LOOP
    eps = 0.004
    return f'''<g class="flow">
    <circle r="{r + 5}" fill="{colour}" opacity="0">
      <animateMotion dur="{LOOP}s" repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1" keyTimes="0;{a:.4f};{b:.4f};1" calcMode="linear"/>
      <animate attributeName="opacity" dur="{LOOP}s" repeatCount="indefinite" values="0;0;{{glow}};{{glow}};0;0" keyTimes="0;{a:.4f};{a + eps:.4f};{b - eps:.4f};{b:.4f};1"/>
    </circle>
    <circle r="{r}" fill="{colour}" opacity="0">
      <animateMotion dur="{LOOP}s" repeatCount="indefinite" path="{path}" keyPoints="0;0;1;1" keyTimes="0;{a:.4f};{b:.4f};1" calcMode="linear"/>
      <animate attributeName="opacity" dur="{LOOP}s" repeatCount="indefinite" values="0;0;1;1;0;0" keyTimes="0;{a:.4f};{a + eps:.4f};{b - eps:.4f};{b:.4f};1"/>
    </circle>
  </g>'''


def pulse(cx, cy, colour, begin):
    return f'''<circle class="flow" cx="{cx}" cy="{cy}" r="4" fill="none" stroke="{colour}" stroke-width="1.5" opacity="0">
    <animate attributeName="r" values="4;13" dur="2.4s" begin="{begin}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.8;0" dur="2.4s" begin="{begin}s" repeatCount="indefinite"/>
  </circle>'''


def draw(t):
    out = []
    add = out.append
    add(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d"
  font-family="IBM Plex Sans, Segoe UI, -apple-system, Helvetica, Arial, sans-serif">
  <title id="t">Relaix architecture</title>
  <desc id="d">Your application, the operator dashboard and AI assistants call gatewayd, the Go control plane, over REST and MCP.
The scheduler picks a ready phone, the hub pushes the job down the gRPC stream the phone opened, and the phone sends the SMS
or dials the USSD code through its SIM. Results, heartbeats and received SMS come back on the same stream; signed webhooks
go back to your application. A phone whose SMS fail one after another is set aside, then tried again. PostgreSQL keeps jobs,
devices, rules and received SMS.</desc>
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{t['edge']}"/></marker>
    <marker id="arrowok" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{t['ok']}"/></marker>
    <marker id="arrowinfo" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{t['info']}"/></marker>
    <style>
      .card {{ fill: {t['card']}; stroke: {t['stroke']}; stroke-width: 1.2; }}
      .plane {{ fill: {t['plane']}; stroke: {t['plane_stroke']}; stroke-width: 1.2; stroke-dasharray: 6 4; }}
      .chip {{ fill: {t['chip']}; stroke: {t['chip_stroke']}; stroke-width: 1; }}
      .t {{ font-size: 14px; font-weight: 600; fill: {t['ink']}; }}
      .tb {{ font-size: 18px; font-weight: 600; fill: {t['ink']}; font-family: IBM Plex Mono, Consolas, Menlo, monospace; }}
      .s {{ font-size: 11.5px; fill: {t['sub']}; }}
      .mono, .ct {{ font-family: IBM Plex Mono, Consolas, 'Cascadia Mono', Menlo, monospace; }}
      .ct {{ font-size: 11px; fill: {t['sub']}; }}
      .lane {{ font-size: 11px; font-weight: 600; letter-spacing: 1.4px; fill: {t['lane']}; font-family: IBM Plex Mono, Consolas, Menlo, monospace; }}
      .lbl {{ font-size: 11px; fill: {t['sub']}; }}
      .num {{ font-size: 11px; font-weight: 700; fill: {t['card']}; font-family: IBM Plex Mono, Consolas, Menlo, monospace; }}
      .edge {{ stroke: {t['edge']}; stroke-width: 1.5; fill: none; marker-end: url(#arrow); }}
      .stream {{ stroke: {t['ok']}; stroke-width: 2.2; fill: none; }}
      .streamflow {{ stroke: {t['ok']}; stroke-width: 2.2; fill: none; stroke-dasharray: 4 10; animation: march 1.2s linear infinite; }}
      .inbound {{ stroke: {t['info']}; stroke-width: 1.5; fill: none; marker-end: url(#arrowinfo); stroke-dasharray: 5 4; }}
      .hook {{ stroke: {t['ok']}; stroke-width: 1.5; fill: none; marker-end: url(#arrowok); stroke-dasharray: 5 4; }}
      @keyframes march {{ to {{ stroke-dashoffset: -28; }} }}
      @media (prefers-reduced-motion: reduce) {{ .flow {{ display: none; }} .streamflow {{ animation: none; }} }}
    </style>
  </defs>
  <rect width="{W}" height="{H}" rx="14" fill="{t['bg']}"/>''')

    # Title
    add(f'''<g transform="translate(36 30)">
    <rect width="34" height="34" fill="none" stroke="{t['ink']}" stroke-width="1.5"/>
    <path d="M8 26V14M26 26V9M8 14l9 6 9-11" fill="none" stroke="{t['ink']}" stroke-width="2" stroke-linecap="square"/>
  </g>
  <text x="84" y="52" class="tb">relaix</text>
  <text x="84" y="70" class="s">Android phones as SMS and USSD nodes, driven by a Go control plane</text>''')

    # Lanes
    add(label(36, 118, "CALLERS", "lane"))
    add(label(330, 118, "GATEWAYD — GO CONTROL PLANE", "lane"))
    add(label(960, 118, "ANDROID FLEET", "lane"))

    # Callers
    add(card(36, 132, 236, 66, "Your application", "REST · signed webhooks", t["info"]))
    add(card(36, 214, 236, 66, "Operator dashboard", "/ui · live updates (SSE)", t["info"]))
    add(card(36, 296, 236, 66, "AI assistant", "MCP · /mcp · OAuth or key", t["info"]))

    # Control plane
    add(f'<rect x="318" y="132" width="586" height="452" rx="8" class="plane"/>')
    add(chip(338, 150, "/api/v1"))
    add(chip(404, 150, "/mcp"))
    add(chip(452, 150, "/ui"))
    add(chip(492, 150, "/api/v1/events"))
    add(card(338, 184, 250, 66, "REST API", "keys · scopes · validation"))
    add(card(338, 270, 250, 66, "Scheduler", "1 s tick · rules · caps · SIMs"))
    add(card(338, 356, 250, 76, "Hub", "actor goroutine · liveness"))
    add(f'<rect x="354" y="404" width="148" height="20" rx="3" fill="{t["danger_soft"]}" stroke="{t["danger"]}" stroke-width="0.8"/>'
        f'<text x="361" y="418" class="ct" style="fill:{t["danger"]}">breaker: set aside</text>')
    add(card(632, 184, 252, 66, "Callback watcher", "HMAC-signed · retried"))
    add(card(632, 270, 252, 66, "Automation library", "templates · {key} values"))
    add(card(632, 356, 252, 76, "gRPC server", "bidi stream per phone", t["ok"]))
    add(f'<rect x="648" y="404" width="160" height="20" rx="3" fill="{t["ok_soft"]}" stroke="{t["ok"]}" stroke-width="0.8"/>'
        f'<text x="655" y="418" class="ct" style="fill:{t["ok"]}">device → server only</text>')
    add(card(338, 470, 546, 90, "PostgreSQL", None))
    add(chip(354, 512, "jobs & timeline"))
    add(chip(474, 512, "devices & rules"))
    add(chip(594, 512, "received SMS"))
    add(chip(702, 512, "accounts & keys"))
    add(label(354, 546, "keyset paging · goose migrations · one instance today (hub in process)"))

    # Fleet
    phones = [(948, 132, "Phone A", "Orange · SIM 1 + 2", "ok", "ready"),
              (948, 236, "Phone B", "Moov Africa", "ok", "ready"),
              (948, 340, "Phone C", "Telecel", "danger", "set aside 2 min")]
    for x, y, name, carrier, tone, state in phones:
        add(card(x, y, 272, 86, name, carrier, t[tone]))
        add(f'<rect x="{x + 16}" y="{y + 56}" width="{12 + len(state) * 6.8}" height="18" rx="3" '
            f'fill="{t[tone + "_soft"]}" stroke="{t[tone]}" stroke-width="0.8"/>'
            f'<text x="{x + 22}" y="{y + 69}" class="ct" style="fill:{t[tone]}">{state}</text>')
        # SIM glyph
        add(f'<g transform="translate({x + 228} {y + 16})"><rect width="26" height="34" rx="4" fill="none" stroke="{t["sub"]}" stroke-width="1.3"/>'
            f'<rect x="7" y="13" width="12" height="12" rx="1.5" fill="none" stroke="{t["sub"]}" stroke-width="1.1"/></g>')
    add(card(948, 470, 272, 90, "Carrier network", "SMS · USSD menus · mobile money"))
    add(label(964, 546, "recipients · *144# · OrangeMoney…"))

    # Edges: callers -> API
    add('<path d="M272 165 C305 165 305 210 338 212" class="edge"/>')
    add('<path d="M272 247 C305 247 310 222 338 222" class="edge"/>')
    add('<path d="M272 329 C310 329 310 232 338 232" class="edge"/>')
    # API -> scheduler -> hub
    add('<path d="M463 250 V270" class="edge"/>')
    add('<path d="M463 336 V356" class="edge"/>')
    # hub <-> grpc
    add('<path d="M588 394 H632" class="edge"/>')
    # stream: phones dial out to gRPC
    for y in (175, 279, 383):
        d = f"M948 {y} C915 {y} 915 394 884 394"
        add(f'<path d="{d}" class="stream" opacity="0.35"/>')
        add(f'<path d="{d}" class="streamflow" opacity="0.9"/>')
    # phone A -> carrier (SMS out), carrier -> phone B (received)
    add(f'<path d="M1220 165 H1238 V470" class="edge"/>')
    add(f'<path d="M1258 515 V289 H1224" class="inbound"/>')
    add(f'<path d="M1220 515 H1258" class="inbound" style="marker-end: none"/>')
    # callback -> app (webhook)
    add('<path d="M758 184 V100 H154 V128" class="hook"/>')
    # db
    add('<path d="M463 432 V470" class="edge"/>')
    add('<path d="M758 250 V270" class="edge" opacity="0"/>')

    # Step markers
    add(step(300, 150, 1, t["info"]))
    add(step(916, 300, 2, t["ok"]))
    add(step(610, 384, 3, t["ok"]))
    add(step(1238, 440, 4, t["ink"]))
    add(step(1258, 400, 5, t["info"]))
    add(step(758, 140, 6, t["ok"]))
    add(label(778, 96, "signed webhooks: sms.delivered, sms.received…"))

    # Motion: one message's round trip, then a received SMS
    out_ = []
    path_app_api = "M272 165 C305 165 305 210 338 212"
    path_api_sch = "M463 250 V270"
    path_sch_hub = "M463 336 V356"
    path_hub_grpc = "M588 394 H632"
    path_grpc_a = "M884 394 C915 394 915 175 948 175"
    path_a_carrier = "M1220 165 H1238 V470"
    path_a_grpc = "M948 175 C915 175 915 394 884 394"
    path_grpc_cb = "M758 356 V250"
    path_cb_app = "M758 184 V100 H154 V128"
    path_carrier_b = "M1220 515 H1258 V289 H1224"
    path_b_grpc = "M948 279 C915 279 915 394 884 394"
    for p, s, e, c in [
        (path_app_api, 0.0, 0.9, t["info"]),
        (path_api_sch, 0.9, 1.3, t["info"]),
        (path_sch_hub, 1.3, 1.7, t["info"]),
        (path_hub_grpc, 1.7, 2.1, t["ok"]),
        (path_grpc_a, 2.1, 3.0, t["ok"]),
        (path_a_carrier, 3.0, 4.0, t["ink"]),
        (path_a_grpc, 4.0, 4.9, t["ok"]),
        (path_grpc_cb, 4.9, 5.5, t["ok"]),
        (path_cb_app, 5.5, 6.6, t["ok"]),
        (path_carrier_b, 6.0, 7.0, t["info"]),
        (path_b_grpc, 7.0, 7.9, t["info"]),
    ]:
        out_.append(traveller(p, s, e, c).replace("{glow}", t["dot_glow"]))
    add("\n".join(out_))

    # Heartbeats on the phones that are up
    add(pulse(1022, 197, t["ok"], 0))
    add(pulse(1022, 301, t["ok"], 0.8))

    add(label(36, 618, "HOW A MESSAGE TRAVELS", "lane"))
    legend = [
        (t["info"], "1  your app calls the REST API (or an assistant, the MCP server)"),
        (t["ok"], "2  each phone dials out and holds one gRPC stream: no public IP, no port to open"),
        (t["ok"], "3  the scheduler picks a ready phone and SIM; the hub pushes the job down that stream"),
        (t["ink"], "4  the phone sends the SMS or dials the USSD code through its SIM"),
        (t["info"], "5  results, heartbeats and received SMS come back up the same stream"),
        (t["ok"], "6  the callback watcher posts signed webhooks to your app, retried until acknowledged"),
    ]
    for i, (c, text) in enumerate(legend):
        col, row = i % 2, i // 2
        x, y = 36 + col * 610, 644 + row * 26
        add(f'<rect x="{x}" y="{y - 9}" width="10" height="10" fill="{c}"/>')
        add(label(x + 18, y, text))
    add("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    outdir = sys.argv[1]
    for name, theme in THEMES.items():
        with open(f"{outdir}/architecture-{name}.svg", "w") as f:
            f.write(draw(theme))
    print("written")
