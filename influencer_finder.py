"""Influencer Finder Tool — Pure Python CLI with SQLite database.

No external dependencies required. Uses only Python standard library
(sqlite3, csv, pathlib). Data persists in a local SQLite file.
"""

from __future__ import annotations

import csv
import sqlite3
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).resolve().parent / "influencers.db"
EXPORT_DIR = Path(__file__).resolve().parent / "exports"


@dataclass
class Influencer:
    """Structured record for a single influencer."""

    id: Optional[int]
    name: str
    platform: str
    category: Optional[str]
    followers: Optional[int]
    email: Optional[str]
    phone: Optional[str]
    handle: Optional[str]
    location: Optional[str]
    notes: Optional[str]
    created_at: Optional[str]


def init_db() -> None:
    """Initialize the SQLite database and create the influencers table."""
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS influencers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                platform TEXT NOT NULL DEFAULT 'Other',
                category TEXT,
                followers INTEGER,
                email TEXT,
                phone TEXT,
                handle TEXT,
                location TEXT,
                notes TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def add_influencer(
    name: str,
    platform: str,
    category: Optional[str],
    followers: Optional[int],
    email: Optional[str],
    phone: Optional[str],
    handle: Optional[str],
    location: Optional[str],
    notes: Optional[str],
) -> int:
    """Insert a new influencer and return its new ID."""
    if not name or not name.strip():
        raise ValueError("নাম খালি থাকতে পারবে না।")

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            INSERT INTO influencers
            (name, platform, category, followers, email, phone, handle, location, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name.strip(),
                platform or "Other",
                category.strip() if category else None,
                followers,
                email.strip() if email else None,
                phone.strip() if phone else None,
                handle.strip() if handle else None,
                location.strip() if location else None,
                notes.strip() if notes else None,
                created_at,
            ),
        )
        conn.commit()
        new_id = cursor.lastrowid
    return int(new_id) if new_id is not None else -1


def list_influencers(
    query: Optional[str] = None,
    platform: Optional[str] = None,
    min_followers: Optional[int] = None,
) -> list[Influencer]:
    """Fetch influencer records with optional search and filters."""
    sql = (
        "SELECT id, name, platform, category, followers, email, phone, "
        "handle, location, notes, created_at FROM influencers"
    )
    params: list = []
    conditions: list[str] = []

    if query:
        like = f"%{query.strip()}%"
        conditions.append("(name LIKE ? OR category LIKE ? OR handle LIKE ?)")
        params.extend([like, like, like])

    if platform:
        conditions.append("platform = ?")
        params.append(platform)

    if min_followers is not None:
        conditions.append("followers >= ?")
        params.append(min_followers)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " ORDER BY created_at DESC"

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql, params).fetchall()

    return [Influencer(**dict(row)) for row in rows]


def get_influencer(influencer_id: int) -> Optional[Influencer]:
    """Fetch a single influencer by ID."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT id, name, platform, category, followers, email, phone, "
            "handle, location, notes, created_at FROM influencers WHERE id = ?",
            (influencer_id,),
        ).fetchone()
    return Influencer(**dict(row)) if row else None


def update_influencer(
    influencer_id: int,
    name: str,
    platform: str,
    category: Optional[str],
    followers: Optional[int],
    email: Optional[str],
    phone: Optional[str],
    handle: Optional[str],
    location: Optional[str],
    notes: Optional[str],
) -> None:
    """Update an existing influencer record."""
    if not name or not name.strip():
        raise ValueError("নাম খালি থাকতে পারবে না।")

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            UPDATE influencers
            SET name = ?, platform = ?, category = ?, followers = ?,
                email = ?, phone = ?, handle = ?, location = ?, notes = ?
            WHERE id = ?
            """,
            (
                name.strip(),
                platform or "Other",
                category.strip() if category else None,
                followers,
                email.strip() if email else None,
                phone.strip() if phone else None,
                handle.strip() if handle else None,
                location.strip() if location else None,
                notes.strip() if notes else None,
                influencer_id,
            ),
        )
        conn.commit()


