"""投稿用イラスト(SVG)。すべてこの仕組みのために描いた独自の図柄。"""
INK = "#453826"
PALETTES = {  # bg:表紙の地色 / soft:淡い色 / mid:主役の色 / deep:文字・線 / pop:差し色
    "rose":  dict(bg="#f2d3d0", soft="#fbeae6", mid="#d98a8c", deep="#a1454f", pop="#f3b562"),
    "sage":  dict(bg="#d3dfcd", soft="#edf2e6", mid="#8cab83", deep="#4c6b48", pop="#f0a58c"),
    "honey": dict(bg="#f7deb2", soft="#fdf2dc", mid="#e3a552", deep="#8f5a1c", pop="#d98a8c"),
    "sky":   dict(bg="#cfe0e6", soft="#eaf2f4", mid="#7fa9b8", deep="#35626f", pop="#f3b562"),
    "plum":  dict(bg="#e2d3e2", soft="#f5edf4", mid="#ae86ad", deep="#6f4670", pop="#f0a58c"),
}


def bubble(x, y, r, o=.95):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o}"/>'
            f'<path d="M{x-r*.6} {y-r*.15}A{r*.62} {r*.62} 0 0 1 {x-r*.1} {y-r*.6}" stroke="#e7dcd6" stroke-width="{max(3,r*.09)}" fill="none" stroke-linecap="round"/>')


def foam(x, y, s=1):
    b = [(-190, 0, 80), (-90, -40, 100), (30, -20, 110), (150, -30, 90), (230, 15, 66), (-30, 40, 110), (110, 45, 100), (-140, 50, 80)]
    return "".join(bubble(x + a * s, y + c * s, r * s, 1) for a, c, r in b)


def pump(x, y, p, s=1, fill=None):
    """y は底。ポンプボトル"""
    f = fill or p["mid"]
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-22 -440h44v60h-44z" fill="{INK}" opacity=".85"/>'
            f'<path d="M-30 -490h70q14 0 14 14v36h-84z" fill="#fff"/><path d="M-30 -486h-74q-26 0 -26 26v16h26v-8h74z" fill="#fff"/>'
            f'<rect x="-62" y="-388" width="124" height="44" rx="10" fill="#fff"/>'
            f'<path d="M-112 -290q0 -58 58 -58h108q58 0 58 58v256q0 34 -34 34h-156q-34 0 -34 -34z" fill="{f}"/>'
            f'<path d="M-112 -290q0 -58 58 -58h22q-44 6 -44 58v290h-2q-34 0 -34 -34z" fill="#fff" opacity=".28"/>'
            f'<rect x="-66" y="-232" width="132" height="132" rx="8" fill="#fff" opacity=".94"/>'
            f'<path d="M0 -200q34 40 34 60a34 34 0 0 1 -68 0q0 -20 34 -60z" fill="{f}"/></g>')


def dropper(x, y, p, s=1, fill=None):
    f = fill or p["pop"]
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-24 -330q0 -60 24 -60t24 60v40h-48z" fill="{INK}" opacity=".85"/>'
            f'<rect x="-42" y="-296" width="84" height="54" rx="8" fill="#fff"/>'
            f'<path d="M-84 -190q0 -52 52 -52h64q52 0 52 52v162q0 28 -28 28h-112q-28 0 -28 -28z" fill="{f}"/>'
            f'<path d="M-84 -120h168v92q0 28 -28 28h-112q-28 0 -28 -28z" fill="{INK}" opacity=".12"/>'
            f'<path d="M-62 -186q0 -32 28 -34v190h-28z" fill="#fff" opacity=".35"/></g>')


def jar(x, y, p, s=1, fill=None):
    f = fill or p["soft"]
    return (f'<g transform="translate({x} {y}) scale({s})"><rect x="-130" y="-196" width="260" height="66" rx="16" fill="{p["deep"]}"/>'
            f'<path d="M-118 -130h236v92q0 38 -38 38h-160q-38 0 -38 -38z" fill="{f}"/><rect x="-60" y="-96" width="120" height="50" rx="6" fill="{p["mid"]}" opacity=".7"/></g>')


