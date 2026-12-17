"""写真と説明文で読ませる「ストーリー型」のデザイン。原稿に "style": "story" がある投稿で使う。"""
import base64, html
from common import CONFIG, ROOT

e = html.escape
CSS = """
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#f8f0e9;color:#4a3c31;
font-family:'Noto Sans CJK JP',sans-serif;line-height:1.7;word-break:auto-phrase;overflow-wrap:anywhere;font-feature-settings:'palt'}
.sf{font-family:'Noto Serif CJK JP',serif;font-weight:700}em{font-style:normal;font-weight:700;color:#b4545f}
.photo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.veil{position:absolute;inset:0;background:linear-gradient(#fbf5f0 0%,#fbf5f0cc 28%,#fbf5f026 48%,#fbf5f000 62%,#fbf5f000 88%,#fbf5f0cc 97%)}
.page{position:absolute;inset:0;padding:84px 78px 120px;display:flex;flex-direction:column}
.eyebrow{font-size:46px;font-weight:700;line-height:1.4}
.title{font-size:124px;line-height:1.16;margin-top:20px}.title .key{color:#b4545f;font-size:236px;line-height:1.14;letter-spacing:-.02em}
.sub{align-self:flex-start;font-size:42px;font-weight:700;margin-top:30px;background:#fffd;padding:12px 28px;border-radius:12px;line-height:1.5}
.half{position:absolute;left:0;top:0;width:1080px;height:640px;object-fit:cover;object-position:50% 30%}
.sheet{position:absolute;left:0;right:0;top:588px;bottom:0;background:#f8f0e9;border-radius:56px 56px 0 0;padding:52px 78px 0}
.no{position:absolute;right:70px;top:-118px;width:196px;height:196px;border-radius:50%;background:#b4545f;color:#fff;display:grid;place-items:center;font-size:128px;line-height:1;padding-bottom:14px}
.h{font-size:78px;line-height:1.3;color:#b4545f}.txt{font-size:42px;line-height:1.7;margin-top:18px}
.vs{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:34px}.vs div{border-radius:22px;padding:24px 28px 28px;font-size:41px;font-weight:700;line-height:1.45;background:#fff;min-height:196px}
.vs b{display:flex;align-items:center;gap:16px;font-size:40px;color:#b4545f;margin-bottom:8px}.vs svg{width:46px;height:46px}.vs .ng{background:#e9dfd7;color:#6f6155}.vs .ng b{color:#6f6155}
.intro .sheet{padding-top:62px}.intro p{font-size:49px;line-height:1.75}.intro p+p{margin-top:30px}
.list{margin-top:40px;background:#fff;border-radius:28px;padding:14px 44px}.list div{display:flex;align-items:center;gap:32px;padding:46px 0;font-size:48px;font-weight:700;line-height:1.4}.list div+div{border-top:3px dotted #dcc8bb}
.list i{flex:none;width:62px;height:62px;border:5px solid #b4545f;border-radius:14px}.list .w{display:block}
.strip{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:34px}.strip img{width:100%;height:260px;object-fit:cover;border-radius:20px}
.msg{font-size:46px;font-weight:700;line-height:1.55;margin-top:16px}ul{list-style:none;padding:0;margin-top:30px;display:flex;flex-direction:column;gap:18px}
li{background:#fff;border-radius:20px;padding:24px 34px;font-size:46px;font-weight:700;line-height:1.4}
.btn{align-self:flex-start;margin-top:26px;background:#b4545f;color:#fff;font-size:42px;font-weight:700;padding:20px 38px;border-radius:16px}
.tight .list div{font-size:42px;padding:36px 0}.tight .strip img{height:220px}.tight .msg{font-size:41px}.tight .intro p,.tight.intro p{font-size:43px;line-height:1.65}.tight.intro p+p{margin-top:22px}
.tight .txt{font-size:38px}.tight .vs div{font-size:37px;min-height:170px}.tight li{font-size:42px;padding:18px 30px}.tight .h{font-size:68px}
.foot{position:absolute;left:78px;right:78px;bottom:40px;display:flex;justify-content:space-between;font-size:30px;font-weight:700;color:#8a7464;line-height:1.4}.cover .foot{color:#4a3c31}
"""
OK = '<svg viewBox="0 0 46 46"><circle cx="23" cy="23" r="18" fill="none" stroke="#b4545f" stroke-width="6"/></svg>'
NG = '<svg viewBox="0 0 46 46"><path d="M8 8l30 30M38 8L8 38" stroke="#6f6155" stroke-width="6" stroke-linecap="round"/></svg>'


