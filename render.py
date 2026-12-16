"""原稿JSONから投稿画像(1080x1350 JPEG)を作る。  使い方: python render.py 001 002  (省略時は全件)"""
import html, shutil, sys
from playwright.sync_api import sync_playwright
from common import CONFIG, ROOT, errors, load_post

CSS = """
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;overflow:hidden;background:#f8f1ec;color:#453826;
font-family:'Noto Sans CJK JP',sans-serif;position:relative;line-height:1.6;word-break:auto-phrase}
.sf{font-family:'Noto Serif CJK JP',serif;font-weight:700}
.page{position:absolute;inset:0;padding:110px 96px 150px;display:flex;flex-direction:column}
.foot{position:absolute;left:96px;right:96px;bottom:64px;display:flex;justify-content:space-between;font-size:28px;color:#7d6c58}
.cover{background:#eed6d2}.disc{position:absolute;width:800px;height:800px;border-radius:50%;right:-300px;bottom:-310px;background:#c9747a}
.disc2{position:absolute;width:360px;height:360px;border-radius:50%;right:270px;bottom:-170px;background:#f8f1ec}
.eyebrow{font-size:38px;color:#a34f58;font-weight:500}.title{font-size:118px;line-height:1.36;margin-top:34px}
.sub{font-size:42px;margin-top:44px;font-weight:500}
.cover .foot{color:#453826}.h{font-size:68px;line-height:1.4;color:#a34f58}.lead{font-size:42px;margin-top:30px}
ul{list-style:none;padding:0;margin-top:64px;border-top:2px solid #dcc3b8}
li{font-size:48px;font-weight:500;line-height:1.5;padding:50px 0;border-bottom:2px solid #dcc3b8}
body.tight li{font-size:42px;padding:28px 0}body.tight ul{margin-top:44px}
.cta{background:#453826;color:#f8f1ec}.cta .foot{color:#dcc3b8}.cta .title{font-size:84px;margin-top:0}
.cta p{font-size:42px;margin-top:44px}.btn{align-self:flex-start;margin-top:76px;background:#c9747a;color:#fff;font-size:44px;font-weight:700;padding:30px 52px;border-radius:14px}
.small{font-size:30px!important;color:#dcc3b8;margin-top:auto!important}
"""
e = html.escape


def pages(post):
    n, b = len(post["slides"]) + 2, e(CONFIG["brand"])
    c = post["cover"]
    foot = lambda i: f'<div class="foot"><span>{b}</span><span>{i} / {n}</span></div>'
    yield "cover", (f'<div class="disc"></div><div class="disc2"></div><div class="page"><div class="eyebrow">{e(c["eyebrow"])}</div>'
                    f'<div class="title sf">{"<br>".join(map(e, c["title"]))}</div><div class="sub">{e(c["sub"])}</div></div>'
                    f'<div class="foot"><span>{b}</span></div>')
    for i, s in enumerate(post["slides"], 2):
        yield "body", (f'<div class="page"><div class="h sf">{e(s["heading"])}</div><div class="lead">{e(s["lead"])}</div>'
                       f'<ul>{"".join(f"<li>{e(p)}</li>" for p in s["points"])}</ul></div>{foot(i)}')
    yield "cta", (f'<div class="page"><div class="title sf">自分に合うケアを<br>見つけませんか</div><p>くわしい記事と商品は<br>{e(CONFIG["brand_ja"])}で</p>'
                  f'<div class="btn">プロフィールのリンクから</div><p class="small">一般的な情報です。気になる症状がある方は医療機関にご相談ください。</p></div>{foot(n)}')


def render(post, page):
    bad = errors(post)
    if bad:
        raise ValueError(f"{post['id']}: " + " / ".join(bad))
    out = ROOT / "images" / post["id"]
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for i, (cls, body) in enumerate(pages(post), 1):
        page.set_content(f'<!doctype html><html lang="ja"><style>{CSS}</style><body class="{cls}">{body}</body></html>')
        page.evaluate("document.fonts.ready")
        check = """()=>{const p=document.querySelector('.page'),r=[...p.children].pop().getBoundingClientRect();
          return r.bottom>1230||[...p.querySelectorAll('*')].some(x=>x.getBoundingClientRect().right>1080||x.scrollWidth>x.clientWidth+1)}"""
        if page.evaluate(check):
            page.evaluate("document.body.classList.add('tight')")  # 文字が多いときは少し詰める
        if page.evaluate(check):
            raise ValueError(f"{post['id']} {i}枚目: 文字が枠からはみ出します")
        page.screenshot(path=out / f"{i}.jpg", type="jpeg", quality=92)
    print(f"{post['id']}: {i}枚作成")


if __name__ == "__main__":
    ids = sys.argv[1:] or [p.stem for p in sorted((ROOT / "posts").glob("*.json"))]
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for x in ids:
            render(load_post(ROOT / "posts" / f"{x}.json"), pg)
        br.close()
