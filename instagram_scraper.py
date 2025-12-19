"""
Instagram Influencer Scraper with Login
Supports manual login and complete following list scraping
Enhanced with multi-level scraping (Level 0, 1, 2)
"""

import asyncio
import json
import os
import random
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright
import re

class InstagramScraper:
    def __init__(self, output_dir="influencer_data", session_file="session.json"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.session_file = Path(session_file)

        # Create level-based subdirectories
        for level in ["level_0", "level_1", "level_2"]:
            (self.output_dir / level / "data").mkdir(parents=True, exist_ok=True)
            (self.output_dir / level / "screenshots").mkdir(parents=True, exist_ok=True)
            (self.output_dir / level / "profile_pics").mkdir(parents=True, exist_ok=True)

        # Progress tracking files
        self.progress_level_1_file = self.output_dir / "progress_level_1.json"
        self.progress_level_2_file = self.output_dir / "progress_level_2.json"
        self.errors_file = self.output_dir / "errors.json"
        self.network_map_file = self.output_dir / "network_map.json"

        self.context = None
        self.page = None

        # Statistics for periodic breaks
        self.profiles_scraped_since_break = 0
    
    async def login_manual(self):
        """
        Manual login - User logs in via browser, we save session
        Similar to 八爪鱼 (Octoparse) approach
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            self.context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            page = await self.context.new_page()
            
            print("\n" + "="*60)
            print("🔐 MANUAL LOGIN REQUIRED")
            print("="*60)
            print("1. Browser will open Instagram login page")
            print("2. Please log in manually")
            print("3. After login, press ENTER in this terminal")
            print("="*60 + "\n")
            
            # Go to Instagram
            await page.goto("https://www.instagram.com/accounts/login/")
            
            # Wait for user to login manually
            input("👉 Press ENTER after you have logged in successfully...")
            
            # Save session cookies
            cookies = await self.context.cookies()
            session_data = {
                'cookies': cookies,
                'user_agent': await page.evaluate('navigator.userAgent'),
                'timestamp': datetime.now().isoformat()
            }
            
            with open(self.session_file, 'w') as f:
                json.dump(session_data, f, indent=2)
            
            print("✅ Session saved successfully!")
            
            await browser.close()
            return True
    
    async def login_credentials(self, username, password):
        """
        Automated login with credentials
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            self.context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            page = await self.context.new_page()
            
            print(f"🔐 Logging in as {username}...")
            
            try:
                # Go to login page
                await page.goto("https://www.instagram.com/accounts/login/")
                await asyncio.sleep(2)
                
                # Fill username
                await page.fill('input[name="username"]', username)
                await asyncio.sleep(1)
                
                # Fill password
                await page.fill('input[name="password"]', password)
                await asyncio.sleep(1)
                
                # Click login
                await page.click('button[type="submit"]')
                await asyncio.sleep(5)
                
                # Check if login successful
                # Look for "Save Your Login Info" dialog or home page elements
                try:
                    # Handle "Save Login Info" dialog
                    save_info_button = page.locator('button:has-text("Not Now")')
                    if await save_info_button.count() > 0:
                        await save_info_button.first.click()
                        await asyncio.sleep(2)
                except:
                    pass
                
                try:
                    # Handle "Turn on Notifications" dialog
                    notification_button = page.locator('button:has-text("Not Now")')
                    if await notification_button.count() > 0:
                        await notification_button.first.click()
                        await asyncio.sleep(2)
                except:
                    pass
                
                # Verify login by checking URL or elements
                current_url = page.url
                if "login" not in current_url:
                    print("✅ Login successful!")
                    
                    # Save session
                    cookies = await self.context.cookies()
                    session_data = {
                        'cookies': cookies,
                        'user_agent': await page.evaluate('navigator.userAgent'),
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    with open(self.session_file, 'w') as f:
                        json.dump(session_data, f, indent=2)
                    
                    await browser.close()
                    return True
                else:
                    print("❌ Login failed - still on login page")
                    await browser.close()
                    return False
                    
            except Exception as e:
                print(f"❌ Login error: {str(e)}")
                await browser.close()
                return False
    
    async def load_session(self):
        """Load saved session cookies"""
        if not self.session_file.exists():
            return False
        
        try:
            with open(self.session_file, 'r') as f:
                session_data = json.load(f)
            
            # Check if session is not too old (e.g., 7 days)
            saved_time = datetime.fromisoformat(session_data['timestamp'])
            if (datetime.now() - saved_time).days > 7:
                print("⚠️ Session expired (>7 days old)")
                return False
            
            return session_data
        except Exception as e:
            print(f"⚠️ Error loading session: {e}")
            return False
    
    async def scrape_profile(self, username, level=0, download_profile_pic=True):
        """
        Main scraping function with login support

        Args:
            username: Instagram username to scrape
            level: 0 (seed), 1 (following), 2 (following's following)
            download_profile_pic: Whether to download profile picture (False for level 2)
        """
        # Load session if exists
        session_data = await self.load_session()

        if not session_data:
            print("❌ No valid session found. Please login first!")
            print("Run: scraper.login_manual() or scraper.login_credentials()")
            return None

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent=session_data['user_agent']
            )

            # Add cookies
            await context.add_cookies(session_data['cookies'])

            page = await context.new_page()

            try:
                # Navigate to profile
                url = f"https://www.instagram.com/{username}/"
                print(f"\n🔍 Scraping: {url}")
                await page.goto(url, wait_until='domcontentloaded', timeout=60000)

                # Wait for content to load
                await page.wait_for_selector('header', timeout=30000)

                # Handle common popups
                try:
                    # Check for "Turn on Notifications" popup
                    not_now_button = page.locator('button:has-text("Not Now")')
                    if await not_now_button.count() > 0:
                        await not_now_button.first.click()
                        await asyncio.sleep(1)
                        print("   ℹ️ Dismissed notification popup")
                except:
                    pass

                await asyncio.sleep(3)  # Reduced from 10 to 3 seconds

                # Extract data
                profile_data = await self._extract_profile_data(page, username)

                # Take screenshot (with error handling)
                try:
                    screenshot_path = await self._take_screenshot(page, username, level)
                    profile_data['screenshot_path'] = screenshot_path
                except Exception as e:
                    print(f"⚠️ Screenshot failed: {e}")
                    profile_data['screenshot_path'] = None

                # Download profile picture (optional for level 2)
                if download_profile_pic:
                    try:
                        profile_pic_path = await self._download_profile_pic(page, username, level)
                        profile_data['profile_pic_path'] = profile_pic_path
                    except Exception as e:
                        print(f"⚠️ Profile pic download failed: {e}")
                        profile_data['profile_pic_path'] = None
                else:
                    profile_data['profile_pic_path'] = None

                # Get COMPLETE following list
                following_list = await self._get_complete_following_list(page, profile_data)
                profile_data['following_list'] = following_list

                # Save data
                self._save_data(username, profile_data, level)

                print(f"✅ Successfully scraped {username}")
                return profile_data

            except Exception as e:
                print(f"❌ Error scraping {username}: {str(e)}")
                import traceback
                traceback.print_exc()

                # Log error
                self._log_error(username, str(e), level)
                return None

            finally:
                await browser.close()
    
    async def _extract_profile_data(self, page, username):
        """
        Extract all profile information with IMPROVED fallback strategies
        """
        data = {
            'username': username,
            'scraped_at': datetime.now().isoformat()
        }

        # IMPROVEMENT: Wait for page to fully load
        try:
            await page.wait_for_selector('header', timeout=10000)
            await asyncio.sleep(1)  # Extra time for dynamic content
        except:
            print(f"   ⚠️ Header not found, page may not have loaded")

        try:
            # Full name
            full_name = await page.locator('header h2').first.inner_text()
            data['full_name'] = full_name.strip()
        except:
            data['full_name'] = None

        try:
            # Verified badge
            verified = await page.locator('svg[aria-label="Verified"]').count()
            data['verified'] = verified > 0
        except:
            data['verified'] = False

        try:
            # Stats - try multiple selectors
            # Method 1: Direct text extraction
            posts_elem = await page.locator('header a[href*="/p/"]').first.inner_text()
            data['posts_count'] = posts_elem.split()[0].replace(',', '').strip()
        except:
            data['posts_count'] = None

        try:
            # Followers
            followers_elem = await page.locator('a[href*="/followers/"]').first.inner_text()
            # Extract just the number
            match = re.search(r'([\d,\.]+[KMB]?)', followers_elem)
            data['followers_count'] = match.group(1) if match else followers_elem
        except:
            data['followers_count'] = None

        # IMPROVEMENT: Following count extraction with multiple fallback strategies
        following_count = None
        following_count_int = 0

        # Strategy 1: Primary selector
        try:
            following_elem = await page.locator('a[href*="/following/"]').first.inner_text()
            match = re.search(r'([\d,\.]+)', following_elem)
            following_count = match.group(1) if match else following_elem
            following_count_int = self._parse_count(following_count)
        except:
            pass

        # Strategy 2: Alternative selector (li elements in stats list)
        if following_count_int == 0:
            try:
                # Try finding by list structure
                stats_list = await page.locator('header ul li').all()
                for li in stats_list:
                    text = await li.inner_text()
                    if 'following' in text.lower():
                        match = re.search(r'([\d,\.]+[KMB]?)', text)
                        if match:
                            following_count = match.group(1)
                            following_count_int = self._parse_count(following_count)
                            print(f"   ✅ Following count extracted via fallback: {following_count}")
                            break
            except:
                pass

        # Strategy 3: Try parsing from page metadata (window._sharedData)
        if following_count_int == 0:
            try:
                shared_data = await page.evaluate('''() => {
                    return window._sharedData || null;
                }''')

                if shared_data:
                    # Navigate through the nested structure to find following count
                    entry_data = shared_data.get('entry_data', {})
                    profile_page = entry_data.get('ProfilePage', [{}])[0]
                    graphql = profile_page.get('graphql', {})
                    user = graphql.get('user', {})
                    edge_follow = user.get('edge_follow', {})
                    count = edge_follow.get('count', 0)

                    if count > 0:
                        following_count = str(count)
                        following_count_int = count
                        print(f"   ✅ Following count extracted from metadata: {following_count}")
            except:
                pass

        # Strategy 4: Last resort - check if page loaded at all
        if following_count_int == 0:
            try:
                # Check if we can find the following link at all
                following_link_exists = await page.locator('a[href*="/following/"]').count()
                if following_link_exists == 0:
                    print(f"   ⚠️ Following link not found - profile may be private or page didn't load")
            except:
                pass

        data['following_count'] = following_count
        data['following_count_int'] = following_count_int

        try:
            # Bio
            bio_section = await page.locator('header section').nth(2).inner_text()
            data['bio'] = bio_section.strip()
        except:
            data['bio'] = None

        try:
            # External link
            link_element = await page.locator('a[href*="http"][target="_blank"]').first.get_attribute('href')
            data['external_link'] = link_element
        except:
            data['external_link'] = None

        try:
            # Email
            bio_text = data.get('bio', '')
            email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', bio_text)
            data['email'] = email_match.group(0) if email_match else None
        except:
            data['email'] = None

        return data
    
    def _parse_count(self, count_str):
        """Parse count string like '342', '1.2K', '5M' to integer"""
        if not count_str:
            return 0
        
        count_str = str(count_str).replace(',', '').strip()
        
        if 'K' in count_str:
            return int(float(count_str.replace('K', '')) * 1000)
        elif 'M' in count_str:
            return int(float(count_str.replace('M', '')) * 1000000)
        elif 'B' in count_str:
            return int(float(count_str.replace('B', '')) * 1000000000)
        else:
            try:
                return int(float(count_str))
            except:
                return 0
    
    def _extract_usernames_from_modal(self, user_links):
        """
        IMPROVEMENT: Extract and validate usernames from modal links
        Filters out invalid usernames and non-profile links
        """
        import re

        usernames = set()
        # Valid Instagram username pattern: alphanumeric, underscore, dot (1-30 chars)
        username_pattern = re.compile(r'^[a-zA-Z0-9._]{1,30}$')

        # Patterns to exclude (not user profiles)
        exclude_patterns = [
            'p/',           # Posts
            'reel/',        # Reels
            'tv/',          # IGTV
            'explore/',     # Explore
            'stories/',     # Stories
            'direct/',      # Direct messages
            'accounts/',    # Account settings
        ]

        for link in user_links:
            try:
                # Get href synchronously from already fetched links
                href = link.get('href', '')
                if not href or not href.startswith('/'):
                    continue

                # Remove leading/trailing slashes
                href_clean = href.strip('/')

                # Skip if it matches exclude patterns
                if any(pattern in href_clean for pattern in exclude_patterns):
                    continue

                # Extract potential username (first segment)
                parts = href_clean.split('/')
                potential_username = parts[0]

                # Validate username format
                if username_pattern.match(potential_username):
                    usernames.add(potential_username)

            except Exception:
                continue

        return usernames

    async def _get_complete_following_list(self, page, profile_data):
        """
        Get COMPLETE following list by scrolling until we match the count
        IMPROVED: Better retry logic, username validation, and modal detection
        """
        following_list = []
        expected_count = profile_data.get('following_count_int', 0)

        print(f"\n👥 Collecting following list (Expected: {expected_count})...")

        try:
            # Click "following" link
            following_link = page.locator('a[href*="/following/"]').first
            await following_link.click()

            # IMPROVEMENT: Try multiple modal selectors with fallback
            modal = None
            modal_selectors = [
                'div[role="dialog"]',
                'div[role="presentation"] div[role="dialog"]',
                'div._aano',  # Instagram's specific class
            ]

            for selector in modal_selectors:
                try:
                    await page.wait_for_selector(selector, timeout=5000)
                    modal = page.locator(selector).first
                    # Verify modal contains user links
                    test_links = await page.locator(f'{selector} a[href^="/"]').count()
                    if test_links > 0:
                        print(f"   ✅ Modal detected using selector: {selector}")
                        break
                except:
                    continue

            if not modal:
                print(f"   ❌ Could not detect following modal")
                return []

            await asyncio.sleep(3)  # Let it fully load
            print(f"   🎯 Modal opened, starting scroll...")

            previous_count = 0
            no_change_count = 0
            max_scrolls = 3000  # Increased safety limit for very large lists
            scroll_count = 0
            consecutive_retries = 0

            # IMPROVEMENT: Dynamic threshold based on expected count
            # For larger lists, be more patient
            if expected_count > 1000:
                max_no_change = 100
            elif expected_count > 500:
                max_no_change = 75
            elif expected_count > 0:
                max_no_change = 50
            else:
                max_no_change = 30  # Unknown size, be moderately patient

            # Initial extraction before scrolling
            await asyncio.sleep(2)
            user_links = await page.locator('div[role="dialog"] a[href^="/"]').all()

            # Convert Playwright elements to simple dict for _extract_usernames_from_modal
            links_data = []
            for link in user_links:
                try:
                    href = await link.get_attribute('href')
                    links_data.append({'href': href})
                except:
                    continue

            all_users = self._extract_usernames_from_modal(links_data)

            previous_count = len(all_users)
            print(f"   📊 Initial load: {previous_count} accounts")

            # Keep scrolling until we get all users
            while scroll_count < max_scrolls:
                scroll_count += 1

                # Step 1: Wait 2-3 seconds BEFORE scrolling
                scroll_delay = random.uniform(2, 3)
                await asyncio.sleep(scroll_delay)

                # Step 2: Scroll down using MOUSE WHEEL (only method that works)
                try:
                    # Get modal bounding box
                    box = await modal.bounding_box()
                    if box:
                        # Move mouse to center of modal
                        center_x = box['x'] + box['width'] / 2
                        center_y = box['y'] + box['height'] / 2

                        # Mouse wheel scroll down (deltaY positive = scroll down)
                        await page.mouse.move(center_x, center_y)
                        await page.mouse.wheel(0, 500)  # Scroll down 500 pixels
                        await asyncio.sleep(0.5)
                except Exception as e:
                    print(f"\n   ⚠️ Scroll error: {e}")
                    pass

                # Step 3: Scrape current visible usernames with IMPROVED validation
                user_links = await page.locator('div[role="dialog"] a[href^="/"]').all()

                # Convert to simple dict
                links_data = []
                for link in user_links:
                    try:
                        href = await link.get_attribute('href')
                        links_data.append({'href': href})
                    except:
                        continue

                new_users = self._extract_usernames_from_modal(links_data)
                all_users.update(new_users)

                current_count = len(all_users)

                # Progress indicator - show every scroll
                progress = (current_count / expected_count * 100) if expected_count > 0 else 0
                print(f"   📊 Scroll {scroll_count}: Collected {current_count}/{expected_count} ({progress:.1f}%)", end='\r')

                # Check if we've collected all
                if expected_count > 0 and current_count >= expected_count:
                    following_list = list(all_users)
                    print(f"\n   ✅ Complete! Collected all {current_count} accounts after {scroll_count} scrolls")
                    break

                # Step 4: IMPROVED retry logic with scroll-back
                if current_count == previous_count:
                    no_change_count += 1

                    # IMPROVEMENT: More aggressive retry strategy at different intervals
                    if no_change_count >= 5 and no_change_count % 5 == 0:
                        retry_num = no_change_count // 5
                        print(f"\n   🔄 Retry {retry_num}: No new data, trying recovery strategies...")

                        # Strategy 1: Aggressive scroll burst
                        for retry_scroll in range(5):
                            try:
                                box = await modal.bounding_box()
                                if box:
                                    center_x = box['x'] + box['width'] / 2
                                    center_y = box['y'] + box['height'] / 2
                                    await page.mouse.move(center_x, center_y)
                                    await page.mouse.wheel(0, 1000)  # Bigger scroll
                                    await asyncio.sleep(0.8)
                            except:
                                pass

                        # Strategy 2: Scroll back up then down (unstick the list)
                        if retry_num % 2 == 0:
                            try:
                                print(f"   🔙 Scrolling back up to unstick list...")
                                box = await modal.bounding_box()
                                if box:
                                    center_x = box['x'] + box['width'] / 2
                                    center_y = box['y'] + box['height'] / 2
                                    await page.mouse.move(center_x, center_y)
                                    # Scroll up
                                    await page.mouse.wheel(0, -2000)
                                    await asyncio.sleep(2)
                                    # Scroll back down
                                    await page.mouse.wheel(0, 2500)
                                    await asyncio.sleep(2)
                            except:
                                pass

                        # Re-check for new data
                        user_links = await page.locator('div[role="dialog"] a[href^="/"]').all()

                        # Convert to simple dict
                        links_data = []
                        for link in user_links:
                            try:
                                href = await link.get_attribute('href')
                                links_data.append({'href': href})
                            except:
                                continue

                        new_users = self._extract_usernames_from_modal(links_data)
                        all_users.update(new_users)
                        new_count = len(all_users)

                        # If we found new data, reset counter and continue
                        if new_count > current_count:
                            print(f"   ✅ Retry successful! Found {new_count - current_count} new accounts")
                            no_change_count = 0
                            previous_count = new_count
                            consecutive_retries = 0
                            continue
                        else:
                            consecutive_retries += 1

                    # IMPROVEMENT: Dynamic quit threshold based on list size
                    if no_change_count >= max_no_change:
                        following_list = list(all_users)
                        print(f"\n   ⚠️ Stopped after {scroll_count} scrolls and {no_change_count//5} retries")
                        print(f"   📊 Collected {current_count}/{expected_count} accounts ({progress:.1f}%)")

                        # IMPROVEMENT: Detect if we've likely reached the end
                        if expected_count == 0:
                            print(f"   ℹ️ No expected count available, collected all visible accounts")
                        elif current_count >= expected_count * 0.95:
                            print(f"   ✅ Likely complete (within 5% of expected)")
                        else:
                            print(f"   ⚠️ May be incomplete - missing {expected_count - current_count} accounts")
                        break
                else:
                    # Step 5: New data found, reset counter
                    no_change_count = 0
                    previous_count = current_count
                    consecutive_retries = 0

            # Close modal
            try:
                close_button = page.locator('svg[aria-label="Close"]').first
                await close_button.click()
                await asyncio.sleep(1)
            except:
                # Try alternative close methods
                try:
                    await page.keyboard.press('Escape')
                    await asyncio.sleep(1)
                except:
                    pass

            print(f"   📝 Final count: {len(following_list)} accounts scraped")

        except Exception as e:
            print(f"\n   ❌ Following list error: {e}")
            import traceback
            traceback.print_exc()

        return following_list
    
    async def _take_screenshot(self, page, username, level=0):
        """Take full page screenshot"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        level_dir = f"level_{level}"
        screenshot_path = self.output_dir / level_dir / "screenshots" / f"{username}_{timestamp}.png"

        await page.screenshot(path=str(screenshot_path), full_page=True)
        print(f"📸 Screenshot saved: {screenshot_path}")

        return str(screenshot_path)

    async def _download_profile_pic(self, page, username, level=0):
        """Download profile picture"""
        try:
            img_element = await page.locator('header img[alt*="profile picture"]').first
            img_url = await img_element.get_attribute('src')

            if img_url:
                import aiohttp
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                level_dir = f"level_{level}"
                pic_path = self.output_dir / level_dir / "profile_pics" / f"{username}_{timestamp}.jpg"

                async with aiohttp.ClientSession() as session:
                    async with session.get(img_url) as resp:
                        if resp.status == 200:
                            pic_path.write_bytes(await resp.read())
                            print(f"🖼️ Profile pic saved: {pic_path}")
                            return str(pic_path)
        except Exception as e:
            print(f"⚠️ Profile pic download error: {e}")

        return None

    def _save_data(self, username, data, level=0):
        """Save scraped data to JSON"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        level_dir = f"level_{level}"
        filename = self.output_dir / level_dir / "data" / f"{username}_{timestamp}.json"

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"💾 Data saved: {filename}")

    # ==================== HELPER METHODS ====================

    def _log_error(self, username, error_msg, level):
        """Log errors to errors.json"""
        errors = []
        if self.errors_file.exists():
            with open(self.errors_file, 'r', encoding='utf-8') as f:
                try:
                    errors = json.load(f)
                except:
                    errors = []

        errors.append({
            'username': username,
            'level': level,
            'error': error_msg,
            'timestamp': datetime.now().isoformat()
        })

        with open(self.errors_file, 'w', encoding='utf-8') as f:
            json.dump(errors, f, indent=2, ensure_ascii=False)

    def _load_progress(self, level):
        """Load progress tracking file for a specific level"""
        progress_file = self.progress_level_1_file if level == 1 else self.progress_level_2_file
        if progress_file.exists():
            with open(progress_file, 'r', encoding='utf-8') as f:
                try:
                    return json.load(f)
                except:
                    return {}
        return {}

    def _save_progress(self, level, progress_data):
        """Save progress tracking file for a specific level"""
        progress_file = self.progress_level_1_file if level == 1 else self.progress_level_2_file
        with open(progress_file, 'w', encoding='utf-8') as f:
            json.dump(progress_data, f, indent=2, ensure_ascii=False)

    def _is_already_scraped(self, username, level):
        """Check if username has already been scraped at this level"""
        progress = self._load_progress(level)
        return username in progress.get('completed', [])

    def _mark_as_completed(self, username, level):
        """Mark username as completed in progress tracking"""
        progress = self._load_progress(level)
        if 'completed' not in progress:
            progress['completed'] = []
        if username not in progress['completed']:
            progress['completed'].append(username)
        self._save_progress(level, progress)

    async def _random_delay(self):
        """Random delay between 10-15 seconds"""
        delay = random.uniform(10, 15)
        print(f"⏳ Waiting {delay:.1f} seconds...")
        await asyncio.sleep(delay)

    async def _check_periodic_break(self):
        """Check if we need a periodic break (every 50 profiles)"""
        self.profiles_scraped_since_break += 1
        if self.profiles_scraped_since_break >= 50:
            break_time = random.uniform(180, 300)  # 3-5 minutes
            print(f"\n{'='*60}")
            print(f"☕ Taking a break for {break_time/60:.1f} minutes (scraped 50 profiles)")
            print(f"{'='*60}\n")
            await asyncio.sleep(break_time)
            self.profiles_scraped_since_break = 0

    # ==================== LEVEL SCRAPING METHODS ====================

    async def scrape_level_1(self, seed_username, max_accounts=None):
        """
        Scrape Level 1: All accounts in the seed's following list

        Args:
            seed_username: The seed account (e.g., "kimkardashian")
            max_accounts: Optional limit (e.g., 50 for first 50 accounts)
        """
        print(f"\n{'='*60}")
        print(f"🌱 LEVEL 1 SCRAPING: {seed_username}")
        print(f"{'='*60}\n")

        # First, get the seed's following list
        print("Step 1: Getting seed account's following list...")
        seed_data = await self.scrape_profile(seed_username, level=0)

        if not seed_data:
            print("❌ Failed to get seed account data")
            return

        following_list = seed_data.get('following_list', [])
        print(f"\n✅ Found {len(following_list)} accounts in following list")

        # Apply limit if specified
        if max_accounts:
            following_list = following_list[:max_accounts]
            print(f"📌 Limiting to first {max_accounts} accounts")

        # Load progress
        progress = self._load_progress(1)
        if 'seed_username' not in progress:
            progress['seed_username'] = seed_username
            progress['total_accounts'] = len(following_list)
            progress['completed'] = []
            self._save_progress(1, progress)

        # Scrape each account
        print(f"\n{'='*60}")
        print(f"Step 2: Scraping {len(following_list)} Level 1 accounts")
        print(f"{'='*60}\n")

        for idx, username in enumerate(following_list, 1):
            # Check if already scraped
            if self._is_already_scraped(username, 1):
                print(f"[{idx}/{len(following_list)}] ⏭️ Skipping {username} (already scraped)")
                continue

            print(f"\n{'='*60}")
            print(f"[{idx}/{len(following_list)}] Processing @{username}")
            print(f"{'='*60}")

            # Scrape profile
            result = await self.scrape_profile(username, level=1)

            if result:
                self._mark_as_completed(username, 1)
                print(f"✅ Completed {username} ({len(progress['completed'])}/{len(following_list)})")
            else:
                print(f"⚠️ Failed to scrape {username}")

            # Random delay and periodic break
            if idx < len(following_list):
                await self._random_delay()
                await self._check_periodic_break()

        print(f"\n{'='*60}")
        print(f"✅ LEVEL 1 SCRAPING COMPLETED!")
        print(f"Total scraped: {len(progress['completed'])}/{len(following_list)}")
        print(f"{'='*60}\n")

    async def scrape_level_2(self, seed_username, max_level1_accounts=None):
        """
        Scrape Level 2: Following lists of all Level 1 accounts

        Args:
            seed_username: The seed account
            max_level1_accounts: Optional limit for Level 1 accounts to process
        """
        print(f"\n{'='*60}")
        print(f"🌳 LEVEL 2 SCRAPING: {seed_username}")
        print(f"{'='*60}\n")

        # Load Level 1 progress
        level1_progress = self._load_progress(1)
        level1_completed = level1_progress.get('completed', [])

        if not level1_completed:
            print("❌ No Level 1 accounts found. Please run scrape_level_1 first.")
            return

        # Apply limit if specified
        if max_level1_accounts:
            level1_completed = level1_completed[:max_level1_accounts]
            print(f"📌 Processing first {max_level1_accounts} Level 1 accounts")

        print(f"Found {len(level1_completed)} Level 1 accounts to process\n")

        # Initialize Level 2 progress
        level2_progress = self._load_progress(2)
        if 'seed_username' not in level2_progress:
            level2_progress['seed_username'] = seed_username
            level2_progress['level1_accounts'] = {}
            self._save_progress(2, level2_progress)

        # For each Level 1 account, get their following lists
        for idx, level1_username in enumerate(level1_completed, 1):
            print(f"\n{'='*60}")
            print(f"[{idx}/{len(level1_completed)}] Processing Level 1: @{level1_username}")
            print(f"{'='*60}")

            # Skip if already processed
            if level1_username in level2_progress['level1_accounts']:
                existing = level2_progress['level1_accounts'][level1_username]
                if existing.get('completed', False):
                    print(f"⏭️ Skipping {level1_username} (already processed)")
                    continue

            # Get Level 1 account's following list
            # We need to read the saved data from level_1
            level1_data = self._load_latest_profile_data(level1_username, level=1)

            if not level1_data:
                print(f"⚠️ Could not load data for {level1_username}, skipping...")
                continue

            following_list = level1_data.get('following_list', [])
            print(f"📊 {level1_username} follows {len(following_list)} accounts")

            # Initialize tracking for this Level 1 account
            if level1_username not in level2_progress['level1_accounts']:
                level2_progress['level1_accounts'][level1_username] = {
                    'total': len(following_list),
                    'completed_usernames': [],
                    'completed': False
                }

            # Scrape each Level 2 account
            for idx2, level2_username in enumerate(following_list, 1):
                # Check if already scraped
                if level2_username in level2_progress['level1_accounts'][level1_username]['completed_usernames']:
                    print(f"  [{idx2}/{len(following_list)}] ⏭️ Skipping {level2_username} (already scraped)")
                    continue

                print(f"\n  [{idx2}/{len(following_list)}] Scraping Level 2: @{level2_username}")

                # Scrape without profile pic
                result = await self.scrape_profile(level2_username, level=2, download_profile_pic=False)

                if result:
                    level2_progress['level1_accounts'][level1_username]['completed_usernames'].append(level2_username)
                    self._save_progress(2, level2_progress)
                    completed = len(level2_progress['level1_accounts'][level1_username]['completed_usernames'])
                    print(f"  ✅ Completed {level2_username} ({completed}/{len(following_list)})")
                else:
                    print(f"  ⚠️ Failed to scrape {level2_username}")

                # Random delay and periodic break
                if idx2 < len(following_list):
                    await self._random_delay()
                    await self._check_periodic_break()

            # Mark this Level 1 account as completed
            level2_progress['level1_accounts'][level1_username]['completed'] = True
            self._save_progress(2, level2_progress)

            print(f"\n✅ Completed all Level 2 accounts for {level1_username}")

        print(f"\n{'='*60}")
        print(f"✅ LEVEL 2 SCRAPING COMPLETED!")
        print(f"{'='*60}\n")

    def _load_latest_profile_data(self, username, level):
        """Load the most recent profile data for a username at a specific level"""
        level_dir = f"level_{level}"
        data_dir = self.output_dir / level_dir / "data"

        # Find all files for this username
        matching_files = list(data_dir.glob(f"{username}_*.json"))

        if not matching_files:
            return None

        # Get the most recent file
        latest_file = max(matching_files, key=lambda p: p.stat().st_mtime)

        with open(latest_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def generate_network_map(self, seed_username):
        """
        Generate hierarchical network map from scraped data

        Format:
        {
          "seed": "kimkardashian",
          "scraped_at": "...",
          "level_1": {
            "vbuntitled": {
              "full_name": "...",
              "verified": true,
              "followers_count": "...",
              "following_count": "...",
              "bio": "...",
              "following_list": [...],
              "level_2_scraped": true
            }
          },
          "stats": {...}
        }
        """
        print(f"\n{'='*60}")
        print(f"🗺️ GENERATING NETWORK MAP: {seed_username}")
        print(f"{'='*60}\n")

        network_map = {
            "seed": seed_username,
            "generated_at": datetime.now().isoformat(),
            "level_0": {},
            "level_1": {},
            "level_2": {},
            "stats": {
                "level_1_total": 0,
                "level_1_scraped": 0,
                "level_2_total": 0,
                "level_2_scraped": 0
            }
        }

        # Load seed data (Level 0)
        seed_data = self._load_latest_profile_data(seed_username, level=0)
        if seed_data:
            network_map["level_0"] = seed_data
            network_map["stats"]["level_1_total"] = len(seed_data.get('following_list', []))

        # Load Level 1 progress and data
        level1_progress = self._load_progress(1)
        level1_completed = level1_progress.get('completed', [])
        network_map["stats"]["level_1_scraped"] = len(level1_completed)

        for username in level1_completed:
            data = self._load_latest_profile_data(username, level=1)
            if data:
                network_map["level_1"][username] = data
                network_map["stats"]["level_2_total"] += len(data.get('following_list', []))

        # Load Level 2 progress and data
        level2_progress = self._load_progress(2)
        level1_accounts = level2_progress.get('level1_accounts', {})

        for level1_username, info in level1_accounts.items():
            if level1_username not in network_map["level_2"]:
                network_map["level_2"][level1_username] = {}

            completed_usernames = info.get('completed_usernames', [])
            network_map["stats"]["level_2_scraped"] += len(completed_usernames)

            for level2_username in completed_usernames:
                data = self._load_latest_profile_data(level2_username, level=2)
                if data:
                    network_map["level_2"][level1_username][level2_username] = data

        # Save network map
        with open(self.network_map_file, 'w', encoding='utf-8') as f:
            json.dump(network_map, f, indent=2, ensure_ascii=False)

        print(f"✅ Network map generated: {self.network_map_file}")
        print(f"\n📊 Statistics:")
        print(f"  Level 1: {network_map['stats']['level_1_scraped']}/{network_map['stats']['level_1_total']} accounts")
        print(f"  Level 2: {network_map['stats']['level_2_scraped']}/{network_map['stats']['level_2_total']} accounts")
        print(f"{'='*60}\n")

        return network_map

    def view_progress(self):
        """Display current scraping progress"""
        print(f"\n{'='*60}")
        print(f"📊 SCRAPING PROGRESS")
        print(f"{'='*60}\n")

        # Level 1
        level1_progress = self._load_progress(1)
        if level1_progress:
            seed = level1_progress.get('seed_username', 'Unknown')
            total = level1_progress.get('total_accounts', 0)
            completed = len(level1_progress.get('completed', []))
            percentage = (completed / total * 100) if total > 0 else 0

            print(f"🌱 Level 1 (Seed: {seed})")
            print(f"   Progress: {completed}/{total} ({percentage:.1f}%)")
            print(f"   Remaining: {total - completed}")
        else:
            print(f"🌱 Level 1: Not started")

        print()

        # Level 2
        level2_progress = self._load_progress(2)
        if level2_progress:
            seed = level2_progress.get('seed_username', 'Unknown')
            level1_accounts = level2_progress.get('level1_accounts', {})
            total_level2 = sum(info.get('total', 0) for info in level1_accounts.values())
            completed_level2 = sum(len(info.get('completed_usernames', [])) for info in level1_accounts.values())
            percentage = (completed_level2 / total_level2 * 100) if total_level2 > 0 else 0

            print(f"🌳 Level 2 (Seed: {seed})")
            print(f"   Level 1 accounts processed: {len(level1_accounts)}")
            print(f"   Total Level 2 accounts: {completed_level2}/{total_level2} ({percentage:.1f}%)")
            print(f"   Remaining: {total_level2 - completed_level2}")
        else:
            print(f"🌳 Level 2: Not started")

        print()

        # Errors
        if self.errors_file.exists():
            with open(self.errors_file, 'r', encoding='utf-8') as f:
                errors = json.load(f)
                print(f"❌ Errors logged: {len(errors)}")
        else:
            print(f"❌ Errors: 0")

        print(f"\n{'='*60}\n")


# ==================== USAGE EXAMPLES ====================

async def example_manual_login():
    """Example: Manual login (like 八爪鱼)"""
    scraper = InstagramScraper()
    
    # Step 1: Login manually (only once)
    await scraper.login_manual()
    
    # Step 2: Scrape profiles (session is saved)
    await scraper.scrape_profile("kimkardashian")


async def example_credentials_login():
    """Example: Login with credentials"""
    scraper = InstagramScraper()
    
    # Get credentials from user
    username = input("Instagram username: ")
    password = input("Instagram password: ")
    
    # Login
    success = await scraper.login_credentials(username, password)
    
    if success:
        # Scrape profiles
        await scraper.scrape_profile("kimkardashian")


async def example_batch_scraping():
    """Example: Batch scraping (after login)"""
    scraper = InstagramScraper()
    
    influencers = [
        "kimkardashian",
        "kyliejenner",
        "khloekardashian"
    ]
    
    for username in influencers:
        print(f"\n{'='*60}")
        print(f"Processing: {username}")
        print('='*60)
        
        await scraper.scrape_profile(username)
        await asyncio.sleep(9)  # 9 second delay between profiles


# Main execution
async def main():
    scraper = InstagramScraper()
    
    # Check if session exists
    session_exists = await scraper.load_session()
    
    if not session_exists:
        print("\n🔐 No session found. Please login first.\n")
        print("Choose login method:")
        print("1. Manual login (recommended - like 八爪鱼)")
        print("2. Credentials login")
        
        choice = input("\nEnter choice (1 or 2): ")
        
        if choice == "1":
            await scraper.login_manual()
        elif choice == "2":
            username = input("Instagram username: ")
            password = input("Instagram password: ")
            await scraper.login_credentials(username, password)
        else:
            print("❌ Invalid choice")
            return
    
    # Now scrape profiles
    print("\n" + "="*60)
    print("Ready to scrape! Enter usernames (comma-separated)")
    print("="*60)
    
    usernames = input("Usernames: ").split(',')
    
    for username in usernames:
        username = username.strip()
        if username:
            await scraper.scrape_profile(username)
            await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(main())