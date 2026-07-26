#!/usr/bin/env python3
"""
Publish remaining recruitment articles (batch 2 and 3) with rate limit handling.
"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import get_settings, setup_logging
from core.publishing import Publisher
from core.models import BlogPost


def extract_meta_description(content: str) -> str:
    import re
    match = re.search(r'<strong>Meta Description:</strong>\s*(.+?)</p>', content, re.DOTALL)
    if match:
        return match.group(1).strip()
    return ""


def extract_keywords(content: str) -> list[str]:
    import re
    match = re.search(r'<strong>Keywords:</strong>\s*(.+?)</p>', content, re.DOTALL)
    if match:
        keywords_str = match.group(1).strip()
        return [k.strip() for k in keywords_str.split(',')]
    return []


def publish_remaining():
    """Publish remaining articles (batch 2 and 3)."""
    settings = get_settings()
    setup_logging(
        level=settings.log_level,
        log_format=settings.log_format,
        log_file_path=settings.log_file_path,
    )

    base_path = Path(__file__).parent.parent
    batch_files = [
        "data/recruitment_batch_2.json",
        "data/recruitment_batch_3.json",
    ]

    all_articles = []
    for batch_file in batch_files:
        batch_path = base_path / batch_file
        if batch_path.exists():
            with open(batch_path, 'r') as f:
                data = json.load(f)
            all_articles.extend(data['posts'])

    print(f"\nPublishing {len(all_articles)} articles with rate limit handling...")

    published = []
    failed = []

    # Skip already published articles
    published_titles = [
        "IISc Recruitment 2026: 5 Program Assistant Posts Apply Online",
        "IRCON Recruitment 2026: 4 Manager Posts Walk-in Interview",
        "EdCIL Recruitment 2026: 1 Senior Consultant Post Apply Online",
        "Belagavi DCC Bank Recruitment 2026: 104 Second Division Clerk, Gun Man, Peon Posts Apply Online",
        "NMDC Steel Limited Recruitment 2026: 102 Executive Trainee Posts Apply Online",
    ]

    for article_data in all_articles:
        if article_data['title'] in published_titles:
            print(f"\nSkipping (already published): {article_data['title'][:50]}...")
            continue

        content_file = base_path / article_data['content_file']

        if not content_file.exists():
            print(f"\n✗ File not found: {content_file}")
            failed.append(article_data['title'])
            continue

        with open(content_file, 'r') as f:
            content = f.read()

        title = article_data['title']
        labels = article_data['labels']
        keywords = extract_keywords(content)
        all_labels = labels + keywords[:3]

        # Clean up content
        import re
        content_clean = re.sub(r'<hr>\s*<p><strong>Keywords:</strong>.*$', '', content, flags=re.DOTALL)
        content_clean = re.sub(r'<p><strong>Meta Description:</strong>.*?</p>\s*<hr>', '', content_clean, flags=re.DOTALL)

        print(f"\nPublishing: {title[:60]}...")

        try:
            post = BlogPost(
                title=title,
                content=content_clean,
                labels=all_labels,
            )

            publisher = Publisher()
            result = publisher.publish(post)

            # Wait between posts to avoid rate limiting
            time.sleep(3)

            if result.success:
                print(f"  ✓ Published successfully")
                print(f"    URL: {result.url}")
                published.append(title)
            else:
                print(f"  ✗ Failed: {result.error}")
                failed.append(title)

        except Exception as e:
            print(f"  ✗ Exception: {e}")
            failed.append(title)

    return published, failed


if __name__ == "__main__":
    published, failed = publish_remaining()

    print(f"\n{'='*60}")
    print(f"SUMMARY")
    print(f"Published: {len(published)}")
    print(f"Failed: {len(failed)}")
    print(f"{'='*60}")