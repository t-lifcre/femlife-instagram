"""表紙用の写真風画像をOpenAIの画像生成で作り、photos/番号.jpg に保存する。
  python photos.py 002        … 指定した投稿だけ(すでにあれば作り直す)
失敗した投稿は、これまでどおりイラストの表紙になる。文字はここでは入れず、render.py が重ねる。"""
import base64, io, json, os, sys
import requests
from PIL import Image
from common import CONFIG, ROOT, load_post

TONE = {"rose": "soft blush pink", "sage": "pale sage green", "honey": "warm pale honey beige", "sky": "pale misty blue", "plum": "pale lilac"}
STYLE = ("Editorial still-life photograph for a Japanese women's self-care magazine, vertical 4:5. {scene}. "
         "All objects sit in the lower 45 percent of the frame. The upper 55 percent is a completely plain, empty {tone} wall with only very soft light, "
         "reserved for a headline. Gentle natural morning window light, soft long shadows, realistic materials and fine texture, shallow depth of field, "
         "calm palette of {tone}, cream and white. Containers are unbranded with blank surfaces. "
         "No text, no letters, no logos, no people, no body parts, no medical devices.")

PEOPLE = ("Authentic lifestyle photograph for a Japanese women's wellness magazine, vertical 4:5. {scene}. The person is a fictional adult, fully clothed, natural and unposed. "
          "The subject is framed small and low: the top of the head is at 58 percent of the image height from the top, placed toward the right side. The upper 55 percent is a plain pale cream wall or softly blurred bright window light, kept empty for a headline. "
          "Bright, airy, warm beige and cream tones, soft morning light, gentle film-like grain. No text, no letters, no logos, no brand names.")
WIDE = ("Authentic candid lifestyle photograph for a Japanese women's wellness magazine, landscape 3:2. {scene}. Fictional fully clothed adults, natural and unposed, faces fully in frame with space above. "
        "Bright, airy, warm beige and cream tones, soft natural daylight, shallow depth of field. No text, no letters, no logos, no brand names.")
GRID = ("A 2 by 2 grid of four separate lifestyle photographs of exactly equal size, meeting edge to edge with no borders and no gaps, for a Japanese women's wellness magazine. "
        "Top left: {0}. Top right: {1}. Bottom left: {2}. Bottom right: {3}. "
        "All four share bright, airy, warm beige and cream tones and soft natural light. Any people are fictional fully clothed adults. Containers are unbranded with blank surfaces. "
        "No text, no letters, no numbers, no logos, no nudity, no medical devices.")


def generate(prompt, size):
    body = {"model": CONFIG["image_model"], "size": size, "quality": CONFIG["image_quality"], "output_format": "jpeg", "output_compression": 95,
            "prompt": prompt}
    r = requests.post("https://api.openai.com/v1/images/generations", json=body, timeout=600,
                      headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"})
    if not r.ok:
        try:
            msg = r.json()["error"]
            msg = f"{msg.get('code')} {msg.get('message')}"
        except (ValueError, KeyError):
            msg = r.text[:200]
        raise RuntimeError(f"{r.status_code} {msg}")
    print("画像を作成 トークン:", r.json().get("usage", {}).get("output_tokens"))
    return base64.b64decode(r.json()["data"][0]["b64_json"])


def make(post):
    out = ROOT / "photos"
    out.mkdir(exist_ok=True)
    scene = post["photo_prompt"].rstrip(". ")
    if post.get("style") != "story":
        (out / f"{post['id']}.jpg").write_bytes(generate(STYLE.format(scene=scene, tone=TONE[post.get("palette", "rose")]), "1088x1360"))
        return
    parts = os.environ.get("PARTS") or "cover intro tiles"  # 一部だけ作り直すときに指定
    if "cover" in parts:
        (out / f"{post['id']}.jpg").write_bytes(generate(PEOPLE.format(scene=scene), "1088x1360"))
    if "intro" in parts:
        (out / f"{post['id']}-5.jpg").write_bytes(generate(WIDE.format(scene=post["photo_intro"].rstrip(". ")), "1536x1024"))
    if "tiles" not in parts:
        return
    sheet = Image.open(io.BytesIO(generate(GRID.format(*post["photo_tiles"]), "2048x1536"))).convert("RGB")
    w, h, m = sheet.width // 2, sheet.height // 2, 18  # 境目が写り込まないよう少し内側を切り出す
    for k in range(4):
        x, y = k % 2 * w, k // 2 * h
        sheet.crop((x + m, y + m, x + w - m, y + h - m)).save(out / f"{post['id']}-{k + 1}.jpg", quality=92)


if __name__ == "__main__":
    if not os.environ.get("OPENAI_API_KEY"):
        print("OPENAI_API_KEY が未登録のため、イラストの表紙を使います。")
        sys.exit()
    for i in sys.argv[1:]:
        path = ROOT / "posts" / f"{i}.json"
        post = load_post(path)
        if not post.get("photo_prompt"):
            print(f"{i}: 画像の指示文がないため、イラストの表紙を使います。")
            continue
        try:
            make(post)
            post["ai_photo"] = True  # 投稿時に「AI生成」の表示を付ける
            path.write_text(json.dumps(post, ensure_ascii=False, indent=1) + "\n", "utf-8")
        except Exception as ex:
            print(f"::warning::{i}: 画像を作れませんでした。イラストの表紙を使います。 {ex}")
