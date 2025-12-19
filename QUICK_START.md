# ⚡ Quick Start Guide

## 🚀 Run Your First Production Scrape

### **1. Start the Scraper**
```bash
python scraper_cli.py
```

### **2. Select Option 3 (Level 1 Scraping)**
```
👉 Select option: 3
```

### **3. Enter Seed Username**
```
Enter seed username: kimkardashian
```

### **4. Choose Subset Size**
```
👉 Select: 2
Enter max number of accounts: 10
```

---

## 📊 Recommended Starting Points

| Goal | Accounts | Time | Command |
|------|----------|------|---------|
| **Quick Test** | 2 | 5-10 min | `3 → kimkardashian → 2 → 2` |
| **Small Run** | 10 | 25-35 min | `3 → kimkardashian → 2 → 10` |
| **Medium Run** | 50 | 2.5-3.5 hrs | `3 → kimkardashian → 2 → 50` |
| **Full Level 1** | 342 | 19-23 hrs | `3 → kimkardashian → 1` |

---

## 🎯 What Happens Next

1. ✅ Browser opens automatically
2. ✅ Navigates to kimkardashian's profile
3. ✅ Collects following list (342 accounts)
4. ✅ Scrapes first 10 accounts (or your chosen number)
5. ✅ Saves all data to `influencer_data/`
6. ✅ Shows progress in real-time

---

## 📁 Check Your Results

```bash
# View scraped data
dir influencer_data\level_1\data

# View progress
type influencer_data\progress_level_1.json

# Generate network map
python scraper_cli.py
# Select: 7
# Enter: kimkardashian
```

---

## ⚠️ Remember

- **Don't close the browser** during scraping
- **Session lasts 7 days** - no need to re-login
- **Can resume anytime** - Ctrl+C to stop, run again to continue
- **Check errors** in `influencer_data\errors.json`

---

**Start with 10 accounts, then scale up!** 🎯
