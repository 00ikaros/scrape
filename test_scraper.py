"""
Test script for Instagram scraper - Level 1 with 2 accounts
"""

import asyncio
import sys
import io
from instagram_scraper import InstagramScraper

# Fix Unicode encoding on Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

async def main():
    print("\n" + "="*60)
    print("🧪 TESTING LEVEL 1 SCRAPING (2 accounts)")
    print("="*60 + "\n")

    scraper = InstagramScraper()

    # Check if session exists
    session_exists = await scraper.load_session()

    if not session_exists:
        print("❌ No session found. Please run scraper_cli.py first to login.")
        print("   Run: python scraper_cli.py")
        print("   Then select option 1 or 2 to login manually/with credentials")
        return

    print("✅ Session loaded successfully!\n")

    # Test Level 1 scraping with only 2 accounts
    seed_username = "kimkardashian"
    max_accounts = 2

    print(f"Testing with seed: {seed_username}")
    print(f"Limiting to first {max_accounts} accounts\n")

    # Run Level 1 scraping
    await scraper.scrape_level_1(seed_username, max_accounts)

    # View progress
    print("\n" + "="*60)
    print("📊 VIEWING PROGRESS")
    print("="*60)
    scraper.view_progress()

    # Generate network map
    print("="*60)
    print("🗺️ GENERATING NETWORK MAP")
    print("="*60)
    scraper.generate_network_map(seed_username)

    print("\n✅ Test completed!")
    print("\nYou can now check:")
    print("  - influencer_data/level_0/data/ - Seed account data")
    print("  - influencer_data/level_1/data/ - Level 1 accounts data")
    print("  - influencer_data/progress_level_1.json - Progress tracking")
    print("  - influencer_data/network_map.json - Relationship map")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
