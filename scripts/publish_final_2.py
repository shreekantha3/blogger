#!/usr/bin/env python3
"""Publish the final 2 remaining articles."""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import get_settings, setup_logging
from core.publishing import Publisher
from core.models import BlogPost
import re


def publish_remaining():
    settings = get_settings()
    setup_logging(
        level=settings.log_level,
        log_format=settings.log_format,
        log_file_path=settings.log_file_path,
    )

    base_path = Path(__file__).parent.parent

    remaining = [
        {
            "title": "DC Office Bengaluru Urban Recruitment 2026: 142 Helpers, Cleaners Posts Apply Online",
            "file": "articles/dc-office-bengaluru-urban-recruitment-2026-helpers-cleaners-posts.html",
            "labels": ["recruitment", "bengaluru", "helpers", "cleaners", "2026"]
        },
        {
            "title": "Oil India Recruitment 2026: 2 Paramedical Laboratory Technician Posts Walk-in Interview",
            "file": "articles/oil-india-recruitment-2026-paramedical-laboratory-technician-posts.html",
            "labels": ["recruitment", "oil-india", "laboratory-technician", "assam", "2026"]
        }
    ]

    for article in remaining:
        content_path = base_path / article["file"]
        title = article["title"]
        labels = article["labels"]

        with open(content_path, 'r') as f:
            content = f.read()

        # Clean content
        content_clean = re.sub(r'<hr>\s*<p><strong>Keywords:</strong>.*$', '', content, flags=re.DOTALL)
        content_clean = re.sub(r'<p><strong>Meta Description:</strong>.*?</p>\s*<hr>', '', content_clean, flags=re.DOTALL)

        print(f"\nPublishing: {title[:60]}...")

        try:
            post = BlogPost(
                title=title,
                content=content_clean,
                labels=labels,
            )

            publisher = Publisher()
            result = publisher.publish(post)

            if result.success:
                print(f"  ✓ Published successfully")
                print(f"    URL: {result.url}")
            else:
                print(f"  ✗ Failed: {result.error}")

        except Exception as e:
            print(f"  ✗ Exception: {e}")

        time.sleep(5)  # Wait longer between posts


if __name__ == "__main__":
    print("Publishing final 2 remaining articles...")
    publish_remaining()
    print("\nDone!")