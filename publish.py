"""投稿予定時刻を過ぎた承認済み投稿を、1回につき1件だけInstagramに公開する。
  python publish.py            … 確認だけ(投稿しない)
  python publish.py --publish  … 実際に投稿する"""
import json, os, sys, time
from datetime import datetime, timezone
import requests
from common import CONFIG, ROOT, errors, full_caption, load_post

LOG = ROOT / "published.json"


def api(method, path, **params):
    url = f"{os.environ.get('GRAPH_HOST', CONFIG['graph_host'])}/{CONFIG['graph_version']}/{path}"
    kw = {"params" if method == "GET" else "data": params}
    r = requests.request(method, url, timeout=60, headers={"Authorization": f"Bearer {os.environ['IG_ACCESS_TOKEN']}"}, **kw)
    try:
        body = r.json()
    except ValueError:
        body = {}
    if not r.ok or "error" in body:
        raise RuntimeError(f"Instagram APIエラー {r.status_code}: {body.get('error', r.text[:300])}")
    return body


def wait_ready(cid):
    for _ in range(30):
        s = api("GET", cid, fields="status_code")["status_code"]
        if s == "FINISHED":
            return
        if s in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"画像の処理に失敗しました: {s}")
        time.sleep(float(os.environ.get("POLL_SECONDS", 5)))
    raise RuntimeError("画像の処理が時間内に終わりませんでした")


def image_urls(post):
    base = os.environ.get("PUBLIC_IMAGE_BASE_URL") or \
        f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/{os.environ['GITHUB_SHA']}/images"
    return [f"{base.rstrip('/')}/{post['id']}/{i}.jpg" for i in range(1, len(post["slides"]) + 3)]


def next_due(log, now):
    posts = [load_post(p) for p in (ROOT / "posts").glob("*.json")]
    due = [p for p in posts if p["id"] not in log and datetime.fromisoformat(p["publish_at"]) <= now]
    return min(due, key=lambda p: datetime.fromisoformat(p["publish_at"]), default=None)


def check_connection():
    """投稿せずに、トークンとアカウントIDが正しいかだけ確かめる"""
    if not (os.environ.get("IG_USER_ID") and os.environ.get("IG_ACCESS_TOKEN")):
        print("接続: IG_USER_ID または IG_ACCESS_TOKEN が未登録です。")
        return
    print("接続OK: @" + api("GET", os.environ["IG_USER_ID"], fields="username").get("username", "(名前なし)"))
    for m in api("GET", f"{os.environ['IG_USER_ID']}/media", fields="permalink,media_type,timestamp,children", limit=3).get("data", []):
        print("最近の投稿:", m.get("timestamp"), m.get("media_type"), f"{len(m.get('children', {}).get('data', []))}枚", m.get("permalink"))


def main():
    check_connection()
    log = json.loads(LOG.read_text("utf-8")) if LOG.exists() else {}
    post = next_due(log, datetime.now(timezone.utc))
    if not post:
        print("今回投稿するものはありません。")
        return
    bad = errors(post)
    missing = [i for i in range(1, len(post["slides"]) + 3) if not (ROOT / "images" / post["id"] / f"{i}.jpg").exists()]
    if bad or missing:
        sys.exit(f"{post['id']}: 投稿できません {bad} 画像不足={missing}")
    print("対象:", post["id"], "".join(post["cover"]["title"]))
    if "--publish" not in sys.argv:
        print("確認のみ。投稿していません。")
        return
    ig, caption = os.environ["IG_USER_ID"], full_caption(post)
    # 投稿後に記録の保存だけ失敗した場合の二重投稿を防ぐ
    same = [m for m in api("GET", f"{ig}/media", fields="id,caption", limit=25).get("data", []) if (m.get("caption") or "").strip() == caption.strip()]
    if same:
        media_id = same[0]["id"]
        print("同じ投稿がすでにあるため、記録だけ更新します。")
    else:
        kids = []
        for u in image_urls(post):
            if requests.get(u, timeout=30).status_code != 200:
                sys.exit(f"画像が外部から見えません(リポジトリが非公開の可能性): {u}")
            kids.append(api("POST", f"{ig}/media", image_url=u, is_carousel_item="true")["id"])
        for k in kids:
            wait_ready(k)
        label = {"is_ai_generated": "true"} if post.get("ai_photo") else {}
        box = api("POST", f"{ig}/media", media_type="CAROUSEL", children=",".join(kids), caption=caption, **label)["id"]
        wait_ready(box)
        media_id = api("POST", f"{ig}/media_publish", creation_id=box)["id"]
    log[post["id"]] = {"media_id": media_id, "published_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    LOG.write_text(json.dumps(log, indent=1) + "\n", "utf-8")
    print("投稿完了:", media_id)


if __name__ == "__main__":
    main()