def pic(post, name):
    f = ROOT / "photos" / f"{post['id']}{name}.jpg"
    if not f.exists():  # 写真が作れなかったときは淡い無地にして、投稿を止めない
        return "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='10'%3E%3Crect width='10' height='10' fill='%23ecd9cf'/%3E%3C/svg%3E"
    return "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode()


def mark(t):
    """**強調** を色文字にする"""
    out = e(t).split("**")
    return "".join(f"<em>{x}</em>" if i % 2 else x for i, x in enumerate(out))


def pages(post):
    n, brand, c = len(post["slides"]) + 2, e(CONFIG["brand"]), post["cover"]
    foot = lambda i: f'<div class="foot"><span>{brand}</span><span>{i}/{n}　次へ →</span></div>'
    title = "<br>".join(f'<span{f" class=key style=font-size:{min(236, 900 // len(t))}px" if i == c.get("highlight", 0) else ""}>{e(t)}</span>' for i, t in enumerate(c["title"]))
    yield "cover", (f'<img class="photo" src="{pic(post, "")}"><div class="veil"></div><div class="page"><div class="eyebrow">{e(c["eyebrow"])}</div>'
                    f'<div class="title sf">{title}</div><div class="sub">{e(c["sub"])}</div></div>{foot(1)}')
    for i, s in enumerate(post["slides"], 2):
        k, top = s["kind"], ""
        if s.get("photo"):
            top = f'<img class="half" src="{pic(post, "-" + str(s["photo"]))}">'
        if k == "intro":
            body = "".join(f"<p>{mark(t)}</p>" for t in s["points"])
        elif k == "point":
            body = (f'<div class="no sf">{s["no"]}</div><div class="h sf">{e(s["heading"])}</div><div class="txt">{mark(s["body"])}</div>'
                    f'<div class="vs"><div><b>{OK}これでOK</b>{e(s["ok"])}</div><div class="ng"><b>{NG}避けたい</b>{e(s["ng"])}</div></div>')
        elif k == "doctor":
            body = f'<div class="h sf">{e(s["heading"])}</div><div class="msg">{e(s["lead"])}</div><ul>{"".join(f"<li>{e(t)}</li>" for t in s["points"])}</ul>'
        else:
            body = (f'<div class="h sf">{e(s["heading"])}</div><div class="msg">{e(s["lead"])}</div><div class="strip">{"".join(f"<img src=\"{pic(post, '-' + str(j))}\">" for j in (1, 2, 3))}</div>'
                    f'<div class="list">{"".join(f"<div><i></i><span class=w>{e(t)}</span></div>" for t in s["points"])}</div>')
        yield k, (f'{top}<div class="sheet">{body}</div>' if top else f'<div class="page">{body}</div>') + foot(i)
    yield "cover", (f'<img class="photo" src="{pic(post, "")}"><div class="veil"></div><div class="page"><div class="eyebrow">コメントで教えてください</div>'
                    f'<div class="title sf" style="font-size:96px;line-height:1.35">{"<br>".join(e(t) for t in post["question"])}</div>'
                    f'<div class="btn">商品と記事はプロフィールから</div></div><div class="foot"><span>一般的な情報です。気になる症状がある方は医療機関へ</span></div>')
