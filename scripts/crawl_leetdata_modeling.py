# /// script
# requires-python = ">=3.10"
# dependencies = ["httpx>=0.27"]
# ///
"""Crawl toàn bộ bài Data Modeling từ LeetData.ai.

Trang https://leetdata.ai/modeling là SPA; dữ liệu nằm ở 2 file JSON tĩnh, public:
  - GET /modeling/index.json            -> danh sách bài (slug, title, difficulty, ...)
  - GET /modeling/{slug}/problem.json   -> chi tiết 1 bài (scenario, schema, hints, editorial...)
Không cần cookie/token.

Chạy:
  uv run crawl_leetdata_modeling.py                # mặc định ghi ra ./leetdata_modeling
  uv run crawl_leetdata_modeling.py -o out -c 4 --delay 0.5 --force
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import logging
import random
from pathlib import Path

import httpx

BASE_URL = "https://leetdata.ai"
INDEX_PATH = "/modeling/index.json"
PROBLEM_PATH = "/modeling/{slug}/problem.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36",
    "Accept": "application/json",
    "Referer": f"{BASE_URL}/modeling",
}
RETRY_STATUS = {429, 500, 502, 503, 504}

log = logging.getLogger("leetdata")


async def get_json(client: httpx.AsyncClient, path: str, retries: int = 4):
    """GET JSON với retry + exponential backoff (tôn trọng Retry-After)."""
    for attempt in range(retries + 1):
        try:
            r = await client.get(path)
            if r.status_code in RETRY_STATUS and attempt < retries:
                wait = float(r.headers.get("Retry-After") or 2**attempt)
                log.warning("%s -> %s, thử lại sau %.1fs", path, r.status_code, wait)
                await asyncio.sleep(wait + random.random())
                continue
            r.raise_for_status()
            return r.json()
        except (httpx.TransportError, json.JSONDecodeError) as e:
            if attempt >= retries:
                raise
            wait = 2**attempt
            log.warning("%s lỗi %r, thử lại sau %ss", path, e, wait)
            await asyncio.sleep(wait + random.random())


async def fetch_problem(client, sem, slug: str, out_dir: Path, delay: float, force: bool):
    dest = out_dir / "problems" / f"{slug}.json"
    if dest.exists() and not force:  # resume: bỏ qua bài đã tải
        return json.loads(dest.read_text(encoding="utf-8"))
    async with sem:
        data = await get_json(client, PROBLEM_PATH.format(slug=slug))
        await asyncio.sleep(delay)  # lịch sự với server
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    log.info("OK  %s", slug)
    return data


def write_summary(out_dir: Path, index: list[dict], problems: list[dict]) -> None:
    (out_dir / "all_problems.json").write_text(
        json.dumps(problems, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with open(out_dir / "all_problems.jsonl", "w", encoding="utf-8") as f:
        for p in problems:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    with open(out_dir / "index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f, fieldnames=["slug", "title", "difficulty", "category", "domain", "topics"]
        )
        w.writeheader()
        for it in index:
            w.writerow(
                {**{k: it.get(k) for k in w.fieldnames}, "topics": "|".join(it.get("topics", []))}
            )


async def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("-o", "--out", default="leetdata_modeling", help="thư mục output")
    ap.add_argument("-c", "--concurrency", type=int, default=3)
    ap.add_argument("--delay", type=float, default=0.3, help="nghỉ (giây) sau mỗi request")
    ap.add_argument("--force", action="store_true", help="tải lại cả bài đã có")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)  # tắt log từng request của httpx

    out_dir = Path(args.out)
    (out_dir / "problems").mkdir(parents=True, exist_ok=True)

    async with httpx.AsyncClient(
        base_url=BASE_URL, headers=HEADERS, timeout=30, http2=False
    ) as client:
        index = await get_json(client, INDEX_PATH)
        (out_dir / "index.json").write_text(
            json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        log.info("Index: %d bài", len(index))

        sem = asyncio.Semaphore(args.concurrency)
        tasks = [
            fetch_problem(client, sem, it["slug"], out_dir, args.delay, args.force) for it in index
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    problems, failed = [], []
    for it, res in zip(index, results, strict=True):
        if isinstance(res, Exception):
            failed.append(it["slug"])
            log.error("FAIL %s: %r", it["slug"], res)
        else:
            problems.append(res)

    write_summary(out_dir, index, problems)
    log.info("Xong: %d/%d bài -> %s", len(problems), len(index), out_dir.resolve())
    if failed:
        log.error("Lỗi %d bài: %s (chạy lại để thử tiếp)", len(failed), ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