def delete_influencer(influencer_id: int) -> bool:
    """Delete an influencer by ID. Returns True if a row was deleted."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("DELETE FROM influencers WHERE id = ?", (influencer_id,))
        conn.commit()
        return cursor.rowcount > 0


def platform_stats() -> list[tuple[str, int]]:
    """Return count of influencers per platform."""
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT platform, COUNT(*) FROM influencers GROUP BY platform ORDER BY COUNT(*) DESC"
        ).fetchall()
    return [(row[0], row[1]) for row in rows]


def export_csv(path: Path) -> int:
    """Export all influencers to a CSV file. Returns number of rows written."""
    records = list_influencers()
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "ID", "নাম", "প্ল্যাটফর্ম", "ক্যাটাগরি", "ফলোয়ার",
                "ইমেইল", "ফোন", "হ্যান্ডল", "লোকেশন", "নোট", "সreja_time"
            ]
        )
        for r in records:
            writer.writerow(
                [
                    r.id, r.name, r.platform, r.category or "", r.followers or "",
                    r.email or "", r.phone or "", r.handle or "",
                    r.location or "", r.notes or "", r.created_at or ""
                ]
            )
    return len(records)


def input_non_empty(prompt: str) -> str:
    """Prompt user until a non-empty value is entered."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("❌ এই ক্ষেত্রটি খালি থাকতে পারবে না।")


def input_optional(prompt: str) -> Optional[str]:
    """Prompt user for an optional string value."""
    value = input(prompt).strip()
    return value or None


def input_int_optional(prompt: str) -> Optional[int]:
    """Prompt user for an optional integer value. Returns None on EOF."""
    try:
        value = input(prompt).strip()
    except EOFError:
        return None
    if not value:
        return None
    if value.isdigit():
        return int(value)
    print("❌ দয়া করে একটি সঠিক সংখ্যা লিখুন।")
    return None


def press_enter_to_continue() -> None:
    """Pause until user presses Enter."""
    input("\n[enter চাপ করে আগewayে যান...]")


def print_header(title: str) -> None:
    """Print a section header."""
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)


def print_influencer_table(records: list[Influencer]) -> None:
    """Print influencer records in a table format."""
    if not records:
        print("\n⚠️  কোনো ইনফ্লুয়েন্সার পাওয়া যায়নি।")
        return

    print(f"\n📋 মোট {len(records)}টি ইনফ্লুয়েন্সার পাওয়া গেছে:\n")
    print("-" * 110)
    print(
        f"{'ID':<5} | {'নাম':<20} | {'প্ল্যাটফর্ম':<12} | {'ক্যাটাগরি':<15} | "
        f"{'ফলোয়ার':<12} | {'ইমেইল':<20} | {'ফোন':<12}"
    )
    print("-" * 110)
    for inf in records:
        print(
            f"{str(inf.id or ''):<5} | {inf.name:<20} | {inf.platform:<12} | "
            f"{str(inf.category or '—'):<15} | {str(inf.followers or '—'):<12} | "
            f"{str(inf.email or '—'):<20} | {str(inf.phone or '—'):<12}"
        )
    print("-" * 110)


def print_platform_stats() -> None:
    """Print platform-wise statistics."""
    stats = platform_stats()
    if not stats:
        print("\n⚠️  কোনো ডেটা নেই।")
        return
    print("\n📊 প্ল্যাটফর্ম অনুযায়ী ইনফ্লুয়েন্সার:")
    print("-" * 40)
    for platform, count in stats:
        print(f"  {platform:<15} : {count}")
    print("-" * 40)


