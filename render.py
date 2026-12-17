"""原稿JSONから投稿画像(1080x1350 JPEG)を作る。  使い方: python render.py 001 002  (省略時は未公開の全件)"""
import base64, html, json, shutil, sys
from playwright.sync_api import sync_playwright
import story
from art import PALETTES, SCENES, scene, small
from common import CONFIG, ROOT, errors, load_post

CSS = """
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;overflow:hidden;color:#453826;background:var(--soft);
font-family:'Noto Sans CJK JP',sans-serif;position:relative;line-height:1.55;word-break:auto-phrase;overflow-wrap:anywhere;font-feature-settings:'palt'}
.sf{font-family:'Noto Serif CJK JP',serif;font-weight:700}
.page{position:absolute;inset:0;padding:92px 84px 138px;display:flex;flex-direction:column}
.foot{position:absolute;left:84px;right:84px;bottom:54px;display:flex;justify-content:space-between;align-items:center;font-size:30px;font-weight:500;color:var(--deep)}
.dots{display:flex;gap:12px}.dots i{width:14px;height:14px;border-radius:50%;background:var(--bg)}.dots i.on{background:var(--deep);width:44px;border-radius:7px}
.cover{background:var(--bg)}.cover .page{padding-top:88px}.art{position:absolute;left:0;bottom:0;line-height:0}
.photo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.veil{position:absolute;inset:0;background:linear-gradient(var(--bg) 0%,color-mix(in srgb,var(--bg) 78%,transparent) 34%,transparent 64%,transparent 86%,color-mix(in srgb,var(--soft) 85%,transparent) 97%)}
.eyebrow{font-size:42px;color:var(--deep);font-weight:700}
.title{font-size:126px;line-height:1.3;margin-top:18px;font-weight:900}.title span{display:inline-block;padding:0 10px 0 0}
.title .hl{background:linear-gradient(transparent 62%,#fffb 62%,#fffb 94%,transparent 94%)}
.sub{font-size:44px;margin-top:20px;font-weight:700}
.cover .foot{color:#453826;bottom:44px}.h{font-size:74px;line-height:1.35;color:var(--deep)}
.lead{font-size:43px;margin-top:18px}
ol{list-style:none;padding:0;margin-top:48px;display:flex;flex-direction:column;gap:24px}
li{background:#fff;border-radius:22px;padding:38px 40px;font-size:49px;font-weight:700;line-height:1.42;display:flex;align-items:center;gap:34px}
li b{flex:none;width:84px;height:84px;border-radius:50%;background:var(--mid);color:#fff;display:grid;place-items:center;font-size:50px;line-height:1}
li svg{width:50px;height:50px}.avoid li b{background:#453826}.doctor{background:var(--deep)}.doctor .h,.doctor .lead,.doctor .foot{color:#fff}.doctor li b{background:var(--pop)}
.doctor .dots i{background:#fff5}.doctor .dots i.on{background:#fff}
.mini{position:absolute;right:56px;bottom:112px;line-height:0}
body.few li{padding:56px 40px}body.few ol{gap:30px}
body.four li{padding:48px 40px}
body.tight li{font-size:43px;padding:26px 34px}body.tight ol{gap:18px;margin-top:34px}body.tight .mini{display:none}
.cta .title{font-size:96px}.cta .sub{font-size:44px;font-weight:500;margin-top:26px}
.btn{align-self:flex-start;margin-top:40px;background:var(--deep);color:#fff;font-size:46px;font-weight:700;padding:26px 50px;border-radius:18px}
.note{position:absolute;left:84px;right:84px;bottom:52px;font-size:29px;font-weight:500;color:#453826;text-align:center}
"""
e = html.escape
ICON = {"check": '<path d="M8 27l12 12L43 12"/>', "avoid": '<path d="M12 12l26 26M38 12L12 38"/>', "doctor": '<path d="M25 8v34M8 25h34"/>'}


def mark(kind, i):
    if kind == "steps":
        return f"<b>{i}</b>"
    return f'<b><svg viewBox="0 0 50 50" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{ICON[kind]}</svg></b>'


def look(post):
    """指定がなければ番号から配色と絵を順番に選ぶ"""
    n = int(post["id"])
    return PALETTES[post.get("palette") or list(PALETTES)[n % len(PALETTES)]], post.get("scene") or SCENES[n % len(SCENES)]


def backdrop(post, name, p):
    """photos/番号.jpg があれば写真、なければイラスト"""
    f = ROOT / "photos" / f"{post['id']}.jpg"
    if not f.exists():
        return f'<div class="art">{scene(name, p)}</div>'
    return f'<img class="photo" src="data:image/jpeg;base64,{base64.b64encode(f.read_bytes()).decode()}"><div class="veil"></div>'


