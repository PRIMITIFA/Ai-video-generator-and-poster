# PlayerTradeHub Setup & Configuration Guide

Complete guide for setting up video generation and auto-posting.

---

## Table of Contents
1. [Quick Setup (5 minutes)](#quick-setup)
2. [Detailed Setup](#detailed-setup)
3. [API Configuration](#api-configuration)
4. [Platform Integration](#platform-integration)
5. [Troubleshooting](#troubleshooting)

---

## Quick Setup

### 1. Install Python 3.9+
```bash
# Check if Python is installed
python --version

# If not, download from python.org
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Keys
Create a `.env` file in the project directory:
```env
REPLICATE_API_KEY=your_key_here
TIKTOK_API_KEY=your_key_here
INSTAGRAM_API_KEY=your_key_here
YOUTUBE_API_KEY=your_key_here
FAL_API_KEY=your_key_here
```

### 4. Run the System
```bash
# Interactive menu
python playertradehub_auto_poster.py

# Or specific commands
python playertradehub_auto_poster.py test      # Test generation
python playertradehub_auto_poster.py generate --prompt 1  # Single video
python playertradehub_auto_poster.py run       # Start scheduler
```

---

## Detailed Setup

### Prerequisites
- **Python:** 3.9 or higher
- **Operating System:** Windows, macOS, or Linux
- **GPU (Optional):** NVIDIA GPU with 4GB+ VRAM (for local generation)
- **Internet:** Required for API-based generation
- **Disk Space:** 50GB recommended (for videos and logging)

### Installation Steps

#### Step 1: Clone/Download Repository
```bash
# If using git
git clone https://github.com/yourusername/playertradehub
cd playertradehub

# Or download ZIP and extract
```

#### Step 2: Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

**Dependencies:**
```
replicate==1.5.0           # Video generation API
python-dotenv==1.0.0       # Environment variable management
requests==2.31.0           # HTTP requests for APIs
google-auth==2.27.0        # Google/YouTube authentication
instagrapi==2.0.0          # Instagram API wrapper
TikTokApi==0.8.0           # TikTok API access
```

#### Step 4: Create Configuration File

Create `config.json` in project root:
```json
{
  "api_keys": {
    "replicate_api_key": "YOUR_REPLICATE_KEY",
    "tiktok_api_key": "YOUR_TIKTOK_KEY",
    "instagram_api_key": "YOUR_INSTAGRAM_KEY",
    "youtube_api_key": "YOUR_YOUTUBE_KEY"
  },
  "video_settings": {
    "quality": "balanced",
    "fps": 8,
    "frames": 121,
    "width": 576,
    "height": 1024
  },
  "posting": {
    "tiktok_enabled": true,
    "instagram_enabled": true,
    "youtube_enabled": true,
    "test_mode": false
  },
  "schedule": [
    {"time": "09:00", "prompts": [9]},
    {"time": "14:00", "prompts": [8]},
    {"time": "20:00", "prompts": [7]}
  ]
}
```

---

## API Configuration

### Option 1: Replicate (Recommended - Easiest)

#### Getting Started
1. Go to https://replicate.com/
2. Sign up for free account
3. Create API token: https://replicate.com/account/api-tokens
4. Copy token to `.env` file

```env
REPLICATE_API_KEY=r8_xxxxxxxxxxxxxxxxxxxxx
```

#### Costs
- **Free tier:** 10 requests/month
- **Paid:** $0.01 per generation (LTX-2 distilled model)
- **Calculation:** $0.01 × 3 videos/day × 30 days = ~$0.90/month

#### Capabilities
✅ 15-second videos
✅ 9:16 aspect ratio
✅ No GPU required
✅ Quality: 8-30 steps

#### Setup Code
```python
import replicate

# Set API token
replicate.api.token = "r8_xxxxxxxxxxxxxxxxxxxxx"

# Generate video
output = replicate.run(
    "andreasjansson/ltx-video",
    input={
        "prompt": "Your prompt here",
        "frames": 121,
        "width": 576,
        "height": 1024
    }
)
```

---

### Option 2: FAL.ai (Alternative)

#### Getting Started
1. Go to https://fal.ai/
2. Sign up
3. Create API key
4. Add to `.env`

```env
FAL_API_KEY=fal-xxxxxxxxxxxxxxxxxxxxx
```

#### Costs
- **Free tier:** 10 requests/day
- **Paid:** $0.015 per generation
- **Calculation:** Similar to Replicate

---

### Option 3: Local GPU (Advanced)

For users with NVIDIA GPU and 4GB+ VRAM:

```bash
# Install local model
pip install diffusers torch transformers

# Configure to use local
python playertradehub_auto_poster.py --local-gpu
```

**Requirements:**
- NVIDIA GPU (RTX 3060+, or RTX 4060 minimum)
- CUDA installed
- 10GB+ disk space for model
- Generation time: 3-5 minutes per video

---

## Platform Integration

### TikTok Integration

#### OAuth Setup
1. Go to https://developers.tiktok.com/
2. Create Developer Account
3. Create application
4. Get Client ID and Secret
5. Set redirect URI: `http://localhost:3000/callback`

#### Configuration
```python
# In main script
CONFIG["api_keys"]["tiktok_api_key"] = "YOUR_CLIENT_ID"
CONFIG["api_keys"]["tiktok_secret"] = "YOUR_CLIENT_SECRET"
CONFIG["posting"]["tiktok_enabled"] = True
```

#### Auto-Posting
```python
from tiktok_api import TikTokClient

client = TikTokClient(api_key, api_secret)
client.post_video(
    video_path="video.mp4",
    caption="Your caption here",
    hashtags=["#playertradehub", "#gaming"]
)
```

#### Testing
```bash
python playertradehub_auto_poster.py --test-tiktok
```

---

### Instagram Reels

#### Setup
1. Create Instagram Business Account
2. Get access token from https://developers.facebook.com/
3. Use Graph API for posting

#### Configuration
```python
CONFIG["posting"]["instagram_enabled"] = True
CONFIG["api_keys"]["instagram_api_key"] = "YOUR_ACCESS_TOKEN"
```

#### Auto-Posting Code
```python
import requests

def post_instagram_reel(video_path, caption):
    url = f"https://graph.instagram.com/v18.0/me/media"

    with open(video_path, 'rb') as f:
        files = {'video': f}
        data = {
            'media_type': 'REELS',
            'video': video_path,
            'caption': caption,
            'access_token': API_KEY
        }

        response = requests.post(url, data=data, files=files)
    return response.json()
```

---

### YouTube Shorts

#### Setup
1. Go to https://console.cloud.google.com/
2. Enable YouTube Data API
3. Create OAuth 2.0 credentials
4. Download client secrets JSON

#### Configuration
```python
CONFIG["posting"]["youtube_enabled"] = True
CONFIG["api_keys"]["youtube_api_key"] = "path/to/client_secrets.json"
```

#### Auto-Posting
```python
from google.auth.transport.requests import Request
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

def post_youtube_short(video_path, title, description):
    youtube = build('youtube', 'v3', credentials=credentials)

    request = youtube.videos().insert(
        part='snippet,status',
        body={
            'snippet': {
                'categoryId': '20',  # Gaming
                'title': title,
                'description': description,
                'tags': ['gaming', 'marketplace']
            },
            'status': {
                'privacyStatus': 'public',
                'selfDeclaredMadeForKids': False
            }
        },
        media_body=MediaFileUpload(video_path, mimetype='video/mp4')
    )

    response = request.execute()
    return response
```

---

## Configuration Options

### Video Quality Settings

```python
CONFIG["video_generation"]["quality"] = "fast"  # Recommended for daily posting

# Quality vs Speed
# fast:     8 steps   - 30-60 seconds    - 720p quality
# balanced: 20 steps  - 2-3 minutes      - 1080p quality
# quality:  30 steps  - 4-5 minutes      - 4K quality
```

### Schedule Configuration

```python
CONFIG["schedule"] = [
    {
        "time": "09:00",
        "prompts": [9]  # Prompt ID #9 at 9 AM
    },
    {
        "time": "14:00",
        "prompts": [8]  # Prompt ID #8 at 2 PM
    },
    {
        "time": "20:00",
        "prompts": [1, 4]  # Prompts #1 and #4 at 8 PM
    }
]
```

### Output Directory

```python
CONFIG["output_dir"] = "./output_videos"     # Where videos are saved
CONFIG["logs_dir"] = "./logs"                # Where logs are saved
```

### Test Mode

```python
# Enable test mode to generate without posting
CONFIG["posting"]["use_test_mode"] = True

# Or from command line
python playertradehub_auto_poster.py --test
```

---

## Running the System

### Interactive Menu
```bash
python playertradehub_auto_poster.py

# Select options:
# 1. Generate single video
# 2. Generate all 10 prompts
# 3. Generate today's scheduled videos
# 4. Post a video
# 5. View available prompts
# 6. Start scheduler (24/7)
# 7. Test mode
# 8. Exit
```

### Command Line Arguments
```bash
# Generate single video
python playertradehub_auto_poster.py generate --prompt 1

# Run scheduler
python playertradehub_auto_poster.py run

# Test generation
python playertradehub_auto_poster.py test

# Test mode (no posting)
python playertradehub_auto_poster.py run --test
```

### Background Execution

#### Windows
```cmd
# Keep running in background
start python playertradehub_auto_poster.py run

# Or use Task Scheduler for daily execution
```

#### macOS/Linux
```bash
# Run in background
nohup python playertradehub_auto_poster.py run > logs/background.log 2>&1 &

# Or use cron for daily execution
crontab -e
# Add: 0 9 * * * /path/to/python /path/to/script.py generate --prompt 1
```

---

## Troubleshooting

### Issue: "API Key Not Found"
**Solution:**
1. Check `.env` file exists in project root
2. Verify API key format is correct
3. Ensure no extra spaces or quotes around key
4. Restart Python script

### Issue: "Video Generation Timeout"
**Solution:**
1. Try "fast" quality instead of "quality"
2. Check internet connection
3. Verify API account has sufficient credits
4. Wait and retry (API might be rate limited)

### Issue: "Videos Not Posting"
**Solution:**
1. Enable test mode first: `CONFIG["posting"]["use_test_mode"] = True`
2. Check platform-specific API credentials
3. Verify posting is enabled in CONFIG
4. Check logs in `./logs/` directory

### Issue: "No Videos Generated in Scheduler"
**Solution:**
1. Check system time matches schedule times
2. Verify schedule is correctly formatted in CONFIG
3. Check logs: `tail -f logs/*.log`
4. Make sure script is still running (it runs in infinite loop)

### Issue: "Out of Disk Space"
**Solution:**
1. Clear old videos: `rm output_videos/*.mp4 -v`
2. Compress logs: `gzip logs/*.log`
3. Increase disk space or reduce video quality

---

## Performance Optimization

### Reduce API Costs
```python
# Use "fast" quality for 3x cost savings
CONFIG["video_generation"]["quality"] = "fast"

# Generate once, post multiple times
# (schedule same prompt for different times)
```

### Improve Performance
```python
# Use SSD for output directory
CONFIG["output_dir"] = "/mnt/ssd/videos"

# Optimize scheduler checking interval
# (in main script, adjust sleep duration)
```

### Monitor Usage
```bash
# Check video generation costs
# Replicate: https://replicate.com/account/api-tokens

# Check API usage stats
python playertradehub_auto_poster.py --stats
```

---

## Next Steps

1. ✅ Install dependencies
2. ✅ Get API keys
3. ✅ Configure `config.json`
4. ✅ Test with `python playertradehub_auto_poster.py test`
5. ✅ Set up platform credentials
6. ✅ Run scheduler: `python playertradehub_auto_poster.py run`

For questions, check logs or refer to API documentation for each platform.