def menu_add() -> None:
    """Handle adding a new influencer."""
    print_header("নতুন ইনফ্লুয়েন্সার যোগ করুন")
    try:
        name = input_non_empty("নাম: ")
        print("প্ল্যাটফর্ম নির্বাচন করুন: 1) Instagram  2) YouTube  3) TikTok  4) LinkedIn  5) Facebook  6) Twitter  7) অন্যান্য")
        platform_choice = input("অপশন (1-7): ").strip()
        platform_map = {
            "1": "Instagram", "2": "YouTube", "3": "TikTok",
            "4": "LinkedIn", "5": "Facebook", "6": "Twitter", "7": "Other",
        }
        platform = platform_map.get(platform_choice, "Other")
        category = input_optional("ক্যাটাগরি (যেমন: ফ্যাশন, টেক, ট্রাভেল): ")
        followers = input_int_optional("ফলোয়ার কাউন্ট: ")
        email = input_optional("ইমেইল: ")
        phone = input_optional("ফোন নম্বর: ")
        handle = input_optional("হ্যান্ডল @ (ইনস্টাগ্রাম/টিকটক): ")
        location = input_optional("লোকেশন: ")
        notes = input_optional("নোট / মন্তব্য: ")

        new_id = add_influencer(
            name=name, platform=platform, category=category, followers=followers,
            email=email, phone=phone, handle=handle, location=location, notes=notes,
        )
        print(f"\n✅ ইনফ্লুয়েন্সার সফলভাবে সংরক্ষণ করা হয়েছে (ID: {new_id})।")
    except ValueError as exc:
        print(f"\n❌ ত্রুটি: {exc}")
    press_enter_to_continue()


def menu_list() -> None:
    """Handle listing influencers with optional search/filter."""
    print_header("ইনফ্লুয়েন্সার তালিকা")
    print("খোঁজা দিতে (নাম/ক্যাটাগরি/হ্যান্ডল) অথবা[enter] চাপ করে সব দেখুন:")

    # Read query input - may fail in piped mode, so handle gracefully
    try:
        query_line = input().strip()
    except EOFError:
        query_line = ""
    query = query_line if query_line else None

    print("প্ল্যাটফর্ম ফিল্টার: 1) সব  2) Instagram  3) YouTube  4) TikTok  5) LinkedIn  6) Facebook  7) Twitter  8) অন্যান্য")
    try:
        platform_choice = input().strip()
    except EOFError:
        platform_choice = "1"
    platform_map = {
        "2": "Instagram", "3": "YouTube", "4": "TikTok",
        "5": "LinkedIn", "6": "Facebook", "7": "Twitter", "8": "Other",
    }
    platform = platform_map.get(platform_choice) if platform_choice != "1" else None

    min_followers = input_int_optional("ন্যূনতম ফলোয়ার (খালি রাখলে সব): ")

    records = list_influencers(query=query, platform=platform, min_followers=min_followers)
    print_influencer_table(records)
    press_enter_to_continue()


def menu_edit() -> None:
    """Handle editing an existing influencer."""
    print_header("ইনফ্লুয়েন্সার সম্পাদনা করুন")
    try:
        inf_id = int(input("ইনফ্লুয়েন্সারের ID লিখুন: ").strip())
    except ValueError:
        print("❌ সঠিক ID লিখুন।")
        press_enter_to_continue()
        return

    inf = get_influencer(inf_id)
    if inf is None:
        print("❌ এই ID-ի কোনো ইনফ্লুಯেন্সার পাওয়া যায়নি।")
        press_enter_to_continue()
        return

    print(f"\nবর্তমান তথ্য: {inf.name} | {inf.platform} | {inf.category or '—'}")
    name = input(f"নাম [{inf.name}]: ").strip() or inf.name
    print("প্ল্যাটফর্ম: 1) Instagram  2) YouTube  3) TikTok  4) LinkedIn  5) Facebook  6) Twitter  7) অন্যান্য")
    platform_choice = input(f"অপশন (১-৭, বর্তমান: {inf.platform}): ").strip()
    platform_map = {
        "1": "Instagram", "2": "YouTube", "3": "TikTok",
        "4": "LinkedIn", "5": "Facebook", "6": "Twitter", "7": "Other",
    }
    platform = platform_map.get(platform_choice, inf.platform)
    category = input(f"ক্যাটাগরি [{inf.category or ''}]: ").strip() or inf.category
    followers_str = input(f"ফলোয়ার [{inf.followers or ''}]: ").strip()
    followers = int(followers_str) if followers_str.isdigit() else inf.followers
    email = input(f"ইমেইল [{inf.email or ''}]: ").strip() or inf.email
    phone = input(f"ফোন [{inf.phone or ''}]: ").strip() or inf.phone
    handle = input(f"হ্যান্ডল [{inf.handle or ''}]: ").strip() or inf.handle
    location = input(f"লোকেশন [{inf.location or ''}]: ").strip() or inf.location
    notes = input(f"নোট [{inf.notes or ''}]: ").strip() or inf.notes

    try:
        update_influencer(
            influencer_id=inf_id, name=name, platform=platform, category=category,
            followers=followers, email=email, phone=phone, handle=handle,
            location=location, notes=notes,
        )
        print("\n✅ তথ্য আপডেট করা হয়েছে।")
    except ValueError as exc:
        print(f"\n❌ ত্রুটি: {exc}")
    press_enter_to_continue()


