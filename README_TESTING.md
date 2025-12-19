# Instagram Scraper - Testing Guide

## ✅ Implementation Complete!

All features have been successfully implemented:
- ✅ Multi-level data organization (level_0, level_1, level_2)
- ✅ Progress tracking and resume capability
- ✅ Random delays (10-15s) and periodic breaks (3-5min/50 profiles)
- ✅ Error logging
- ✅ Network map generation
- ✅ Subset selection for Level 1 and Level 2
- ✅ Windows Unicode encoding fix

---

## 🚀 Quick Start Testing

### Step 1: Login (First Time Only)

Run the CLI and login:
```bash
python scraper_cli.py
```

Select either:
- **Option 1**: Manual Login (browser opens, you login visually) - RECOMMENDED
- **Option 2**: Credentials Login (enter username/password)

After login, the session is saved for 7 days.

### Step 2: Test with Small Subset (2 accounts)

Use the automated test script:
```bash
python test_scraper.py
```

This will:
1. Check if you're logged in
2. Scrape kimkardashian's profile (Level 0)
3. Scrape first 2 accounts from her following list (Level 1)
4. Show progress
5. Generate network map

**Expected time**: ~3-5 minutes (includes random delays)

---

## 📊 What to Expect

### During Scraping:
```
============================================================
🌱 LEVEL 1 SCRAPING: kimkardashian
============================================================

Step 1: Getting seed account's following list...

🔍 Scraping: https://www.instagram.com/kimkardashian/

👥 Collecting following list (Expected: 342)...
   📊 Collected: 342/342 (100.0%)
   ✅ Complete! Collected all 342 accounts

📸 Screenshot saved: influencer_data/level_0/screenshots/...
🖼️ Profile pic saved: influencer_data/level_0/profile_pics/...
💾 Data saved: influencer_data/level_0/data/kimkardashian_....json

✅ Found 342 accounts in following list
📌 Limiting to first 2 accounts

============================================================
Step 2: Scraping 2 Level 1 accounts
============================================================

[1/2] Processing @vbuntitled
...
⏳ Waiting 12.3 seconds...

[2/2] Processing @laurielynnstark
...
✅ LEVEL 1 SCRAPING COMPLETED!
```

### After Completion:
```
📊 SCRAPING PROGRESS
============================================================

🌱 Level 1 (Seed: kimkardashian)
   Progress: 2/2 (100.0%)
   Remaining: 0

🌳 Level 2: Not started

❌ Errors: 0

============================================================
```

---

## 📁 Output Files

After testing, you'll have:

```
influencer_data/
├── level_0/
│   ├── data/
│   │   └── kimkardashian_20251128_172400.json
│   ├── screenshots/
│   │   └── kimkardashian_20251128_172400.png
│   └── profile_pics/
│       └── kimkardashian_20251128_172400.jpg
├── level_1/
│   ├── data/
│   │   ├── vbuntitled_20251128_172500.json
│   │   └── laurielynnstark_20251128_172600.json
│   ├── screenshots/
│   │   ├── vbuntitled_20251128_172500.png
│   │   └── laurielynnstark_20251128_172600.png
│   └── profile_pics/
│       ├── vbuntitled_20251128_172500.jpg
│       └── laurielynnstark_20251128_172600.jpg
├── progress_level_1.json
├── network_map.json
└── errors.json (if any errors occurred)
```

---

## 🎯 Next Steps After Testing

### Option A: Run Full Level 1 (All 342 accounts)
```bash
python scraper_cli.py
# Select: 3 (Level 1 scraping)
# Enter: kimkardashian
# Select: 1 (Scrape all accounts)
```
**Time**: ~57+ minutes with random delays and breaks

### Option B: Run Level 1 with Subset (e.g., 10 accounts)
```bash
python scraper_cli.py
# Select: 3 (Level 1 scraping)
# Enter: kimkardashian
# Select: 2 (Subset)
# Enter: 10
```
**Time**: ~15-20 minutes

### Option C: Test Level 2 (Following's Following)
```bash
python scraper_cli.py
# Select: 4 (Level 2 scraping)
# Enter: kimkardashian
# Select: 2 (Subset)
# Enter: 2 (process first 2 Level 1 accounts)
```

### Option D: Full Deep Scrape
```bash
python scraper_cli.py
# Select: 5 (Full deep scrape)
# Enter: kimkardashian
# Select: 2 (Limit)
# Enter: 5 (scrape 5 Level 1 + their following lists)
```

---

## 🔍 Monitoring & Resume

### View Progress Anytime:
```bash
python scraper_cli.py
# Select: 6 (View progress)
```

### Resume After Interruption:
If you stop the scraper (Ctrl+C), just run it again with the same seed username.
It will automatically skip already-scraped accounts using progress tracking.

### Generate Network Map:
```bash
python scraper_cli.py
# Select: 7 (Generate network map)
# Enter: kimkardashian
```

---

## 📝 Network Map Format

The `network_map.json` contains:

```json
{
  "seed": "kimkardashian",
  "generated_at": "2025-11-28T17:30:00",
  "level_0": {
    "username": "kimkardashian",
    "full_name": "...",
    "followers_count": "364M",
    "following_list": ["vbuntitled", "laurielynnstark", ...]
  },
  "level_1": {
    "vbuntitled": {
      "username": "vbuntitled",
      "full_name": "...",
      "bio": "...",
      "following_list": [...]
    },
    "laurielynnstark": { ... }
  },
  "level_2": { ... },
  "stats": {
    "level_1_total": 342,
    "level_1_scraped": 2,
    "level_2_total": 0,
    "level_2_scraped": 0
  }
}
```

---

## ⚠️ Important Notes

1. **Start Small**: Always test with 2-5 accounts first
2. **Monitor Output**: Watch for errors in the terminal
3. **Check errors.json**: Review any failed accounts
4. **Session Expiry**: Re-login if session expires (>7 days)
5. **Instagram Rate Limits**: Random delays help avoid detection, but increase them if you get blocked
6. **Disk Space**: Level 2 can generate thousands of files

---

## 🛠️ Troubleshooting

### "No session found"
→ Run `python scraper_cli.py` and login (option 1 or 2)

### "Session expired"
→ Re-login using option 8 in the main menu

### Unicode errors
→ Already fixed! The script now handles Windows encoding

### Scraper hangs on following list
→ Wait time increased to 15 seconds per scroll, should be more reliable

### Resume not working
→ Make sure you're using the same seed username

---

## 📞 Support

If you encounter issues:
1. Check `influencer_data/errors.json` for error logs
2. Review the terminal output for error messages
3. Try increasing delays if Instagram blocks you
4. Use smaller subsets for testing

---

**Ready to test! Run `python test_scraper.py` to start** 🚀
