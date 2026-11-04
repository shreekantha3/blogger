#!/usr/bin/env python3
"""Create batch JSON files from article HTML files for paced publishing."""
import json
from pathlib import Path

articles = [
    ("articles/bmrcl-recruitment-2026-general-manager-post.html",
     "BMRCL Recruitment 2026: Apply Online/Offline for 1 General Manager Post",
     ["BMRCL Recruitment 2026", "General Manager BMRCL", "Bengaluru Metro Jobs", "BMRC Recruitment", "Karnataka Government Jobs"]),
    ("articles/ramanagara-district-court-recruitment-2026-stenographer-grade-iii.html",
     "Ramanagara District Court Recruitment 2026: Apply Online for 03 Stenographer Grade-III Posts",
     ["Ramanagara District Court Recruitment 2026", "Stenographer Grade-III", "Ramanagara Court Jobs", "District Court Stenographer", "Karnataka Judiciary Jobs"]),
    ("articles/kea-recruitment-2026-assistant-town-planner-junior-engineer.html",
     "KEA Recruitment 2026: Apply Online for 218 Assistant Town Planner, Junior Engineer (JE) Posts",
     ["KEA Recruitment 2026", "Assistant Town Planner KEA", "Junior Engineer KEA", "KEA JE Jobs", "Karnataka Engineering Jobs"]),
    ("articles/aiish-mysore-recruitment-2026-walk-in-interview.html",
     "AIISH Mysore Recruitment 2026: Walk-in Interview for 4 Project Assistant, Junior Research Fellow Posts",
     ["AIISH Mysore Recruitment 2026", "Junior Research Fellow AIISH", "Senior Research Fellow", "Project Assistant Mysore", "Research Fellow Karnataka"]),
    ("articles/kea-recruitment-2026-fda-sda-technical-non-technical.html",
     "KEA Recruitment 2026: Apply Online for 5431 FDA, SDA, Technical, Non-Technical Posts",
     ["KEA Recruitment 2026", "FDA KEA", "SDA KEA", "KEA Group C", "Karnataka Government Jobs"]),
    ("articles/nmpt-recruitment-2026-assistant-manager-senior-manager.html",
     "NMPT Recruitment 2026: Apply Offline for 3 Assistant Manager, Senior Manager Posts",
     ["NMPT Recruitment 2026", "Assistant Manager NMPT", "Senior Manager NMPT", "New Mangalore Port Jobs", "Port Jobs Karnataka"]),
    ("articles/recpdcl-recruitment-2026-executive-posts.html",
     "RECPDCL Recruitment 2026: Apply Online for 32 Executive Posts",
     ["RECPDCL Recruitment 2026", "Executive RECPDCL", "Senior Executive RECPDCL", "REC Jobs", "Power Sector Jobs"]),
    ("articles/rrc-hubli-recruitment-2026-goods-train-manager-je.html",
     "RRC Hubli Recruitment 2026: Apply Online for Goods Train Manager, Junior Engineer (JE) Posts",
     ["RRC Hubli Recruitment 2026", "Goods Train Manager", "Junior Engineer RRC Hubli", "GDCE RRC", "South Western Railway Jobs"]),
    ("articles/aai-recruitment-2026-consultant-posts.html",
     "AAI Recruitment 2026: Apply Online for 18 Consultant Posts",
     ["AAI Recruitment 2026", "Consultant AAI", "Airports Authority Jobs", "AAI Consultant", "Airport Jobs Chennai"]),
    ("articles/bel-recruitment-2026-probationary-engineer.html",
     "BEL Recruitment 2026: Apply Online for Probationary Engineer Posts (350 Vacancies)",
     ["BEL Recruitment 2026", "Probationary Engineer BEL", "BEL Engineer Jobs", "Bharat Electronics Jobs", "Defence PSU Jobs"]),
]

posts = []
for path, title, labels in articles:
    content = Path(path).read_text()
    posts.append({"title": title, "content": content, "labels": labels})

batch1 = {"posts": posts[:5]}
Path("data/batch1.json").write_text(json.dumps(batch1, indent=2))
print(f"Created data/batch1.json with {len(batch1['posts'])} posts")

batch2 = {"posts": posts[5:]}
Path("data/batch2.json").write_text(json.dumps(batch2, indent=2))
print(f"Created data/batch2.json with {len(batch2['posts'])} posts")
