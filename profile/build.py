"""Gera os painéis SVG do perfil. Só usa a biblioteca padrão e o GitHub CLI.

python profile/build.py            atualiza tudo com os dados do GitHub
python profile/build.py --langs    recalcula também as linguagens (rodar no seu PC)
"""
import json
import math
import re
import random
from datetime import date
import subprocess
import sys
from pathlib import Path

USER = "pedronunesph"
DIR = Path(__file__).parent
W = 850
BG, LINE, WHITE, SKY, DIM = "#050816", "#1e2a5a", "#f4f7ff", "#9ccbff", "#7282b4"
CYAN, BLUE, VIOLET, PINK = "#22d3ee", "#2563eb", "#8b5cf6", "#ffffff"
SANS = "'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"
MONO = "'Cascadia Code',Consolas,Menlo,monospace"


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{extra}/>'


def text(x, y, s, size=14, fill=WHITE, weight=400, extra="", font=SANS):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" xml:space="preserve"{extra}>{s}</text>')


def svg(name, w, h, body, label):
    defs = (f'<defs><linearGradient id="neon" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/>'
            f'<stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>'
            f'<linearGradient id="title" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/>'
            f'<stop offset="1" stop-color="{CYAN}"/></linearGradient>'
            '<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="4" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    style = ("<style>.blink{animation:b 1s steps(1) infinite}.tw{animation:t 3s ease-in-out infinite}"
             ".flow{stroke-dasharray:140 700;animation:d 6s linear infinite}"
             ".grid{animation:g 2s linear infinite}"
             "@keyframes b{50%{opacity:0}}@keyframes t{50%{opacity:.25}}"
             "@keyframes d{to{stroke-dashoffset:-840}}@keyframes g{to{transform:translateY(14px)}}</style>")
    (DIR / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{label}">{defs}{style}{body}</svg>', encoding="utf-8")


def card(w, h):
    return (rect(1, 1, w - 2, h - 2, BG, 16, f' stroke="{LINE}" stroke-width="1.5"') +
            f'<path class="flow" d="M20 1.5H{w - 20}" stroke="url(#neon)" stroke-width="3" fill="none"/>')


def panel(name, h, title, body, label):
    head = rect(26, 22, 4, 18, "url(#neon)", 2) + text(40, 37, title, 16, WHITE, 700, ' letter-spacing="2"')
    svg(name, W, h, card(W, h) + head + body, label)


def header():
    h = 340
    rnd = random.Random(7)
    b = [card(W, h)]
    for i in range(70):
        b.append(f'<circle cx="{rnd.randrange(14, W - 14)}" cy="{rnd.randrange(14, 220)}" r="{rnd.choice([.8, 1, 1.5])}" '
                 f'fill="{SKY}"' + (f' class="tw" style="animation-delay:-{rnd.random() * 3:.1f}s"' if i % 3 == 0 else "") + "/>")
    # chão em perspectiva
    b.append('<clipPath id="floor"><rect x="2" y="254" width="846" height="84"/></clipPath><g clip-path="url(#floor)" opacity=".55">')
    for x in range(-800, 1700, 90):
        b.append(f'<path d="M425 214L{x} 340" stroke="{BLUE}"/>')
    b.append('<g class="grid">' + "".join(f'<path d="M0 {y}H850" stroke="{BLUE}"/>' for y in range(240, 340, 14)) + "</g></g>")
    # montanhas de Minas em linhas neon
    for d, color in [("M2 254L120 196L190 230L300 176L410 254", VIOLET), ("M300 254L450 200L520 232L640 168L760 236L848 206", CYAN)]:
        b.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" opacity=".7" filter="url(#glow)"/>')
    b.append(text(44, 84, "PEDRO SOARES", 52, "url(#title)", 800, ' letter-spacing="3"'))
    b.append(text(46, 118, "TI + Ciência da Computação", 21, SKY, 600))
    b.append(text(46, 146, "PHP  •  PROTHEUS  •  ORACLE  •  WEB", 13, CYAN, 600, ' letter-spacing="3"'))
    # Cruzeiro do Sul: cinco estrelas de cinco pontas
    for i, (x, y, r) in enumerate([(700, 50, 23), (645, 106, 21), (766, 98, 22), (730, 146, 12), (706, 200, 26)]):
        pts = " ".join(f"{x + (r if k % 2 == 0 else r * .4) * math.sin(k * math.pi / 5):.1f},"
                       f"{y - (r if k % 2 == 0 else r * .4) * math.cos(k * math.pi / 5):.1f}" for k in range(10))
        b.append(f'<polygon class="tw" style="animation-delay:-{i * .6:.1f}s" points="{pts}" fill="#ffffff" filter="url(#glow)"/>')
    b.append(rect(34, 282, 420, 36, "#0a1030", 10, f' stroke="{LINE}"'))
    b.append(text(50, 305, "> Uai! Você chegou no meu perfil.", 14, WHITE, 400, "", MONO))
    b.append(rect(322, 292, 8, 16, CYAN, 1, ' class="blink"'))
    svg("header.svg", W, h, "".join(b), "Pedro Soares: TI, Ciência da Computação, PHP, Protheus e Oracle. Constelação do Cruzeiro do Sul")


def perfil():
    lines = [[("User Function ", VIOLET), ("Pedro()", WHITE)],
             [("    Local cCidade := ", SKY), ('"Minas Gerais"', CYAN)],
             [("    Local cCurso  := ", SKY), ('"Ciência da Computação - UCB"', CYAN)],
             [("    Local aStack  := ", SKY), ('{"PHP", "AdvPL", "Oracle"}', CYAN)],
             [("    Local cTime   := ", SKY), ('"Cruzeiro"', CYAN)],
             [("    Local lAprendendo := ", SKY), (".T.", PINK)],
             [("Return", VIOLET)]]
    b = []
    for n, parts in enumerate(lines):
        y = 76 + n * 25
        b.append(text(30, y, str(n + 1), 13, DIM, font=MONO))
        spans = "".join(f'<tspan fill="{c}">{s}</tspan>' for s, c in parts)
        b.append(f'<text x="62" y="{y}" font-family="{MONO}" font-size="14" xml:space="preserve">{spans}</text>')
    panel("perfil.svg", 250, "PERFIL.PRW", "".join(b), "Perfil em código AdvPL")


def social():
    for name, label in [("linkedin", "LinkedIn"), ("instagram", "Instagram")]:
        svg(f"{name}.svg", 150, 40,
            rect(1.5, 1.5, 147, 37, BG, 19, ' stroke="url(#neon)" stroke-width="2"') +
            text(75, 25, label, 14, WHITE, 700, ' text-anchor="middle"'), label)


def gql(query):
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"],
                         capture_output=True, check=True, encoding="utf-8").stdout
    return json.loads(out)["data"]["user"]


CAL = "contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday date}}}"


def github_panels():
    u = gql('{user(login:"%s"){createdAt followers{totalCount} contributionsCollection{%s}}}' % (USER, CAL))
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    items = [(str(cal["totalContributions"]), "contribuições"),
             (str(sum(d["contributionCount"] > 0 for d in days)), "dias ativos"),
             (str(u["followers"]["totalCount"]), "seguidores"), (u["createdAt"][:4], "no GitHub desde")]
    b = []
    for i, (value, label) in enumerate(items):
        x = i * 214
        mid = ' text-anchor="middle"'
        b.append(rect(x + 1, 1, 206, 98, BG, 14, f' stroke="{LINE}" stroke-width="1.5"'))
        b.append(text(x + 104, 54, value, 38, "url(#title)", 800, mid))
        b.append(text(x + 104, 80, label, 13, SKY, 600, mid))
    svg("numeros.svg", W, 100, "".join(b), ", ".join(f"{v} {l}" for v, l in items))

    year = int(days[-1]["date"][:4])
    calendar("calendario.svg", cal, "MEU ANO EM CÓDIGO", year, "no último ano")
    past = list(range(year - 1, int(u["createdAt"][:4]) - 1, -1))
    def block(y, file, total, attr=""):
        return (f'<details name="ano"{attr}>\n<summary><kbd>&nbsp;&nbsp;<b>{y}</b>&nbsp;&nbsp;</kbd>&nbsp; {total} contribuições</summary>\n<br>\n'
                f'<img src="./profile/{file}" width="100%" alt="Contribuições em {y}" />\n</details>\n')

    blocks = [block(year, "calendario.svg", cal["totalContributions"], " open")]
    for y in past:
        old = gql('{user(login:"%s"){contributionsCollection(from:"%d-01-01T00:00:00Z",to:"%d-12-31T23:59:59Z"){%s}}}'
                  % (USER, y, y, CAL))["contributionsCollection"]["contributionCalendar"]
        calendar(f"calendario-{y}.svg", old, "MEU ANO EM CÓDIGO", y, f"em {y}")
        blocks.append(block(y, f"calendario-{y}.svg", old["totalContributions"]))
    readme = DIR.parent / "README.md"
    text_md = readme.read_text(encoding="utf-8")
    text_md = re.sub(r"(<!--anos-->\n).*?(<!--/anos-->)", lambda m: m[1] + "".join(blocks) + m[2], text_md, flags=re.S)
    readme.write_text(text_md, encoding="utf-8")


def calendar(name, cal, title, year, period):
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    top = max(d["contributionCount"] for d in days) or 1
    shades = ["#141b36", "#1e40af", "#2f80ff", "#22d3ee", "#ffffff"]
    months = "Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez".split()
    x0, y0, step = 62, 96, 14
    b = [text(824, 37, str(year), 22, CYAN, 800, ' text-anchor="end"'),
         text(30, 68, f'{cal["totalContributions"]} contribuições {period}', 19, WHITE, 700)]
    for dia, row in [("Seg", 1), ("Qua", 3), ("Sex", 5)]:
        b.append(text(28, y0 + row * step + 10, dia, 11, DIM))
    last_month, last_x = None, -99
    for x, week in enumerate(cal["weeks"]):
        first = date.fromisoformat(week["contributionDays"][0]["date"])
        px = x0 + x * step
        if first.month != last_month and x < len(cal["weeks"]) - 1:
            short = x == 0 and any(date.fromisoformat(w["contributionDays"][0]["date"]).month != first.month
                                   for w in cal["weeks"][1:3])
            if px - last_x >= 30 and not short:
                label = months[first.month - 1]
                if first.month == 1:
                    label += f" {first.year % 100}"
                b.append(text(px, y0 - 9, label, 11, SKY))
                last_x = px
            last_month = first.month
        for d in week["contributionDays"]:
            n = d["contributionCount"]
            level = 0 if n == 0 else min(4, 1 + int(n / top * 4))
            b.append(rect(px, y0 + d["weekday"] * step, 11, 11, shades[level], 3))
    b.append(text(676, 216, "Menos", 11, DIM))
    for i, c in enumerate(shades):
        b.append(rect(718 + i * 15, 206, 11, 11, c, 3))
    b.append(text(796, 216, "Mais", 11, DIM))
    panel(name, 232, title, "".join(b), f"Calendário de contribuições {period}")


def stack():
    items = [("PHP", "back-end", "#8b8cf6"), ("AdvPL / TLPP", "ERP", "#38bdf8"), ("TOTVS Protheus", "ERP", "#22d3ee"),
             ("Oracle SQL", "banco de dados", "#f87171"), ("Python", "automação", "#facc15"),
             ("PowerShell", "automação", "#60a5fa"), ("JavaScript", "front-end", "#fde047"),
             ("HTML5", "front-end", "#fb923c"), ("CSS3", "front-end", "#a78bfa"),
             ("Git", "versionamento", "#f97360"), ("GitHub", "versionamento", "#e2e8f0"),
             ("GSAP + Leaflet", "animação e mapas", "#4ade80")]
    b = []
    for i, (name, kind, color) in enumerate(items):
        x, y = 26 + (i % 4) * 202, 58 + (i // 4) * 76
        b.append(rect(x, y, 192, 64, "#0b1130", 12, f' stroke="{color}" stroke-width="1.5" stroke-opacity=".75"'))
        b.append(f'<circle class="tw" style="animation-delay:-{i * .25}s" cx="{x + 20}" cy="{y + 32}" r="6" fill="{color}" filter="url(#glow)"/>')
        b.append(text(x + 38, y + 30, name, 15, WHITE, 700) + text(x + 38, y + 49, kind, 11, DIM))
    panel("stack.svg", 296, "STACK", "".join(b), "Stack: " + ", ".join(n for n, _, _ in items))


def fetch_langs():
    repos = gql('{user(login:"%s"){repositories(first:100,ownerAffiliations:OWNER,isFork:false)'
                "{nodes{languages(first:10){edges{size node{name}}}}}}}" % USER)["repositories"]["nodes"]
    total = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            name = {"xBase": "AdvPL"}.get(e["node"]["name"], e["node"]["name"])
            total[name] = total.get(name, 0) + e["size"]
    s = sum(total.values())
    top = sorted(total.items(), key=lambda kv: -kv[1])[:4]
    data = [[k, round(v * 100 / s)] for k, v in top]
    data.append(["OUTRAS", 100 - sum(p for _, p in data)])
    (DIR / "langs.json").write_text(json.dumps(data), encoding="utf-8")


def linguagens():
    data = json.loads((DIR / "langs.json").read_text(encoding="utf-8"))
    colors = [CYAN, BLUE, VIOLET, PINK, DIM]
    b, x = ['<clipPath id="bar"><rect x="30" y="58" width="790" height="16" rx="8"/></clipPath><g clip-path="url(#bar)">'], 30
    for (_, pct), color in zip(data, colors):
        b.append(rect(x, 58, round(pct * 7.9, 1) + 1, 16, color))
        x = round(x + pct * 7.9, 1)
    b.append("</g>")
    for i, ((name, pct), color) in enumerate(zip(data, colors)):
        cx = 34 + i * 160
        b.append(f'<circle cx="{cx}" cy="100" r="5" fill="{color}"/>' + text(cx + 14, 105, f"{name.title() if name == 'OUTRAS' else name} {pct}%", 14, WHITE, 600))
    panel("linguagens.svg", 128, "LINGUAGENS", "".join(b), ", ".join(f"{n} {p}%" for n, p in data))


if __name__ == "__main__":
    if "--langs" in sys.argv:
        fetch_langs()
    header(), perfil(), social(), stack(), linguagens(), github_panels()
    print("ok")
