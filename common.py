"""共通処理: 設定の読み込みと原稿チェック"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "config.json").read_text("utf-8"))

# 薬機法・景表法で問題になりやすい表現。該当したら必ず人が確認する。
NG = [r"治(る|り|す(?!もの)|せ|癒)", r"完治", r"改善", r"効(く|き|果)", r"予防(でき|する|に)", r"絶対", r"100\s*[%％]",
      r"No\.?\s*1", r"日本一", r"最高", r"医師(が)?(推奨|おすすめ)", r"副作用", r"(黒ずみ|におい|ニオイ|かゆみ)[がを](消|なく|とれ|取れ)",
      r"若返", r"安全(です|性)", r"誰でも"]


def load_post(path):
    return json.loads(Path(path).read_text("utf-8"))


def full_caption(post):
    return post["caption"].rstrip() + "\n\n" + " ".join(CONFIG["hashtags"])


def texts(post):
    yield "表紙", " ".join([post["cover"]["eyebrow"], "".join(post["cover"]["title"]), post["cover"]["sub"]])
    for i, s in enumerate(post["slides"], 2):
        yield f"{i}枚目", " ".join([s["heading"], s["lead"], s.get("body", ""), s.get("ok", ""), *s["points"]])
    yield "キャプション", post["caption"]


def errors(post):
    """直さないと画像が崩れる、または投稿できない問題"""
    out, c = [], post["cover"]
    if not 1 <= len(c["title"]) <= 3 or any(len(t) > 7 for t in c["title"]):
        out.append("表紙タイトルは7文字以内×3行まで")
    if len(c["eyebrow"]) > 14 or len(c["sub"]) > 22:
        out.append("表紙の小見出しは14文字、サブは22文字まで")
    if not 3 <= len(post["slides"]) <= 8:
        out.append("本文スライドは3〜8枚")
    from art import PALETTES, SCENES
    if post.get("scene", SCENES[0]) not in SCENES or post.get("palette", "rose") not in PALETTES:
        out.append("sceneかpaletteの名前が違います")
    if post.get("style") == "story":
        plain = lambda t: t.replace("**", "")
        def over(where, t, n):
            if not t or len(plain(t)) > n: out.append(f"{where}は1〜{n}文字にする: {t}")
        for t in post.get("question", []): over("最後の問いかけの1行", t, 8)
        if len(post.get("question", [])) != 3: out.append("questionは3行")
        if len(post.get("photo_tiles", [])) != 4 or not post.get("photo_intro") or not post.get("photo_prompt"): out.append("写真の指示は photo_prompt, photo_intro, photo_tiles 4つ")
        kinds = [s.get("kind") for s in post["slides"]]
        if kinds != ["intro", "point", "point", "point", "summary", "doctor"]: out.append("slidesは intro, point×3, summary, doctor の順")
        for i, s in enumerate(post["slides"], 2):
            k = s.get("kind")
            if k != "intro": over(f"{i}枚目の見出し", s.get("heading"), 11)
            if k == "point":
                over(f"{i}枚目のbody", s.get("body"), 46); over(f"{i}枚目のok", s.get("ok"), 18); over(f"{i}枚目のng", s.get("ng"), 18)
            elif len(s.get("points", [])) != 3: out.append(f"{i}枚目: pointsは3つ")
            elif k == "intro" and sum(len(plain(p)) for p in s["points"]) > 115: out.append(f"{i}枚目: 導入は合計115文字まで")
            elif k in ("summary", "doctor"):
                over(f"{i}枚目のlead", s.get("lead"), 21)
                for p in s["points"]: over(f"{i}枚目の項目", p, 17)
        return out + (["キャプションは2200文字まで"] if len(full_caption(post)) > 2200 else [])
    for i, s in enumerate(post["slides"], 2):
        if s.get("kind", "check") not in ("check", "steps", "avoid", "doctor"): out.append(f"{i}枚目: kindの名前が違います")
        if len(s["heading"]) > 14: out.append(f"{i}枚目: 見出しは14文字まで")
        if len(s["lead"]) > 50: out.append(f"{i}枚目: リードは50文字まで")
        if not 2 <= len(s["points"]) <= 4: out.append(f"{i}枚目: 項目は2〜4個")
        if any(len(p) > 30 for p in s["points"]): out.append(f"{i}枚目: 各項目は30文字まで")
    if len(full_caption(post)) > 2200:
        out.append("キャプションは2200文字まで")
    return out


def warnings(post):
    """法令面で人の確認が必要な表現"""
    return [f"{where}:「{m.group(0)}」" for where, t in texts(post) for p in NG for m in re.finditer(p, t)]
