#!/usr/bin/env python3
"""
Batch publish current events quizzes to Blogger.

Publishes 15 quizzes in 3 batches of 5 to gyanasangam.com.

Usage:
    python publish_current_events_quizzes.py
"""

import json
from pathlib import Path
from config import get_settings, setup_logging, get_logger
from core.blogger_client import BloggerClient
from core.models import BlogPost
from core.publishing import Publisher

# Current Events Quiz configuration - Batch 1
BATCH_1_QUIZZES = [
    {
        "file": "current-affairs-july-2026-india-quiz.html",
        "title": "Current Affairs July 2026 India Quiz: 25 MCQs on National Events",
        "labels": ["quiz", "current affairs", "july 2026", "kpsc", "upsc", "national events"]
    },
    {
        "file": "international-affairs-august-2026-quiz.html",
        "title": "International Affairs August 2026 Quiz: 25 MCQs on Global Events",
        "labels": ["quiz", "international affairs", "august 2026", "kpsc", "upsc", "foreign policy"]
    },
    {
        "file": "indian-economy-current-affairs-quiz.html",
        "title": "Indian Economy Current Affairs Quiz: 25 MCQs on Economic Developments",
        "labels": ["quiz", "economy", "current affairs", "kpsc", "upsc", "rbi", "gdp"]
    },
    {
        "file": "digital-india-initiatives-quiz.html",
        "title": "Digital India Initiatives Quiz: 25 MCQs on Digital Transformation",
        "labels": ["quiz", "digital india", "upi", "aadhaar", "kpsc", "upsc", "technology"]
    },
    {
        "file": "indian-banking-awareness-quiz.html",
        "title": "Indian Banking Awareness Quiz: 25 MCQs on Banking Sector",
        "labels": ["quiz", "banking", "rbi", "psb", "kpsc", "upsc", "economics"]
    }
]

# Batch 2
BATCH_2_QUIZZES = [
    {
        "file": "indian-science-awards-quiz.html",
        "title": "Indian Science Awards Quiz: 25 MCQs on Scientific Honors",
        "labels": ["quiz", "science awards", "padma", "bhatnagar", "kpsc", "upsc", "rewards"]
    },
    {
        "file": "government-schemes-2026-quiz.html",
        "title": "Government Schemes 2026 Quiz: 25 MCQs on Welfare Programs",
        "labels": ["quiz", "government schemes", "pm-kisan", "ayushman", "kpsc", "upsc", "welfare"]
    },
    {
        "file": "sports-achievements-2026-quiz.html",
        "title": "Sports Achievements 2026 Quiz: 25 MCQs on Indian Sports",
        "labels": ["quiz", "sports", "olympics", "khelo india", "kpsc", "upsc", "athletics"]
    },
    {
        "file": "international-organizations-quiz.html",
        "title": "International Organizations Quiz: 25 MCQs on Global Bodies",
        "labels": ["quiz", "international", "un", "who", "g20", "kpsc", "upsc", "diplomacy"]
    },
    {
        "file": "environmental-developments-quiz.html",
        "title": "Environmental Developments 2026 Quiz: 25 MCQs on Climate & Conservation",
        "labels": ["quiz", "environment", "climate", "renewable", "kpsc", "upsc", "conservation"]
    }
]

# Batch 3
BATCH_3_QUIZZES = [
    {
        "file": "defence-india-developments-quiz.html",
        "title": "Defence India Developments Quiz: 25 MCQs on Military Modernization",
        "labels": ["quiz", "defence", "drdo", "gaganyaan", "kpsc", "upsc", "military"]
    },
    {
        "file": "agricultural-developments-2026-quiz.html",
        "title": "Agricultural Developments 2026 Quiz: 25 MCQs on Farming Sector",
        "labels": ["quiz", "agriculture", "pm-kisan", "pmfby", "kpsc", "upsc", "farming"]
    },
    {
        "file": "health-sector-2026-quiz.html",
        "title": "Health Sector 2026 Quiz: 25 MCQs on Healthcare Developments",
        "labels": ["quiz", "health", "ayushman", "ndhm", "kpsc", "upsc", "healthcare"]
    },
    {
        "file": "education-policy-2026-quiz.html",
        "title": "Education Policy 2026 Quiz: 25 MCQs on NEP & Reforms",
        "labels": ["quiz", "education", "nep", "nmc", "kpsc", "upsc", "policy"]
    },
    {
        "file": "awards-honors-international-2026-quiz.html",
        "title": "Awards & Honors International 2026 Quiz: 25 MCQs on Global Recognition",
        "labels": ["quiz", "awards", "nobel", "padma", "kpsc", "upsc", "honors"]
    }
]

ALL_QUIZZES = BATCH_1_QUIZZES + BATCH_2_QUIZZES + BATCH_3_QUIZZES


def publish_quizzes(quiz_list, batch_name):
    """Publish a batch of quiz pages to Blogger."""
    settings = get_settings()
    setup_logging(level=settings.log_level)
    logger = get_logger("publish_current_events_quizzes")

    articles_dir = Path("articles")

    print(f"\n{'='*60}")
    print(f"Publishing {batch_name}: {len(quiz_list)} quiz pages to Blogger...")
    print(f"Target blog ID: {settings.blogger_blog_id}\n")

    success_count = 0

    for quiz in quiz_list:
        html_file = articles_dir / quiz["file"]

        if not html_file.exists():
            print(f"✗ File not found: {quiz['file']}")
            continue

        # Read HTML content
        content = html_file.read_text()

        print(f"Publishing: {quiz['title'][:50]}...")

        # Create post
        post = BlogPost(
            title=quiz["title"],
            content=content,
            labels=quiz["labels"]
        )

        # Publish
        try:
            publisher = Publisher()
            result = publisher.publish(post)

            if result.success:
                print(f"  ✓ Published successfully!")
                print(f"    Post ID: {result.post_id}")
                print(f"    URL: {result.url}\n")
                success_count += 1
            else:
                print(f"  ✗ Failed: {result.error}\n")

        except Exception as e:
            print(f"  ✗ Error: {e}\n")

    print(f"{'='*60}")
    print(f"{batch_name} complete: {success_count}/{len(quiz_list)} successful")

    return success_count


def main():
    """Publish all quizzes in batches of 5."""
    total_success = 0

    # Publish Batch 1
    success1 = publish_quizzes(BATCH_1_QUIZZES, "Batch 1")
    total_success += success1

    # Publish Batch 2
    success2 = publish_quizzes(BATCH_2_QUIZZES, "Batch 2")
    total_success += success2

    # Publish Batch 3
    success3 = publish_quizzes(BATCH_3_QUIZZES, "Batch 3")
    total_success += success3

    print(f"\n{'='*60}")
    print(f"Overall Publishing Summary")
    print(f"{'='*60}")
    print(f"Total successful: {total_success}/{len(ALL_QUIZZES)}")

    return total_success == len(ALL_QUIZZES)


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)