def leaf(x, y, p, s=1, rot=0, n=5, color=None):
    c = color or p["deep"]
    out = f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M0 0Q14 -170 0 -{n*76+30}" stroke="{c}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    for i in range(n):
        yy = -60 - i * 74
        k = 1 - i * .1
        for d in (1, -1):
            out += f'<path transform="translate(5 {yy}) scale({d*k} {k})" d="M0 0Q30 -78 118 -84Q104 -8 0 0z" fill="{c}" opacity="{.92 if d > 0 else .72}"/>'
    return out + f'<path transform="translate(2 -{n*76+10})" d="M0 0Q-34 -54 0 -104Q34 -54 0 0z" fill="{c}"/></g>'


def flower(x, y, p, s=1, color="#fff"):
    pet = "".join(f'<ellipse cx="0" cy="-48" rx="32" ry="50" transform="rotate({a})" fill="{color}"/>' for a in range(0, 360, 60))
    return f'<g transform="translate({x} {y}) scale({s})">{pet}<circle r="24" fill="{p["pop"]}"/></g>'


def towels(x, y, p, s=1):
    out = f'<g transform="translate({x} {y}) scale({s})">'
    for i, c in enumerate((p["mid"], "#fff", p["pop"])):
        yy = -84 * (i + 1)
        out += (f'<rect x="{-170+i*8}" y="{yy}" width="{340-i*16}" height="78" rx="36" fill="{c}"/>'
                f'<path d="M{-120+i*8} {yy+40}h{236-i*16}" stroke="{INK}" opacity=".16" stroke-width="5" stroke-linecap="round"/>')
    return out + "</g>"


def calendar(x, y, p, s=1):
    cells = "".join(f'<rect x="{-138+c*58}" y="{-206+r*56}" width="42" height="40" rx="8" fill="{p["mid"] if (r, c) in ((1, 1), (1, 2), (1, 3), (1, 4)) else p["soft"]}"/>' for r in range(3) for c in range(5))
    return (f'<g transform="translate({x} {y}) scale({s})"><rect x="-176" y="-330" width="352" height="330" rx="26" fill="#fff"/>'
            f'<path d="M-176 -304q0 -26 26 -26h300q26 0 26 26v66h-352z" fill="{p["deep"]}"/><g stroke="{INK}" stroke-width="13" stroke-linecap="round"><path d="M-90 -352v46M90 -352v46"/></g>{cells}</g>')


def pouch(x, y, p, s=1):
    return (f'<g transform="translate({x} {y}) scale({s})"><rect x="-128" y="-346" width="200" height="180" rx="14" fill="#fff" transform="rotate(-7 -28 -250)"/>'
            f'<rect x="-88" y="-322" width="120" height="30" rx="8" fill="{p["mid"]}" transform="rotate(-7 -28 -250)"/>'
            f'<path d="M-214 -236h428l20 196q4 40 -36 40h-396q-40 0 -36 -40z" fill="{p["pop"]}"/><path d="M-214 -236h428l4 40h-436z" fill="{INK}" opacity=".15"/>'
            f'<path d="M-190 -216h340" stroke="#fff" stroke-width="7" stroke-dasharray="14 10"/><path d="M150 -226l44 46" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
            f'<g transform="translate(0 -100) scale(.75)">{flower(0, 0, p)}</g></g>')


def pad(x, y, p, s=1, rot=0):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M-70 -56q-90 -10 -90 56t90 56h140q90 10 90 -56t-90 -56z" fill="{p["mid"]}"/>'
            f'<rect x="-84" y="-212" width="168" height="424" rx="84" fill="#fff"/><rect x="-52" y="-166" width="104" height="332" rx="52" fill="{p["soft"]}" stroke="{p["mid"]}" stroke-width="5" stroke-dasharray="13 11"/>'
            f'<circle cx="-128" r="13" fill="#fff"/><circle cx="128" r="13" fill="#fff"/></g>')


