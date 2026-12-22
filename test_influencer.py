"""Test script for Influencer Finder Tool."""

import subprocess
import sys
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "influencers.db"
TOOL_PATH = Path(__file__).resolve().parent / "influencer_finder.py"


def run_with_input(inputs: list[str]) -> str:
    """Run the influencer finder with given inputs and return output."""
    cmd = [sys.executable, str(TOOL_PATH)]
    proc = subprocess.run(
        cmd,
        input="\n".join(inputs) + "\n",
        capture_output=True,
        text=True,
        timeout=30,
    )
    return proc.stdout + proc.stderr


def test_basic():
    """Test basic functionality: init, add, list."""
    print("=" * 60)
    print("TEST 1: Basic add and list")
    print("=" * 60)

    # Remove old DB
    if DB_PATH.exists():
        DB_PATH.unlink()

    # Add first influencer
    print("\n--- Adding influencer 1 ---")
    r1 = run_with_input([
        "1",                          # Menu option: Add
        "1",                          # Platform: Instagram
        "রাহিম খান",                 # Name
        "ফ্যাশন",                    # Category
        "75000",                      # Followers
        "rahim@example.com",        # Email
        "+8801712345678",            # Phone
        "@rahim_khan",               # Handle
        "ঢাকা",                     # Location
        "টপ ক্রিয়েটর",              # Notes
        "2",                          # Menu option: List
        "0",                          # Menu option: Exit
    ])

    output1 = r1[:2000] if len(r1) > 2000 else r1
    print(output1)
    print("...\n")

    if "সফলভাবে সংরক্ষণ" in r1:
        print("✅ First influencer added successfully")
    else:
        print("❌ First influencer not added")

    # Add second influencer
    print("\n--- Adding influencer 2 ---")
    r2 = run_with_input([
        "1",                          # Menu option: Add
        "2",                          # Platform: YouTube
        "আনা Begum",                 # Name
        "খাবার",                    # Category
        "120000",                     # Followers
        "ana@example.com",            # Email
        "+8801812345678",            # Phone
        "@ana_food",                 # Handle
        "ব Jamalpur",                # Location
        "খাবার ব্লগার",             # Notes
        "2",                          # Menu option: List
        "0",                          # Menu option: Exit
    ])

    output2 = r2[:2000] if len(r2) > 2000 else r2
    print(output2)
    print("...\n")

    if "সফলভাবে সংরক্ষণ" in r2:
        print("✅ Second influencer added successfully")
    else:
        print("❌ Second influencer not added")

    # List all
    print("\n--- Listing all influencers ---")
    r3 = run_with_input([
        "2",                          # Menu option: List
        "0",                          # Menu option: Exit
    ])

    output3 = r3[:3000] if len(r3) > 3000 else r3
    print(output3)
    print("...\n")

    # Check that we see both names
    if "রাহিম খান" in r3 and "আনা Begum" in r3:
        print("✅ Both influencers visible in list")
    else:
        print("❌ Not all influencers visible")

    # Export CSV
    print("\n--- Exporting to CSV ---")
    import time
    time.sleep(0.5)
    from influencer_finder import export_csv
    EXPORT_DIR = Path(__file__).resolve().parent / "exports"
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = EXPORT_DIR / f"test_{int(time.time())}.csv"
    count = export_csv(out_path)
    print(f"✅ Exported {count} records to {out_path}")

    if out_path.exists():
        content = out_path.read_text(encoding="utf-8")
        print(f"CSV preview (first 200 chars): {content[:200]}")
        out_path.unlink()

    print("\n" + "=" * 60)
    print("TEST 1 COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    test_basic()
