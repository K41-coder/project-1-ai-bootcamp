import sqlite3
import uuid
from pathlib import Path
from datetime import datetime

REPORT_DB = "nexora_reports.db"


def initialize_database():
    with sqlite3.connect(REPORT_DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS found_items (
                id TEXT PRIMARY KEY,
                item_name TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                found_at TEXT NOT NULL,
                posted_at TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        columns = [
            row[1] for row in conn.execute(
                "PRAGMA table_info(found_items)"
            ).fetchall()
        ]

        if "image_path" not in columns:
            conn.execute(
                "ALTER TABLE found_items ADD COLUMN image_path TEXT"
            )


def save_item_photo(photo):
    if photo is None:
        return None

    upload_dir = Path("item_photos")
    upload_dir.mkdir(exist_ok=True)

    extension = Path(photo.name).suffix.lower()

    if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise ValueError("Please upload a JPG, PNG, or WEBP image.")

    filename = f"{uuid.uuid4().hex}{extension}"
    image_path = upload_dir / filename
    image_path.write_bytes(photo.getvalue())

    return str(image_path)


def save_found_item(
    item_name,
    description,
    location,
    found_at,
    image_path=None
):
    if not item_name.strip():
        raise ValueError("Please enter the item name.")
    if not description.strip():
        raise ValueError("Please describe the item.")
    if not location.strip():
        raise ValueError("Please enter where it was found.")
    if not found_at.strip():
        raise ValueError("Please enter when it was found.")

    item_id = "FOUND-" + uuid.uuid4().hex[:8].upper()
    posted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(REPORT_DB) as conn:
        conn.execute("""
            INSERT INTO found_items
            (id, item_name, description, location,
             found_at, posted_at, status, image_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            item_id,
            item_name.strip(),
            description.strip(),
            location.strip(),
            found_at.strip(),
            posted_at,
            "Available",
            image_path
        ))

    return item_id


def save_campus_report(category, description, location):
    allowed_categories = [
        "Lost item",
        "Facility issue",
        "Service issue",
        "Other"
    ]

    if category not in allowed_categories:
        raise ValueError("Please choose a valid report category.")
    if not description.strip():
        raise ValueError("Please describe the problem.")
    if not location.strip():
        raise ValueError("Please enter where it happened.")

    report_id = "NEX-" + uuid.uuid4().hex[:8].upper()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(REPORT_DB) as conn:
        conn.execute("""
            INSERT INTO reports
            (id, category, description, location, created_at, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            report_id,
            category,
            description.strip(),
            location.strip(),
            created_at,
            "Submitted"
        ))

    return report_id