def lens(x, y, p, s=1):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M74 74L176 176" stroke="{INK}" stroke-width="32" stroke-linecap="round"/><circle r="104" fill="#fff" opacity=".9"/>'
            f'<circle r="104" fill="none" stroke="{INK}" stroke-width="18"/><g stroke="{p["deep"]}" stroke-width="12" stroke-linecap="round"><path d="M-52 -34h104M-52 2h76M-52 38h92"/></g></g>')


def line(x, y, p, s=1):
    """物干しロープと布"""
    def cloth(cx, c, w):
        return (f'<path d="M{cx-w/2} 18h{w}v180q-{w/4} 22 -{w/2} 0t-{w/2} 0z" fill="{c}"/><path d="M{cx-w/2+20} 4v34M{cx+w/2-20} 4v34" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>')
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-620 -20Q0 50 620 -20" stroke="{INK}" stroke-width="6" fill="none"/>'
            f'{cloth(-250, "#fff", 190)}{cloth(0, p["mid"], 210)}{cloth(250, p["pop"], 180)}</g>')


def scene(name, p):
    """表紙の下半分(1080x620)"""
    ground = f'<ellipse cx="540" cy="640" rx="900" ry="205" fill="{p["soft"]}"/>'
    sun = f'<circle cx="790" cy="300" r="250" fill="#fff" opacity=".42"/>'
    b = {
        "wash": sun + leaf(945, 560, p, .95, 14) + pump(760, 568, p, 1.08) + foam(350, 455, .9) + bubble(150, 300, 42) + bubble(500, 320, 30) + bubble(590, 220, 50) + bubble(330, 250, 22),
        "oil": sun + leaf(215, 566, p, 1, -10) + dropper(690, 566, p, 1.18) + jar(430, 570, p, 1.05, "#fff") + flower(905, 500, p, .95) + flower(985, 385, p, .55),
        "items": sun + pump(250, 566, p, .98) + jar(520, 572, p, .95, "#fff") + dropper(740, 566, p, 1.05) + leaf(945, 566, p, .9, 12) + bubble(400, 240, 26) + bubble(610, 260, 34),
        "towel": sun + towels(330, 566, p, 1.15) + pump(700, 566, p, .98) + leaf(930, 566, p, .95, 12) + flower(330, 262, p, .62),
        "breeze": sun + line(540, 210, p, 1.08) + leaf(110, 560, p, .6, -14, 4) + leaf(970, 560, p, .62, 14, 4) + flower(400, 548, p, .6) + flower(690, 560, p, .5),
        "pouch": sun + leaf(170, 566, p, .95, -12) + pouch(530, 570, p, 1.15) + flower(900, 500, p, .95) + bubble(850, 260, 30) + bubble(930, 330, 20),
        "label": sun + leaf(170, 566, p, .95, -12) + pump(440, 566, p, 1.08) + lens(690, 330, p, 1.15) + flower(930, 530, p, .7),
        "pad": sun + pad(360, 340, p, 1.0, -16) + pad(680, 350, p, 1.0, 12) + flower(905, 520, p, .8) + leaf(110, 560, p, .6, -14, 4),
        "calendar": sun + leaf(180, 566, p, .95, -12) + calendar(540, 566, p, 1.25) + flower(890, 500, p, .95) + flower(985, 400, p, .5),
    }
    return f'<svg viewBox="0 0 1080 620" width="1080" height="620">{ground}<g transform="translate(43 0) scale(.92)">{b[name]}</g></svg>'


SCENES = ["wash", "oil", "items", "towel", "breeze", "pouch", "label", "pad", "calendar"]


def small(name, p):
    """本文スライドの右下に置く小さな絵"""
    b = {"wash": foam(175, 190, .5) + bubble(70, 70, 24) + bubble(270, 60, 18), "oil": dropper(170, 270, p, .62),
         "items": jar(170, 270, p, .9, "#fff"), "towel": towels(170, 270, p, .8), "breeze": leaf(170, 280, p, .5), "pouch": pouch(170, 270, p, .6),
         "label": lens(150, 130, p, .8), "pad": pad(170, 150, p, .56, 20), "calendar": calendar(170, 275, p, .66)}
    return f'<svg viewBox="0 0 340 280" width="400" height="330">{b[name]}</svg>'