def menu_delete() -> None:
    """Handle deleting an influencer."""
    print_header("ইনফ্লুয়েন্সার মুছে ফেলুন")
    try:
        inf_id = int(input("ইনফ্লুয়েন্সারের ID লিখুন: ").strip())
    except ValueError:
        print("❌ সঠিক ID লিখুন।")
        press_enter_to_continue()
        return

    inf = get_influencer(inf_id)
    if inf is None:
        print("❌ এই ID_->র কোনো ইনফ্লুয়েন্সার পাওয়া যায়নি।")
        press_enter_to_continue()
        return

    confirm = input(f"আপনি কি '{inf.name}' ({inf.platform}) 을 মুছে ফেলতে চান? (y/n): ").strip().lower()
    if confirm == "y":
        if delete_influencer(inf_id):
            print("✅ ইনফ্লুয়েন্সার মুছে ফেলা হয়েছে।")
        else:
            print("❌ মুছে ফেলা যায়নি।")
    else:
        print("❌ বাতিল করা হয়েছে।")
    press_enter_to_continue()


def menu_export() -> None:
    """Handle exporting influencers to CSV."""
    print_header("এক্সপোর্ট (CSV)")
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = EXPORT_DIR / f"influencers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    try:
        count = export_csv(out_path)
        print(f"✅ {count}টি রেকর্ড এক্সপোর্ট করা হয়েছে:")
        print(f"   {out_path}")
    except Exception as exc:
        print(f"❌ এক্সপোর্টে ত্রুটি: {exc}")
    press_enter_to_continue()


def menu_stats() -> None:
    """Show platform statistics."""
    print_header("প্ল্যাটফর্ম স্ট্যাটিস্টিকস")
    print_platform_stats()
    press_enter_to_continue()


def print_main_menu() -> None:
    """Print the main menu."""
    print_header("🎯 Influencer Finder Tool — মেনু")
    print("  1. নতুন ইনফ্লুয়েন্সার যোগ করুন")
    print("  2. ইনফ্লুয়েন্সার তালিকা দেখা / খোঁজা")
    print("  3. ইনফ্লুয়েন্সার সম্পাদনা করুন")
    print("  4. ইনফ্লুয়েন্সার মুছে ফেলুন")
    print("  5. প্ল্যাটফর্ম স্ট্যাটিস্টিকস")
    print("  6. CSV-এ এক্সপোর্ট করুন")
    print("  0. এক্সিট")
    print("-" * 60)


def main() -> None:
    """Entry point for the Influencer Finder CLI tool."""
    init_db()
    while True:
        print_main_menu()
        try:
            choice = input("অপশন বেছে নিন (0-6): ").strip()
        except EOFError:
            print("\n👈 ব্যবহারকারী দ্বারা বন্ধ করা হলো। ভালো থাকুন!\n")
            break

        if choice == "1":
            menu_add()
        elif choice == "2":
            menu_list()
        elif choice == "3":
            menu_edit()
        elif choice == "4":
            menu_delete()
        elif choice == "5":
            menu_stats()
        elif choice == "6":
            menu_export()
        elif choice == "0":
            print("\n👈 ডেটাবেস ভিত্তিক ইনফ্লুয়েন্সার ফাইন্ডার টুল বন্ধ করা হচ্ছে। ভালো থাকুন!\n")
            break
        else:
            print("❌ সঠিক অপশন বেছে নিন।")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👈 ব্যবহারকারী দ্বারা বন্ধ করা হলো। ভালো থাকুন!")
        sys.exit(0)
