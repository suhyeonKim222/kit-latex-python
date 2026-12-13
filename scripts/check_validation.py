#!/usr/bin/env python3
"""7-day demand validation Go/No-Go tracker using the public GitHub API."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TARGET_FREE_DOWNLOADS = 50
TARGET_WAITLIST_SIGNUPS = 10
VALIDATION_WINDOW_DAYS = 7


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Track 7-day demand validation metrics (GitHub Releases + Gumroad + Waitlist)."
    )
    parser.add_argument(
        "--repo",
        type=str,
        default=None,
        help="GitHub repository in 'owner/repo' format (auto-detected from git origin if omitted).",
    )
    parser.add_argument(
        "--gumroad-downloads",
        type=int,
        default=0,
        help="Optional Gumroad $0 Free Sample download count to add to GitHub Release downloads.",
    )
    parser.add_argument(
        "--waitlist-signups",
        type=int,
        default=0,
        help="Optional Pro Kit ($15 early-bird / $24) waitlist signup count.",
    )
    parser.add_argument(
        "--days-elapsed",
        type=int,
        default=1,
        help="Days elapsed in the 7-day validation window (default: 1).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional path to save the Korean Markdown dashboard.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Use deterministic mock GitHub metrics without making network calls.",
    )
    return parser.parse_args(argv)


def _detect_github_repo() -> str | None:
    """Attempt to infer 'owner/repo' from git remote origin URL."""
    proc = subprocess.run(
        ["git", "config", "--get", "remote.origin.url"],
        capture_output=True,
        text=True,
        check=False,
    )
    url = proc.stdout.strip()
    if not url or "github.com" not in url:
        return None
    if url.startswith("git@github.com:"):
        slug = url.split("git@github.com:", 1)[1]
    elif "github.com/" in url:
        slug = url.split("github.com/", 1)[1]
    else:
        return None
    slug = slug.removesuffix(".git").strip("/")
    return slug if slug.count("/") == 1 else None


def _github_get_json(url: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "kit-latex-python-validation-tracker/1.0",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_metrics(repo: str | None, *, dry_run: bool) -> dict[str, Any]:
    """Fetch stars, forks, and GitHub Release asset download counts."""
    if dry_run:
        return {
            "repo": repo or "owner/kit-latex-python",
            "stars": 18,
            "forks": 3,
            "release_downloads": 37,
            "releases_checked": 1,
            "note": "DRY-RUN (모의 GitHub API 응답)",
        }

    if not repo:
        return {
            "repo": "(미연결 — --repo owner/repo 지정 필요)",
            "stars": 0,
            "forks": 0,
            "release_downloads": 0,
            "releases_checked": 0,
            "note": "GitHub 원격 저장소가 감지되지 않아 0으로 집계됨",
        }

    repo_data = _github_get_json(f"https://api.github.com/repos/{repo}")
    releases_data = _github_get_json(f"https://api.github.com/repos/{repo}/releases")

    release_downloads = 0
    for rel in releases_data if isinstance(releases_data, list) else []:
        for asset in rel.get("assets", []):
            release_downloads += int(asset.get("download_count", 0))

    return {
        "repo": repo,
        "stars": int(repo_data.get("stargazers_count", 0)),
        "forks": int(repo_data.get("forks_count", 0)),
        "release_downloads": release_downloads,
        "releases_checked": len(releases_data) if isinstance(releases_data, list) else 0,
        "note": "GitHub 공개 API 정상 조회",
    }


def render_korean_dashboard(
    gh: dict[str, Any],
    *,
    gumroad_downloads: int,
    waitlist_signups: int,
    days_elapsed: int,
) -> str:
    """Format a concise Korean Markdown Go/No-Go validation dashboard."""
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    total_downloads = int(gh["release_downloads"]) + int(gumroad_downloads)
    dl_pct = min(100.0, (total_downloads / TARGET_FREE_DOWNLOADS) * 100.0)
    wl_pct = min(100.0, (waitlist_signups / TARGET_WAITLIST_SIGNUPS) * 100.0)

    passed_dl = total_downloads >= TARGET_FREE_DOWNLOADS
    passed_wl = waitlist_signups >= TARGET_WAITLIST_SIGNUPS

    if passed_dl or passed_wl:
        verdict = "GO — Phase 2 유료 Pro Kit ($24) 출시 및 집중 마케팅 진행"
    elif days_elapsed >= VALIDATION_WINDOW_DAYS:
        verdict = "NO-GO — 7일 기준 미달 (포지셔닝/타깃 채널 피벗 또는 다음 제품 전환 검토)"
    else:
        remaining = max(0, VALIDATION_WINDOW_DAYS - days_elapsed)
        verdict = f"진행 중 (IN PROGRESS) — 7일 검증 기간 중 {days_elapsed}일차 (잔여 {remaining}일)"

    lines = [
        "# `kit-latex-python` 7일 수요 검증 Go/No-Go 대시보드",
        "",
        f"- **조회 시각 (UTC)**: `{now_str}`",
        f"- **대상 저장소**: `{gh['repo']}` ({gh['note']})",
        f"- **판정 결과**: **{verdict}**",
        "",
        "## 핵심 지표 vs. 7일 목표 (Go 기준: 무료 다운로드 50+ OR 대기자 10+)",
        "",
        "| 지표 | 현재 수치 | 7일 목표 | 달성률 | 충족 여부 |",
        "| :--- | :---: | :---: | :---: | :---: |",
        f"| 총 무료 다운로드 (GitHub Release `{gh['release_downloads']}` + Gumroad `{gumroad_downloads}`) | **{total_downloads}건** | {TARGET_FREE_DOWNLOADS}건 | {dl_pct:.1f}% | {'충족' if passed_dl else '미달'} |",
        f"| Pro Kit 대기자 등록 (`$15 얼리버드 / $24`) | **{waitlist_signups}명** | {TARGET_WAITLIST_SIGNUPS}명 | {wl_pct:.1f}% | {'충족' if passed_wl else '미달'} |",
        f"| GitHub Stars / Forks (참고 지표) | ⭐ {gh['stars']} / 🍴 {gh['forks']} | - | - | 참고 |",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    repo = args.repo or _detect_github_repo()
    try:
        gh = fetch_github_metrics(repo, dry_run=args.dry_run)
    except urllib.error.HTTPError as exc:
        print(f"GitHub API HTTP error ({exc.code}): {exc.reason}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"GitHub API network error: {exc.reason}", file=sys.stderr)
        return 1

    dashboard = render_korean_dashboard(
        gh,
        gumroad_downloads=args.gumroad_downloads,
        waitlist_signups=args.waitlist_signups,
        days_elapsed=args.days_elapsed,
    )
    print(dashboard)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(dashboard, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
