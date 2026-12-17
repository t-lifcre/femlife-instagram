"""模擬サーバーでの通しテスト。実際のInstagramやClaudeには接続しない。  python tests/test_system.py"""
import json, os, shutil, subprocess, sys, tempfile, threading, types
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

SRC = Path(__file__).resolve().parent.parent
tmp = Path(tempfile.mkdtemp()) / "app"
shutil.copytree(SRC, tmp, ignore=shutil.ignore_patterns(".git", "__pycache__"))
(tmp / "published.json").write_text("{}")  # 本番の投稿記録に左右されないようにする
calls, live = [], []


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, b, t="application/json"):
        self.send_response(200); self.send_header("Content-Type", t); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        path = urlparse(self.path).path
        if path.startswith("/images/"):
            return self.out((tmp / path[1:]).read_bytes(), "image/jpeg")
        self.out(json.dumps({"data": live} if path.endswith("/media") else {"status_code": "FINISHED"}).encode())
    def do_POST(self):
        q = {k: v[0] for k, v in parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode()).items()}
        calls.append((urlparse(self.path).path, q))
        i = f"m{len(calls)}"
        if "media_publish" in self.path:
            live.append({"id": i, "caption": next(c["caption"] for _, c in reversed(calls) if "caption" in c)})
        self.out(json.dumps({"id": i}).encode())


srv = HTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}"
env = {**os.environ, "GRAPH_HOST": base, "PUBLIC_IMAGE_BASE_URL": base + "/images", "IG_USER_ID": "1", "IG_ACCESS_TOKEN": "dummy",
       "POLL_SECONDS": "0", "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}


def run(*a):
    r = subprocess.run([sys.executable, "publish.py", *a], cwd=tmp, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def set_date(i, d):
    p = tmp / "posts" / f"{i}.json"; o = json.loads(p.read_text("utf-8")); o["publish_at"] = d
    p.write_text(json.dumps(o, ensure_ascii=False), "utf-8")


for d in (tmp / "drafts").glob("*.json"): d.unlink()
for i in [p.stem for p in (tmp / "posts").glob("*.json")]: set_date(i, "2999-01-01T00:00:00+09:00")
assert "ありません" in run("--publish", "--force") and not calls; print("OK 予定日前は投稿しない")
if len(list((tmp / "posts").glob("*.json"))) < 2: raise SystemExit("投稿が2本以上必要です")
set_date("001", "2020-01-01T00:00:00+09:00"); set_date("002", "2020-01-02T00:00:00+09:00")
assert "確認のみ" in run() and not calls; print("OK 確認モードでは投稿しない")
run("--publish", "--force")
assert len(calls) == 9 and calls[7][1]["media_type"] == "CAROUSEL" and len(calls[7][1]["children"].split(",")) == 7 and len(live) == 1
print("OK 予定日が来た投稿を1件だけ、7枚組で投稿")
(tmp / "published.json").write_text("{}"); run("--publish", "--force")
assert len(live) == 1 and "001" in json.loads((tmp / "published.json").read_text()); print("OK 記録が失われても二重投稿しない")
run("--publish", "--force"); assert len(live) == 2 and set(json.loads((tmp / "published.json").read_text())) == {"001", "002"}; print("OK 次の投稿に進む")

# 原稿作成: 1回目は不備、2回目で修正された返答
sys.path.insert(0, str(tmp))
good = json.loads((SRC / "posts" / "002.json").read_text("utf-8"))
bad = json.loads(json.dumps(good)); bad["caption"] = "かゆみが治ります"
bad.pop("id"); answers = [{"skip": "対象外"}, bad, good, good]
class Fake:
    def __init__(self): self.messages = self
    def create(self, **k):
        return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text=json.dumps(answers.pop(0), ensure_ascii=False))])
import generate
generate.page_text = lambda u: "本文"
generate.candidates = lambda used: [{"source": f"https://example.com/{i}"} for i in range(9)]
generate.CONFIG["drafts_per_run"] = 2
generate.anthropic.Anthropic = Fake
last = max(int(p.stem) for p in (tmp / "posts").glob("*.json"))
for p in (tmp / "posts").glob("*.json"): set_date(p.stem, "2030-01-01T12:10:00+09:00")
os.chdir(tmp); generate.main()
a, b = (json.loads((tmp / "posts" / f"{last + k:03d}.json").read_text("utf-8")) for k in (1, 2))
assert "治" not in a["caption"].split("※")[0] and not answers; print("OK NG表現を検出して書き直させる")
assert (a["publish_at"], b["publish_at"]) == ("2030-01-01T20:00:00+09:00", "2030-01-02T07:30:00+09:00"); print("OK 1日3枠の次の空きに割り当てる")
assert "対象外" in (tmp / "skipped.json").read_text("utf-8"); print("OK 向かないページは飛ばして記録する")
r = subprocess.run([sys.executable, "render.py", a["id"], b["id"]], cwd=tmp, capture_output=True, text=True)
assert r.stdout.count("8枚作成") == 2, r.stdout + r.stderr; print("OK 自動で作った原稿を8枚の画像にできる")

import publish
from datetime import datetime
at = lambda t: datetime.fromisoformat(f"2026-12-17T{t}:00+09:00")
past = lambda t: {"x": {"published_at": at(t).isoformat()}}
assert publish.slot_open(past("01:11"), at("12:45")) and not publish.slot_open(past("12:15"), at("12:45"))
assert publish.slot_open(past("12:15"), at("20:11")) and not publish.slot_open(past("01:11"), at("02:30")) and not publish.slot_open(past("01:11"), at("16:00"))
print("OK 1つの枠に1件だけ、深夜は投稿しない")
