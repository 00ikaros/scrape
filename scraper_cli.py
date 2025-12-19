"""
Instagram Scraper - Command Line Interface
Simple interface for scraping influencer data
"""

import asyncio
import sys
from instagram_scraper import InstagramScraper

# Fix Unicode encoding on Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def print_banner():
    print("\n" + "="*60)
    print("   📸 INSTAGRAM INFLUENCER SCRAPER")
    print("="*60 + "\n")


async def main():
    print_banner()
    
    scraper = InstagramScraper()
    
    # Check session
    session_exists = await scraper.load_session()
    
    if session_exists:
        print("✅ Session loaded - You are logged in!\n")
    else:
        print("❌ No session found - Login required\n")
        print("Choose login method:")
        print("  1️⃣  Manual Login (Browser opens - like 八爪鱼)")
        print("  2️⃣  Credentials Login (Enter username/password)")
        print()
        
        choice = input("👉 Select (1 or 2): ").strip()
        
        if choice == "1":
            print("\n🌐 Opening browser for manual login...")
            await scraper.login_manual()
        elif choice == "2":
            print("\n🔐 Credentials Login")
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            
            success = await scraper.login_credentials(username, password)
            if not success:
                print("❌ Login failed. Please try again.")
                return
        else:
            print("❌ Invalid choice")
            return
    
    # Main menu loop
    while True:
        print("\n" + "="*60)
        print("MAIN MENU")
        print("="*60)
        print("  1️⃣  Scrape single profile")
        print("  2️⃣  Scrape multiple profiles (batch)")
        print("  3️⃣  🌱 Scrape Level 1 (following list of seed account)")
        print("  4️⃣  🌳 Scrape Level 2 (following lists of Level 1 accounts)")
        print("  5️⃣  🚀 Full deep scrape (Level 1 + Level 2 in one go)")
        print("  6️⃣  📊 View progress/resume status")
        print("  7️⃣  🗺️  Generate network map")
        print("  8️⃣  Re-login")
        print("  9️⃣  Exit")
        print()

        choice = input("👉 Select option: ").strip()
        
        if choice == "1":
            print("\n" + "-"*60)
            username = input("Enter Instagram username: ").strip()
            
            if username:
                print(f"\n🚀 Starting scrape for @{username}...")
                result = await scraper.scrape_profile(username)
                
                if result:
                    print("\n" + "="*60)
                    print("✅ SCRAPING COMPLETED!")
                    print("="*60)
                    print(f"Username: {result.get('username')}")
                    print(f"Full Name: {result.get('full_name')}")
                    print(f"Followers: {result.get('followers_count')}")
                    print(f"Following: {result.get('following_count')}")
                    print(f"Following List: {len(result.get('following_list', []))} accounts")
                    print(f"Bio: {result.get('bio', '')[:100]}...")
                    print("="*60)
        
        elif choice == "2":
            print("\n" + "-"*60)
            print("Enter usernames separated by commas")
            print("Example: kimkardashian, kyliejenner, khloekardashian")
            usernames = input("\n👉 Usernames: ").strip()
            
            if usernames:
                user_list = [u.strip() for u in usernames.split(',')]
                
                print(f"\n🚀 Starting batch scrape for {len(user_list)} profiles...")
                
                for idx, username in enumerate(user_list, 1):
                    print(f"\n[{idx}/{len(user_list)}] Processing @{username}...")
                    await scraper.scrape_profile(username)
                    
                    if idx < len(user_list):
                        print("⏳ Waiting 10 seconds before next profile...")
                        await asyncio.sleep(10)
                
                print("\n✅ Batch scraping completed!")

        elif choice == "3":
            # Level 1 scraping
            print("\n" + "-"*60)
            print("🌱 LEVEL 1 SCRAPING")
            print("-"*60)
            seed_username = input("Enter seed username (e.g., kimkardashian): ").strip()

            if seed_username:
                # Ask about subset limit
                print("\nDo you want to limit the number of Level 1 accounts?")
                print("  1️⃣  Scrape all accounts")
                print("  2️⃣  Scrape a subset (e.g., first 50)")
                limit_choice = input("👉 Select: ").strip()

                max_accounts = None
                if limit_choice == "2":
                    max_input = input("Enter max number of accounts (e.g., 50): ").strip()
                    try:
                        max_accounts = int(max_input)
                    except:
                        print("⚠️ Invalid number, scraping all accounts")

                print(f"\n🚀 Starting Level 1 scrape for @{seed_username}...")
                await scraper.scrape_level_1(seed_username, max_accounts)

        elif choice == "4":
            # Level 2 scraping
            print("\n" + "-"*60)
            print("🌳 LEVEL 2 SCRAPING")
            print("-"*60)
            seed_username = input("Enter seed username: ").strip()

            if seed_username:
                # Ask about subset limit
                print("\nDo you want to limit the number of Level 1 accounts to process?")
                print("  1️⃣  Process all Level 1 accounts")
                print("  2️⃣  Process a subset (e.g., first 50)")
                limit_choice = input("👉 Select: ").strip()

                max_level1_accounts = None
                if limit_choice == "2":
                    max_input = input("Enter max number of Level 1 accounts (e.g., 50): ").strip()
                    try:
                        max_level1_accounts = int(max_input)
                    except:
                        print("⚠️ Invalid number, processing all accounts")

                print(f"\n🚀 Starting Level 2 scrape for @{seed_username}...")
                await scraper.scrape_level_2(seed_username, max_level1_accounts)

        elif choice == "5":
            # Full deep scrape
            print("\n" + "-"*60)
            print("🚀 FULL DEEP SCRAPE (Level 1 + Level 2)")
            print("-"*60)
            seed_username = input("Enter seed username: ").strip()

            if seed_username:
                # Ask about subset limits
                print("\nDo you want to limit the number of accounts?")
                print("  1️⃣  Scrape all (Level 1 + Level 2 complete)")
                print("  2️⃣  Limit Level 1 accounts")
                limit_choice = input("👉 Select: ").strip()

                max_level1 = None
                if limit_choice == "2":
                    max_input = input("Enter max Level 1 accounts (e.g., 50): ").strip()
                    try:
                        max_level1 = int(max_input)
                    except:
                        print("⚠️ Invalid number, scraping all accounts")

                print(f"\n🚀 Starting full deep scrape for @{seed_username}...")

                # Step 1: Level 1
                await scraper.scrape_level_1(seed_username, max_level1)

                # Step 2: Level 2
                print("\n" + "="*60)
                print("Moving to Level 2 scraping...")
                print("="*60 + "\n")
                await scraper.scrape_level_2(seed_username, max_level1)

                # Step 3: Generate network map
                print("\n" + "="*60)
                print("Generating network map...")
                print("="*60 + "\n")
                scraper.generate_network_map(seed_username)

        elif choice == "6":
            # View progress
            scraper.view_progress()

        elif choice == "7":
            # Generate network map
            print("\n" + "-"*60)
            seed_username = input("Enter seed username: ").strip()
            if seed_username:
                scraper.generate_network_map(seed_username)

        elif choice == "8":
            # Re-login
            print("\n🔐 Re-login")
            print("  1️⃣  Manual Login")
            print("  2️⃣  Credentials Login")

            login_choice = input("👉 Select: ").strip()

            if login_choice == "1":
                await scraper.login_manual()
            elif login_choice == "2":
                username = input("Username: ").strip()
                password = input("Password: ").strip()
                await scraper.login_credentials(username, password)

        elif choice == "9":
            # Exit
            print("\n👋 Goodbye!")
            break

        else:
            print("❌ Invalid option")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")