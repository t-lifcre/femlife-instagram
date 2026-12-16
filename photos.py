"""表紙用の写真風画像をOpenAIの画像生成で作り、photos/番号.jpg に保存する。
  python photos.py 002        … 指定した投稿だけ(すでにあれば作り直す)
失敗した投稿は、これまでどおりイラストの表紙になる。文字はここでは入れず、render.py が重ねる。"""
import base64, json, os, sys
import requests
from common import CONFIG, ROOT, load_post

TONE = {"rose": "soft blush pink", "sage": "pale sage green", "honey": "warm pale honey beige", "sky": "pale misty blue", "plum": "pale lilac"}
STYLE = ("Editorial still-life photograph for a Japanese women's self-care magazine, vertical 4:5. {scene}. "
         "All objects sit in the lower 45 percent of the frame. The upper 55 percent is a completely plain, empty {tone} wall with only very soft light, "
         "reserved for a headline. Gentle natural morning window light, soft long shadows, realistic materials and fine texture, shallow depth of field, "
         "calm palette of {tone}, cream and white. Containers are unbranded with blank surfaces. "
         "No text, no letters, no logos, no people, no body parts, no medical devices.")


def make(post):
    body = {"model": CONFIG["image_model"], "size": "1088x1360", "quality": CONFIG["image_quality"], "output_format": "jpeg", "output_compression": 95,
            "prompt": STYLE.format(scene=post["photo_prompt"].rstrip(". "), tone=TONE[post.get("palette", "rose")])}
    r = requests.post("https://api.openai.com/v1/images/generations", json=body, timeout=600,
                      headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"})
    if not r.ok:
        try:
            msg = r.json()["error"]
            msg = f"{msg.get('code')} {msg.get('message')}"
        except (ValueError, KeyError):
            msg = r.text[:200]
        raise RuntimeError(f"{r.status_code} {msg}")
    out = ROOT / "photos" / f"{post['id']}.jpg"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(base64.b64decode(r.json()["data"][0]["b64_json"]))
    print(f"{post['id']}: 写真風の画像を作成", r.json().get("usage", {}))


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
