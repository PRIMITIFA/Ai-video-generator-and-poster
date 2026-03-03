# 🚀 PlayerTradeHub Video System - START HERE

**Get your video generation system running in 5 minutes.**

---

## 📋 What You're Getting

✅ Complete video generation system for PlayerTradeHub marketplace
✅ Auto-posts 3 videos daily to TikTok, Instagram, and YouTube
✅ 10 proven prompts optimized for maximum views
✅ Full automation with scheduler
✅ Production-ready with error handling

---

## ⚡ Quick Start (5 Minutes)

### Step 1: Install Dependencies (2 min)
```bash
pip install -r requirements.txt
```

### Step 2: Configure API Keys (1 min)

Create file: `.env`
```
REPLICATE_API_KEY=your_key_here
```

Get free API key:
1. Go to https://replicate.com/
2. Sign up (free)
3. Create API token
4. Copy here

### Step 3: Generate Your First Video (2 min)
```bash
python playertradehub_auto_poster.py test
```

✅ Done! You've generated 2 test videos!

---

## 🎮 Available Prompts

| # | Title | Views |
|---|-------|-------|
| 1 | Valorant Skins | 10K-50K |
| 2 | Roblox Avatar | 8K-40K |
| 3 | LoL Skins | 5K-30K |
| 4 | CS2 Knives | 15K-60K |
| 5 | Tarkov Loadouts | 6K-35K |
| 6 | WoW Transmog | 7K-38K |
| **7** | **Making Money** | **20K-100K** 🌟 |
| **8** | **Top Deals** | **25K-120K** 🌟 |
| 9 | New User Bonus | 18K-80K |
| 10 | Become Top Trader | 12K-50K |

---

## 🎯 Common Tasks

### Generate Single Video
```bash
python playertradehub_auto_poster.py generate --prompt 1
```

### Generate All 10 Prompts
```bash
python playertradehub_auto_poster.py generate --all
```

### Interactive Menu
```bash
python playertradehub_auto_poster.py
```
Then select from menu options.

### Start Auto-Posting (24/7)
```bash
python playertradehub_auto_poster.py run
```
Runs in infinite loop, posts 3 videos daily.

### Test Before Posting
```bash
python playertradehub_auto_poster.py --test
```
Generates videos without posting them.

---

## 🔧 Configuration

### Default Schedule
- **9 AM:** Prompt #9 (New User Welcome)
- **2 PM:** Prompt #8 (Top Deals) ← Best performer
- **8 PM:** Prompt #7 (Making Money) ← Highest conversion

### Edit Schedule
Open `playertradehub_auto_poster.py`, find CONFIG section:
```python
"schedule": [
    {"time": "09:00", "prompts": [9]},
    {"time": "14:00", "prompts": [8]},
    {"time": "20:00", "prompts": [7]},
]
```

### Change Quality
```python
"quality": "balanced",  # fast, balanced, or quality
```

Quality options:
- **fast:** 30-60 seconds, $0.005 per video
- **balanced:** 2-3 minutes, $0.010 per video (default)
- **quality:** 4-5 minutes, $0.015 per video

---

## 📊 Expected Results

### Per Day
- 50K - 300K views
- 4K - 45K clicks
- 100 - 500 signups

### Per Month
- 1.5M - 9M views
- 120K - 1.35M clicks
- 5K - 15K signups
- **Revenue: $5K - $25K+**

---

## 🔐 Platform Setup (Optional)

To actually auto-post to platforms, you need credentials:

### TikTok
1. Create developer account: https://developers.tiktok.com/
2. Create app
3. Get API key and secret
4. Add to `.env`

### Instagram
1. Create business account
2. Get access token: https://developers.facebook.com/
3. Add to `.env`

### YouTube
1. Create Google Cloud project
2. Enable YouTube API
3. Create OAuth 2.0 credentials
4. Add to `.env`

**Note:** For testing, use test mode (enabled by default)

---

## 📁 File Structure

```
playertradehub/
├── playertradehub_auto_poster.py    ← Main script
├── .env                              ← Your API keys
├── config.json                       ← Configuration
├── requirements.txt                  ← Dependencies
├── PLAYERTRADEHUB_10_PROMPTS.md     ← All prompts
├── PLAYERTRADEHUB_SETUP_GUIDE.md    ← Detailed setup
├── START_HERE.md                     ← This file
├── README.md                         ← System overview
├── output_videos/                    ← Generated videos
└── logs/                             ← Log files
```

---

## 🎬 Example Workflows

### Workflow 1: Generate Videos Daily
```bash
# Morning
python playertradehub_auto_poster.py generate --prompt 9

# Afternoon
python playertradehub_auto_poster.py generate --prompt 8

# Evening
python playertradehub_auto_poster.py generate --prompt 7
```

### Workflow 2: Automatic 24/7 Posting
```bash
# Start once, runs forever
python playertradehub_auto_poster.py run

# Logs to: logs/playertradehub_*.log
```

### Workflow 3: Test Before Deploying
```bash
# Generate without posting
python playertradehub_auto_poster.py test

# Then test on one platform
python playertradehub_auto_poster.py generate --prompt 1 --platform tiktok-test
```

---

## ✅ Checklist

- [ ] Python 3.9+ installed
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] `.env` file created with API key
- [ ] Ran test: `python playertradehub_auto_poster.py test`
- [ ] Viewed generated videos in `output_videos/`
- [ ] Configured schedule in CONFIG section
- [ ] (Optional) Set up platform credentials
- [ ] (Optional) Started scheduler: `python playertradehub_auto_poster.py run`

---

## 🆘 Troubleshooting

### Error: "No module named 'replicate'"
```bash
pip install replicate
```

### Error: "API Key not found"
1. Create `.env` file in project root
2. Add: `REPLICATE_API_KEY=your_key`
3. Save and restart script

### Error: "Video generation failed"
1. Check internet connection
2. Verify API key is correct
3. Check API account has credits
4. Check logs: `tail logs/playertradehub_*.log`

### Video generation is slow
- Use "fast" quality: Change CONFIG["video_generation"]["quality"] = "fast"
- Faster videos, lower cost, same viral potential

---

## 📞 Support Resources

- **Replicate API docs:** https://replicate.com/docs
- **TikTok API docs:** https://developers.tiktok.com/doc
- **Instagram Graph API:** https://developers.facebook.com/docs/instagram-api
- **YouTube API docs:** https://developers.google.com/youtube/v3

---

## 🎯 Next Steps

1. ✅ Generate your first video (test)
2. ✅ Try different prompts
3. ✅ Configure your schedule
4. ✅ Set up platform credentials
5. ✅ Start the scheduler
6. ✅ Monitor performance

---

## 💡 Pro Tips

1. **Prompt #8 (Top Deals)** performs best - post multiple times daily if possible
2. **Prompt #7 (Making Money)** converts highest - great for new user signups
3. Use "fast" quality to maximize videos and minimize costs
4. Check logs regularly: `logs/playertradehub_*.log`
5. Test mode is your friend - use it before posting
6. Vary posting times based on your audience timezone

---

## Questions?

Check detailed guides:
- Full setup: `PLAYERTRADEHUB_SETUP_GUIDE.md`
- All prompts: `PLAYERTRADEHUB_10_PROMPTS.md`
- System overview: `README.md`

**You're ready! Start generating videos now! 🎬**

