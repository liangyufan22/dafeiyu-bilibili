"""Standalone Bilibili follow/watchlist tracker (stdlib only)."""
from __future__ import annotations

import argparse
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

BVID_RE = re.compile(r"BV[0-9A-Za-z]{10}")


def parse_bvid(text: str) -> str | None:
    m = BVID_RE.search(text or "")
    return m.group(0) if m else None


class Watchlist:
    def __init__(self, path: str | Path = "bilibili_watch.json"):
        self.path = Path(path)
        self.data: dict = {"ups": {}, "seen": {}}
        if self.path.exists():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def add_up(self, uid: str, name: str = "") -> dict:
        self.data["ups"][str(uid)] = {"uid": str(uid), "name": name or str(uid)}
        self.data["seen"].setdefault(str(uid), [])
        self.save()
        return self.data["ups"][str(uid)]

    def mark_seen(self, uid: str, bvid: str) -> None:
        videos = self.data["seen"].setdefault(str(uid), [])
        if bvid not in videos:
            videos.append(bvid)
            self.save()

    def diff(self, uid: str, current: list[dict]) -> list[dict]:
        seen = set(self.data["seen"].get(str(uid), []))
        return [v for v in current if v.get("bvid") not in seen]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")


def fetch_video(bvid: str, timeout: int = 10) -> dict:
    url = "https://api.bilibili.com/x/web-interface/view?bvid=" + urllib.parse.quote(bvid)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 dafeiyu-bilibili"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if payload.get("code") != 0:
        raise RuntimeError(payload.get("message", "bilibili api error"))
    d = payload["data"]
    return {"bvid": d.get("bvid"), "title": d.get("title"), "mid": str(d.get("owner", {}).get("mid", "")),
            "owner": d.get("owner", {}).get("name", ""), "duration": d.get("duration")}


def demo() -> None:
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        w = Watchlist(Path(td) / "watch.json")
        w.add_up("12345", "测试 UP")
        current = [{"bvid": "BV1xx411c7mD", "title": "新视频"}]
        print("new:", w.diff("12345", current))
        w.mark_seen("12345", "BV1xx411c7mD")
        print("after seen:", w.diff("12345", current))
        print("parse:", parse_bvid("看这个 https://b23.tv 或 BV1xx411c7mD 好看"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="dafeiyu bilibili follow tracker")
    sub = ap.add_subparsers(dest="cmd")
    a = sub.add_parser("add"); a.add_argument("uid"); a.add_argument("--name", default=""); a.add_argument("--file", default="bilibili_watch.json")
    v = sub.add_parser("video"); v.add_argument("bvid")
    sub.add_parser("demo")
    args = ap.parse_args(argv)
    if args.cmd == "add":
        print(json.dumps(Watchlist(args.file).add_up(args.uid, args.name), ensure_ascii=False))
    elif args.cmd == "video":
        print(json.dumps(fetch_video(args.bvid), ensure_ascii=False, indent=2))
    else:
        demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
