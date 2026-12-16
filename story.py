"""写真と説明文で読ませる「ストーリー型」のデザイン。原稿に "style": "story" がある投稿で使う。"""
import base64, html
from common import CONFIG, ROOT

e = html.escape
CSS = """
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#f7efe8;color:#4d3f33;
font-family:'Noto Sans CJK JP',sans-serif;line-height:1.7;word-break:auto-phrase;font-feature-settings:'palt'}
.sf{font-family:'Noto Serif CJK JP',serif;font-weight:700}.photo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.veil{position:absolute;inset:0;background:linear-gradient(#faf3ed 0%,#faf3edcc 30%,#faf3ed33 50%,#faf3ed00 66%,#faf3ed00 88%,#faf3edb3 97%)}
.page{position:absolute;inset:0;padding:96px 84px 130px;display:flex;flex-direction:column}
.eyebrow{font-size:42px;font-weight:700;color:#b4545f;border-left:8px solid #b4545f;padding-left:22px;line-height:1.3}
.title{font-size:112px;line-height:1.34;margin-top:36px}.title .key{color:#b4545f;font-size:150px;line-height:1.25}
.sub{font-size:44px;font-weight:700;margin-top:26px}
.head{display:flex;align-items:center;gap:28px;color:#b4545f;font-size:68px;line-height:1.35}
.head .no{font-size:130px;line-height:.9;font-weight:400}.msg{font-size:48px;font-weight:700;line-height:1.55;margin-top:26px}
.pic{margin-top:38px;width:912px;height:430px;border-radius:20px;object-fit:cover;object-position:50% 12%;flex:none}
.point .pic{height:560px}
.txt{font-size:42px;margin-top:36px;line-height:1.75}
ul{list-style:none;padding:0;margin-top:34px;display:flex;flex-direction:column;gap:20px}
li{font-size:45px;font-weight:700;line-height:1.45;display:flex;gap:22px;align-items:flex-start}li::before{content:"";flex:none;width:20px;height:20px;border-radius:50%;background:#d98a8c;margin-top:23px}
.intro .page{justify-content:center;padding-bottom:150px}.intro p{font-size:52px;line-height:1.95}.intro p+p{margin-top:52px}.intro em{font-style:normal;font-weight:700;color:#b4545f}
.sumrow{display:flex;align-items:center;gap:36px;background:#fff;border-radius:22px;padding:26px 30px}.sumrow img{width:230px;height:190px;object-fit:cover;border-radius:14px}
.sumrow b{display:block;font-size:50px;color:#b4545f;line-height:1.4}.sumrow span{font-size:40px;line-height:1.5}.sum{display:flex;flex-direction:column;gap:26px;margin-top:44px}
.doctor{background:#fff}.doctor .head{font-size:74px}.box{background:#f9e9e6;border-radius:22px;padding:22px 44px 48px;margin-top:44px}
.btn{align-self:flex-start;margin-top:34px;background:#b4545f;color:#fff;font-size:42px;font-weight:700;padding:20px 36px;border-radius:18px}
.foot{position:absolute;left:84px;right:84px;bottom:48px;display:flex;justify-content:space-between;font-size:30px;font-weight:700;color:#8a7464}.cover .foot{color:#4d3f33}
"""


def pic(post, name):
    f = ROOT / "photos" / f"{post['id']}{name}.jpg"
    return "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode()


def mark(t):
    """**強調** を色文字にする"""
    out = e(t).split("**")
    return "".join(f"<em>{x}</em>" if i % 2 else x for i, x in enumerate(out))


def pages(post):
    n, brand, c = len(post["slides"]) + 2, e(CONFIG["brand"]), post["cover"]
    foot = lambda i: f'<div class="foot"><span>{brand}</span><span>{"" if i == n else f"{i}/{n}　次へ →"}</span></div>'
    key = c.get("highlight", 0)
    title = "<br>".join(f'<span class="{"key" if i == key else ""}">{e(t)}</span>' for i, t in enumerate(c["title"]))
    yield "cover", (f'<img class="photo" src="{pic(post, "")}"><div class="veil"></div><div class="page"><div class="eyebrow">{e(c["eyebrow"])}</div>'
                    f'<div class="title sf">{title}</div><div class="sub">{e(c["sub"])}</div></div>{foot(1)}')
    for i, s in enumerate(post["slides"], 2):
        k = s["kind"]
        if k == "intro":
            body = "".join(f"<p>{mark(t)}</p>" for t in s["points"])
        else:
            no = f'<span class="no">{s["no"]}</span>' if s.get("no") else ""
            body = f'<div class="head sf">{no}<span>{e(s["heading"])}</span></div>'
            if s.get("lead"):
                body += f'<div class="msg">{e(s["lead"])}</div>'
            if k == "summary":
                body += '<div class="sum">' + "".join(
                    f'<div class="sumrow"><img src="{pic(post, f"-{j}")}"><div><b>{e(t.split("：")[0])}</b><span>{e(t.split("：")[1])}</span></div></div>' for j, t in enumerate(s["points"], 1)) + "</div>"
            else:
                lis = "<ul>" + "".join(f"<li><span>{e(t)}</span></li>" for t in s["points"]) + "</ul>" if s["points"] else ""
                if s.get("photo"):
                    body += f'<img class="pic" src="{pic(post, "-" + str(s["photo"]))}">'
                if k == "doctor":
                    body += f'<div class="box">{lis}</div>'
                    lis = ""
                body += lis + (f'<div class="txt">{e(s["body"])}</div>' if s.get("body") else "")
        yield k, f'<div class="page">{body}</div>{foot(i)}'
    yield "cover", (f'<img class="photo" src="{pic(post, "")}"><div class="veil"></div><div class="page"><div class="eyebrow">あとで見返せるように</div>'
                    f'<div class="title sf" style="font-size:92px">保存して、<br>できることから</div><div class="sub">くわしい記事と商品は、{brand}で</div>'
                    f'<div class="btn">プロフィールのリンクから</div></div><div class="foot"><span>一般的な情報です。気になる症状がある方は医療機関へ</span></div>')
