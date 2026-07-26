#!/usr/bin/env python3
"""
Direct publishing script for recruitment articles to Blogger.
Reads HTML files and publishes them with proper labels.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import get_settings, setup_logging
from core.publishing import Publisher
from core.models import BlogPost


def extract_meta_description(content: str) -> str:
    """Extract meta description from HTML content."""
    import re
    match = re.search(r'<strong>Meta Description:</strong>\s*(.+?)</p>', content, re.DOTALL)
    if match:
        return match.group(1).strip()
    return ""


def extract_keywords(content: str) -> list[str]:
    """Extract keywords from HTML content."""
    import re
    match = re.search(r'<strong>Keywords:</strong>\s*(.+?)</p>', content, re.DOTALL)
    if match:
        keywords_str = match.group(1).strip()
        return [k.strip() for k in keywords_str.split(',')]
    return []


def publish_recruitment_articles(batch_files: list[str], dry_run: bool = False):
    """Publish recruitment articles to Blogger."""
    settings = get_settings()
    setup_logging(
        level=settings.log_level,
        log_format=settings.log_format,
        log_file_path=settings.log_file_path,
    )

    base_path = Path(__file__).parent.parent
    all_articles = []

    # Load all batch files
    for batch_file in batch_files:
        batch_path = base_path / batch_file
        if batch_path.exists():
            with open(batch_path, 'r') as f:
                data = json.load(f)
            all_articles.extend(data['posts'])

    print(f"\nTotal articles to publish: {len(all_articles)}")

    published = []
    failed = []

    for article_data in all_articles:
        content_file = base_path / article_data['content_file']

        if not content_file.exists():
            print(f"  ✗ File not found: {content_file}")
            failed.append(article_data['title'])
            continue

        with open(content_file, 'r') as f:
            content = f.read()

        title = article_data['title']
        labels = article_data['labels']

        # Add additional labels
        meta_desc = extract_meta_description(content)
        keywords = extract_keywords(content)
        all_labels = labels + keywords[:3]  # Add top 3 keywords as labels

        # Clean up content - remove meta/keywords lines from actual content
        import re
        content_clean = re.sub(r'<hr>\s*<p><strong>Keywords:</strong>.*$', '', content, flags=re.DOTALL)
        content_clean = re.sub(r'<p><strong>Meta Description:</strong>.*?</p>\s*<hr>', '', content_clean, flags=re.DOTALL)

        if dry_run:
            print(f"\n[DRY RUN] Would publish: {title}")
            print(f"  Labels: {all_labels}")
            published.append(title)
            continue

        try:
            post = BlogPost(
                title=title,
                content=content_clean,
                labels=all_labels,
            )

            publisher = Publisher()
            result = publisher.publish(post)

            if result.success:
                print(f"\n✓ Published: {title}")
                print(f"  URL: {result.url}")
                published.append(title)
            else:
                print(f"\n✗ Failed to publish: {title}")
                print(f"  Error: {result.error}")
                failed.append(title)

        except Exception as e:
            print(f"\n✗ Exception for {title}: {e}")
            failed.append(title)

    return published, failed


if __name__ == "__main__":
    dry_run = "--dry-run" in sys.argv or "-n" in sys.argv

    batch_files = [
        "data/recruitment_batch_1.json",
        "data/recruitment_batch_2.json",
        "data/recruitment_batch_3.json",
    ]

    published, failed = publish_recruitment_articles(batch_files, dry_run=dry_run)

    print(f"\n{'='*60}")
    print(f"SUMMARY")
    print(f"Published: {len(published)}")
    print(f"Failed: {len(failed)}")
    print(f"{'='*60}")