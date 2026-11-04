#!/usr/bin/env python3
"""
Publish a bulk-publish JSON file post-by-post with pacing and 429 cooldown.

Blogger's API enforces a global quota that trips (HTTP 429) when posts are
published too close together. This script publishes each post individually,
waits a base interval between posts, and on a 429 response backs off with an
increasing cooldown and retries until the post is published or retries run out.

Usage:
    python3 publish_paced.py <json_file> [--interval SEC] [--max-retries N]

Exit code 0 when every post is published, 1 otherwise.
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from core.models import BlogPost  # noqa: E402
from core.publishing.publisher import Publisher  # noqa: E402


def is_rate_limited(error: str) -> bool:
    """Return True when the error string indicates a 429 / rate-limit failure."""
    return "429" in error or "rateLimitExceeded" in error or "quota" in error.lower()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("json_file")
    parser.add_argument("--interval", type=int, default=90, help="seconds between posts")
    parser.add_argument("--max-retries", type=int, default=8)
    args = parser.parse_args()

    data = json.loads(Path(args.json_file).read_text())
    posts = data.get("posts", [])
    print(f"Publishing {len(posts)} posts from {args.json_file} "
          f"(interval={args.interval}s, max_retries={args.max_retries})")

    publisher = Publisher()
    all_ok = True

    for idx, raw in enumerate(posts):
        post = BlogPost(**raw)
        attempt = 0
        published = False
        while attempt < args.max_retries and not published:
            attempt += 1
            result = publisher.publish(post)
            if result.success:
                print(f"[OK] {idx + 1}/{len(posts)} {post.title} -> {result.url}")
                published = True
            else:
                err = result.error or ""
                if is_rate_limited(err):
                    cooldown = min(60 * (2 ** (attempt - 1)), 600)
                    print(f"[429] {idx + 1}/{len(posts)} rate limited "
                          f"(attempt {attempt}); cooling down {cooldown}s", flush=True)
                    time.sleep(cooldown)
                else:
                    print(f"[FAIL] {idx + 1}/{len(posts)} {post.title} -> {err}")
                    all_ok = False
                    break
        if not published:
            all_ok = False
            print(f"[GIVEUP] {idx + 1}/{len(posts)} {post.title} after {attempt} attempts")

        # Pace to stay under the API quota.
        if idx < len(posts) - 1:
            time.sleep(args.interval)

    print("ALL POSTS PUBLISHED" if all_ok else "SOME POSTS FAILED")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
