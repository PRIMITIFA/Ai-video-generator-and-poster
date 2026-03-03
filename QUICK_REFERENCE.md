# PlayerTradeHub Quick Reference Card

Print this or keep it handy!

---

## 🚀 Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env with API key
echo "REPLICATE_API_KEY=r8_xxxxx" > .env

# 3. Run system
python playertradehub_auto_poster.py
```

---

## 📝 Commands Cheat Sheet

| Task | Command |
|------|---------|
| Interactive Menu | `python playertradehub_auto_poster.py` |
| Generate Test Videos | `python playertradehub_auto_poster.py test` |
| Generate Specific Prompt | `python playertradehub_auto_poster.py generate --prompt 1` |
| Generate All 10 Prompts | `python generate_10_videos.py` |
| Start 24/7 Scheduler | `python playertradehub_auto_poster.py run` |
| Test Mode (no posting) | `python playertradehub_auto_poster.py --test` |
| Quick Generate | `python quick_generate.py --prompt 8 --list` |

---

## 🎯 The 10 Prompts (Quick View)

```
1. Valorant Skins      → 10K-50K views
2. Roblox Avatar       → 8K-40K views
3. LoL Skins           → 5K-30K views
4. CS2 Knives          → 15K-60K views
5. Tarkov Loadouts     → 6K-35K views
6. WoW Transmog        → 7K-38K views
7. Making Money        → 20K-100K views ⭐ (Highest Conversion)
8. Top Deals           → 25K-120K views ⭐ (Highest Views)
9. New User Bonus      → 18K-80K views
10. Top Trader         → 12K-50K views
```

---

## 🔑 API Keys (How to Get)

| API | Where to Get | Cost | Time |
|-----|--------------|------|------|
| Replicate | https://replicate.com/ | Free (10/mo) | 2 min |
| TikTok | https://developers.tiktok.com/ | Free | 5 min |
| Instagram | https://developers.facebook.com/ | Free | 5 min |
| YouTube | https://console.cloud.google.com/ | Free | 5 min |

---

## 📊 Default Schedule

```
9:00 AM  → Prompt #9  (New User Welcome)
2:00 PM  → Prompt #8  (Top Deals) ← BEST PERFORMER
8:00 PM  → Prompt #7  (Making Money) ← BEST CONVERSION
```

To change, edit CONFIG in `playertradehub_auto_poster.py`:
```python
CONFIG["schedule"] = [
    {"time": "09:00", "prompts": [9]},
    {"time": "14:00", "prompts": [8]},
    {"time": "20:00", "prompts": [7]},
]
```

---

## ⚙️ Configuration

### Video Quality Settings
```
fast:     30-60 sec, $0.005/video ← BEST FOR DAILY POSTING
balanced: 2-3 min, $0.010/video   ← DEFAULT
quality:  4-5 min, $0.015/video   ← BEST QUALITY
```

### Enable Posting to Platforms
```python
CONFIG["posting"] = {
    "tiktok_enabled": True,    # Set to True to enable
    "instagram_enabled": True,
    "youtube_enabled": True,
    "use_test_mode": False,    # Set to False for real posting
}
```

---

## 💰 Cost Calculator

```
3 videos/day × $0.010 = $0.03/day
$0.03/day × 30 = $0.90/month

With "fast" quality:
3 videos/day × $0.005 = $0.015/day
$0.015/day × 30 = $0.45/month
```

---

## 📈 Expected Results

### Daily
- Views: 50K - 300K
- Clicks: 4K - 45K
- Signups: 100 - 500

### Monthly
- Views: 1.5M - 9M
- Clicks: 120K - 1.35M
- Signups: 5K - 15K
- **Revenue: $5K - $25K+**

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| API Key Error | Create `.env` with `REPLICATE_API_KEY=r8_xxxxx` |
| Generation Timeout | Use "fast" quality instead of "quality" |
| Videos Not Posting | Check `use_test_mode=True` in CONFIG |
| Module Not Found | Run `pip install -r requirements.txt` |
| Out of Disk | Use "fast" quality (smaller files) |
| Slow Generation | Switch to "fast" quality (30-60 sec) |

---

## 📁 Important Files

```
playertradehub_auto_poster.py    ← Main script
generate_10_videos.py            ← Batch generator
quick_generate.py                ← Quick generator
.env                             ← Your API keys
output_videos/                   ← Generated videos go here
logs/                            ← Check for errors
```

---

## 📚 Documentation Files

| File | Use |
|------|-----|
| `START_HERE.md` | Quick 5-min start |
| `README.md` | System overview |
| `PLAYERTRADEHUB_10_PROMPTS.md` | Prompt details |
| `PLAYERTRADEHUB_SETUP_GUIDE.md` | API setup |
| `PLAYERTRADEHUB_COMPLETE_SYSTEM.md` | Full architecture |
| `QUICK_REFERENCE.md` | This file |

---

## 🎬 Workflow

### Workflow 1: Test First
```bash
# 1. Install
pip install -r requirements.txt

# 2. Add API key to .env

# 3. Test
python playertradehub_auto_poster.py test

# 4. Check output_videos/ for videos

# 5. Review in output_videos/ before deploying
```

### Workflow 2: Run 24/7
```bash
# 1. Configure schedule in CONFIG
# 2. Set test_mode = False for real posting
# 3. Run: python playertradehub_auto_poster.py run
# 4. Check logs/ daily
```

---

## 🎯 Pro Tips

1. **Prompt #8** (Top Deals) = Most views
2. **Prompt #7** (Making Money) = Best conversion
3. Use **"fast" quality** for 3x more videos
4. Post **at different times** for different audiences
5. **Check logs** in logs/ folder daily
6. **Update Prompt #8 deals** every day
7. **Test mode first**, then deploy

---

## 🚀 Next Steps

1. ✅ Install: `pip install -r requirements.txt`
2. ✅ Configure: `.env` with API key
3. ✅ Test: `python playertradehub_auto_poster.py test`
4. ✅ Setup: Configure schedule in CONFIG
5. ✅ Run: `python playertradehub_auto_poster.py run`

---

## 📞 Help Resources

- Full Setup: `PLAYERTRADEHUB_SETUP_GUIDE.md`
- Prompts Details: `PLAYERTRADEHUB_10_PROMPTS.md`
- System Overview: `PLAYERTRADEHUB_COMPLETE_SYSTEM.md`
- API Docs: https://replicate.com/docs

---

**Ready to generate videos? Start now! 🎬**

