"""
Data Cleanup Script
Cleans all scraped data and resets progress for fresh start
"""

import sys
import json
import shutil
from pathlib import Path

# Fix Unicode encoding on Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def cleanup_all_data():
    """Remove all scraped data and reset progress"""

    print("\n" + "="*60)
    print("🧹 DATA CLEANUP TOOL")
    print("="*60 + "\n")

    output_dir = Path("influencer_data")

    if not output_dir.exists():
        print("✅ No data directory found - nothing to clean!")
        return

    # Show what will be deleted
    print("📊 Current data:")
    print("-" * 60)

    for level in ["level_0", "level_1", "level_2"]:
        level_dir = output_dir / level / "data"
        if level_dir.exists():
            json_files = list(level_dir.glob("*.json"))
            print(f"  {level}: {len(json_files)} JSON files")

    # Check progress files
    progress_files = [
        "progress_level_1.json",
        "progress_level_2.json",
        "errors.json",
        "network_map.json"
    ]

    existing_progress = []
    for pf in progress_files:
        if (output_dir / pf).exists():
            existing_progress.append(pf)

    if existing_progress:
        print(f"\n  Progress files: {', '.join(existing_progress)}")

    print("-" * 60)

    # Ask for confirmation
    print("\n⚠️  WARNING: This will delete ALL scraped data!")
    print("   - All JSON files")
    print("   - All screenshots")
    print("   - All profile pictures")
    print("   - All progress tracking")
    print("   - Network maps")

    confirm = input("\n👉 Are you sure? Type 'YES' to confirm: ").strip()

    if confirm != "YES":
        print("\n❌ Cleanup cancelled.")
        return

    print("\n🧹 Cleaning data...")

    # Delete level directories
    deleted_counts = {"json": 0, "screenshots": 0, "profile_pics": 0}

    for level in ["level_0", "level_1", "level_2"]:
        level_path = output_dir / level
        if level_path.exists():
            # Count before deleting
            json_count = len(list((level_path / "data").glob("*.json")))
            screenshot_count = len(list((level_path / "screenshots").glob("*.png")))
            pic_count = len(list((level_path / "profile_pics").glob("*.jpg")))

            deleted_counts["json"] += json_count
            deleted_counts["screenshots"] += screenshot_count
            deleted_counts["profile_pics"] += pic_count

            # Delete the entire level directory
            shutil.rmtree(level_path)
            print(f"  ✅ Deleted {level}/ ({json_count} JSON, {screenshot_count} screenshots, {pic_count} pics)")

    # Delete progress files
    progress_deleted = 0
    for pf in progress_files:
        pf_path = output_dir / pf
        if pf_path.exists():
            pf_path.unlink()
            progress_deleted += 1

    if progress_deleted > 0:
        print(f"  ✅ Deleted {progress_deleted} progress/tracking files")

    # Also delete old data directories if they exist
    old_dirs = ["data", "screenshots", "profile_pics"]
    for old_dir in old_dirs:
        old_path = output_dir / old_dir
        if old_path.exists():
            shutil.rmtree(old_path)
            print(f"  ✅ Deleted old {old_dir}/ directory")

    print("\n" + "="*60)
    print("✅ CLEANUP COMPLETE!")
    print("="*60)
    print(f"\n📊 Summary:")
    print(f"  - {deleted_counts['json']} JSON files deleted")
    print(f"  - {deleted_counts['screenshots']} screenshots deleted")
    print(f"  - {deleted_counts['profile_pics']} profile pictures deleted")
    print(f"  - {progress_deleted} progress files deleted")
    print(f"\n✨ Ready for a fresh scraping run!")
    print("="*60 + "\n")


def cleanup_level_only(level):
    """Clean only a specific level (0, 1, or 2)"""

    print(f"\n🧹 Cleaning Level {level} data only...")

    output_dir = Path("influencer_data")
    level_path = output_dir / f"level_{level}"

    if not level_path.exists():
        print(f"✅ No Level {level} data found!")
        return

    # Count files
    json_count = len(list((level_path / "data").glob("*.json")))
    screenshot_count = len(list((level_path / "screenshots").glob("*.png")))
    pic_count = len(list((level_path / "profile_pics").glob("*.jpg")))

    print(f"  Found: {json_count} JSON, {screenshot_count} screenshots, {pic_count} pics")

    confirm = input(f"\n👉 Delete all Level {level} data? Type 'YES' to confirm: ").strip()

    if confirm != "YES":
        print("\n❌ Cleanup cancelled.")
        return

    # Delete
    shutil.rmtree(level_path)

    # Delete progress file for this level
    if level > 0:
        progress_file = output_dir / f"progress_level_{level}.json"
        if progress_file.exists():
            progress_file.unlink()
            print(f"  ✅ Deleted progress_level_{level}.json")

    print(f"\n✅ Level {level} data cleaned!")


def main():
    print("\n" + "="*60)
    print("🧹 INSTAGRAM SCRAPER - DATA CLEANUP")
    print("="*60 + "\n")

    print("Choose cleanup option:")
    print("  1️⃣  Clean ALL data (fresh start)")
    print("  2️⃣  Clean Level 0 only (seed account)")
    print("  3️⃣  Clean Level 1 only (following accounts)")
    print("  4️⃣  Clean Level 2 only (following's following)")
    print("  5️⃣  Cancel")
    print()

    choice = input("👉 Select: ").strip()

    if choice == "1":
        cleanup_all_data()
    elif choice == "2":
        cleanup_level_only(0)
    elif choice == "3":
        cleanup_level_only(1)
    elif choice == "4":
        cleanup_level_only(2)
    else:
        print("\n❌ Cancelled.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
