#!/usr/bin/env python3
"""
Script to publish recruitment articles to Blogger in batches.
Uses the platform's publishing engine with SEO optimization.
"""

import json
import sys
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import get_settings, setup_logging
from core.publishing import Publisher
from core.models import BlogPost
from seo import SEOAnalyzer


def load_articles_from_json(json_file: str) -> list[dict]:
    """Load article data from JSON batch file."""
    with open(json_file, 'r') as f:
        data = json.load(f)

    articles = []
    base_path = Path(__file__).parent.parent

    for post in data['posts']:
        content_path = base_path / post['content_file']
        with open(content_path, 'r') as cf:
            content = cf.read()

        articles.append({
            'title': post['title'],
            'content': content,
            'labels': post['labels']
        })

    return articles


def check_seo_quality(title: str, content: str) -> int:
    """Check SEO quality of article."""
    analyzer = SEOAnalyzer()
    report = analyzer.analyze(title, content)
    return report.overall_score


def publish_batch(json_file: str, dry_run: bool = False):
    """Publish a batch of articles to Blogger."""
    settings = get_settings()
    setup_logging(
        level=settings.log_level,
        log_format=settings.log_format,
        log_file_path=settings.log_file_path,
    )

    articles = load_articles_from_json(json_file)

    print(f"\n=== Processing {len(articles)} articles ===")
    print(f"Source: {json_file}")

    published_count = 0
    failed_count = 0

    for article in articles:
        title = article['title']
        content = article['content']
        labels = article['labels']

        # SEO check
        seo_score = check_seo_quality(title, content)
        print(f"\nSEO Score for '{title[:50]}...': {seo_score}/100")

        if seo_score < 70:
            print(f"  ⚠ Low SEO score - may need optimization")

        if dry_run:
            print(f"  (Dry run - would publish to Blogger)")
            published_count += 1
            continue

        try:
            post = BlogPost(
                title=title,
                content=content,
                labels=labels,
            )

            publisher = Publisher()
            result = publisher.publish(post)

            if result.success:
                print(f"  ✓ Published successfully")
                print(f"    URL: {result.url}")
                published_count += 1
            else:
                print(f"  ✗ Failed: {result.error}")
                failed_count += 1

        except Exception as e:
            print(f"  ✗ Error: {e}")
            failed_count += 1

    print(f"\n=== Summary ===")
    print(f"Published: {published_count}")
    print(f"Failed: {failed_count}")

    return published_count, failed_count


if __name__ == "__main__":
    # Dry run mode for testing
    dry_run = "--dry-run" in sys.argv

    batches = [
        "data/recruitment_batch_1.json",
        "data/recruitment_batch_2.json",
        "data/recruitment_batch_3.json",
    ]

    total_published = 0
    total_failed = 0

    for batch in batches:
        if dry_run:
            print(f"\n{'='*60}")
            print(f"DRY RUN MODE - No actual publishing")

        published, failed = publish_batch(batch, dry_run=dry_run)
        total_published += published
        total_failed += failed

    print(f"\n{'='*60}")
    print(f"TOTAL - Published: {total_published}, Failed: {total_failed}")