def pages(post):
    p, sc = look(post)
    photo = (ROOT / "photos" / f"{post['id']}.jpg").exists()
    n, brand = len(post["slides"]) + 2, e(CONFIG["brand"])
    c = post["cover"]
    hl = c.get("highlight", len(c["title"]) - 1)
    foot = lambda i: f'<div class="foot"><span>{brand}</span><span class="dots">{"".join("<i class=on></i>" if k == i else "<i></i>" for k in range(1, n + 1))}</span></div>'
    title = "<br>".join(f'<span class="{"hl" if i == hl else ""}">{e(t)}</span>' for i, t in enumerate(c["title"]))
    yield "cover", f'{backdrop(post, sc, p)}<div class="page"><div class="eyebrow">{e(c["eyebrow"])}</div><div class="title">{title}</div><div class="sub">{e(c["sub"])}</div></div><div class="foot"><span>{brand}</span><span>スワイプ →</span></div>'
    for i, s in enumerate(post["slides"], 2):
        kind = s.get("kind", "check")
        items = "".join(f"<li>{mark(kind, k)}<span>{e(t)}</span></li>" for k, t in enumerate(s["points"], 1))
        mini = f'<div class="mini">{small(sc, p)}</div>' if len(s["points"]) < 4 and kind != "doctor" and not photo else ""
        yield kind + (" few" if len(s["points"]) < 4 else " four"), f'{mini}<div class="page"><div class="h sf">{e(s["heading"])}</div><div class="lead">{e(s["lead"])}</div><ol>{items}</ol></div>{foot(i)}'
    yield "cover cta", (f'{backdrop(post, "items", p)}<div class="page"><div class="eyebrow">あとで見返せるように</div><div class="title"><span class="hl">保存</span>して<br>おきませんか</div>'
                        f'<div class="sub">くわしい記事と商品は、{brand}で</div><div class="btn">プロフィールのリンクから</div></div><div class="note">一般的な情報です。気になる症状がある方は医療機関へ</div>')


def render(post, page):
    bad = errors(post)
    if bad:
        raise ValueError(f"{post['id']}: " + " / ".join(bad))
    out = ROOT / "images" / post["id"]
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    is_story = post.get("style") == "story"
    for i, (cls, body) in enumerate((story.pages if is_story else pages)(post), 1):
        page.set_content(f'<!doctype html><html lang="ja"><style>:root{{{";".join(f"--{k}:{v}" for k, v in look(post)[0].items())}}}{story.CSS if is_story else CSS}</style><body class="{cls}">{body}</body></html>')
        page.evaluate("document.fonts.ready")
        page.evaluate("()=>{const m=document.querySelector('.mini');if(m&&[...document.querySelectorAll('li')].pop().getBoundingClientRect().bottom>m.getBoundingClientRect().top)m.remove()}")  # 文字と重なる絵は外す
        check = """()=>{const p=document.querySelector('.page')||document.querySelector('.sheet'),r=[...p.children].pop().getBoundingClientRect(),c=document.body.classList.contains('cover');
          return r.bottom>(document.querySelector('.veil')&&c?860:c?(document.body.classList.contains('cta')?800:775):1262)||[...p.querySelectorAll('*')].some(x=>x.getBoundingClientRect().right>1080||x.scrollWidth>x.clientWidth+1)}"""
        if page.evaluate(check):
            page.evaluate("document.body.classList.remove('few','four');document.body.classList.add('tight')")  # 文字が多いときは少し詰める
        if page.evaluate(check):
            raise ValueError(f"{post['id']} {i}枚目: 文字が枠からはみ出します")
        page.screenshot(path=out / f"{i}.jpg", type="jpeg", quality=92)
    print(f"{post['id']}: {i}枚作成")


if __name__ == "__main__":
    done = json.loads((ROOT / "published.json").read_text("utf-8"))
    ids = sys.argv[1:] or [p.stem for p in sorted((ROOT / "posts").glob("*.json")) if p.stem not in done]
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1350})
        bad = []
        for x in ids:
            try:
                render(load_post(ROOT / "posts" / f"{x}.json"), pg)
            except ValueError as ex:  # 1本の失敗で全体を止めない
                print(f"::warning::{ex}")
                bad.append(x)
                shutil.rmtree(ROOT / "images" / x, ignore_errors=True)
                (ROOT / "posts" / f"{x}.json").replace(ROOT / "drafts" / f"{x}.json")
                with open(ROOT / "review.md", "a", encoding="utf-8") as f:
                    f.write(f"\n⚠️ {x} は文字が収まらなかったため、`drafts` に保留しました。\n")
        br.close()
        if bad and len(bad) == len(ids):
            sys.exit("画像を1本も作れませんでした。")
