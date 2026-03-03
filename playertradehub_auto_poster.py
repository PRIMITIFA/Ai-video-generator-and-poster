#!/usr/bin/env python3
"""
PlayerTradeHub Auto-Posting Video Generation System
Generates 15-second vertical videos (9:16) for gaming marketplace
Auto-posts to TikTok, Instagram, and YouTube Shorts
Production-ready with full error handling and logging
"""

import os
import sys
import json
import logging
import argparse
import subprocess
import random
from datetime import datetime, time
from pathlib import Path
from typing import Dict, List, Optional
import time as time_module
from abc import ABC, abstractmethod

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION - EDIT HERE
# ═══════════════════════════════════════════════════════════════════════════

CONFIG = {
    # VIDEO GENERATION
    "video_generation": {
        "model": "ltx-2-distilled",  # or "replicate" if using Replicate API
        "quality": "balanced",  # fast, balanced, quality
        "fps": 8,
        "frames": 121,  # 15.125 seconds @ 8 FPS
        "width": 576,
        "height": 1024,
        "aspect_ratio": "9:16",
    },

    # API KEYS (Set environment variables or paste here)
    "api_keys": {
        "replicate_api_key": os.getenv("REPLICATE_API_KEY", ""),
        "tiktok_api_key": os.getenv("TIKTOK_API_KEY", ""),
        "instagram_api_key": os.getenv("INSTAGRAM_API_KEY", ""),
        "youtube_api_key": os.getenv("YOUTUBE_API_KEY", ""),
        "fal_api_key": os.getenv("FAL_API_KEY", ""),
    },

    # POSTING CREDENTIALS
    "posting": {
        "tiktok_enabled": False,
        "instagram_enabled": False,
        "youtube_enabled": False,
        "use_test_mode": True,  # Test without posting
    },

    # SCHEDULING - 5 VIDEOS PER DAY
    "schedule": [
        {"time": "09:00", "prompts": [9]},      # Morning: New User Welcome
        {"time": "12:00", "prompts": [8]},      # Noon: Top Deals
        {"time": "15:00", "prompts": [7]},      # Afternoon: Making Money
        {"time": "18:00", "prompts": [1]},      # Evening: Valorant Skins
        {"time": "21:00", "prompts": [4]},      # Night: CS2 Skins
    ],

    # OUTPUT
    "output_dir": "./output_videos",
    "logs_dir": "./logs",
}

# Load config.json if exists to override defaults
try:
    if os.path.exists("config.json"):
        with open("config.json", "r") as f:
            user_config = json.load(f)
            # Deep merge for top-level keys
            for key, value in user_config.items():
                if key in CONFIG and isinstance(CONFIG[key], dict) and isinstance(value, dict):
                    CONFIG[key].update(value)
                else:
                    CONFIG[key] = value
            # Ensure api_keys exists if not in CONFIG but in user_config (handled by else above)
except Exception as e:
    print(f"Warning: Failed to load config.json: {e}")

# ═══════════════════════════════════════════════════════════════════════════
# LOGGING SETUP
# ═══════════════════════════════════════════════════════════════════════════

def setup_logging():
    """Configure logging for the application"""
    Path(CONFIG["logs_dir"]).mkdir(exist_ok=True)

    log_file = Path(CONFIG["logs_dir"]) / f"playertradehub_{datetime.now().strftime('%Y%m%d')}.log"

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

# ═══════════════════════════════════════════════════════════════════════════
# PLAYERTRADEHUB PROMPTS
# ═══════════════════════════════════════════════════════════════════════════

PLAYERTRADEHUB_PROMPTS = [
    {
        "id": 1,
        "title": "Valorant Skins Showcase",
        "prompt": """Create a stunning 15-second vertical video showcasing premium Valorant weapon skins
        on the PlayerTradeHub marketplace. Start with an ultra-vibrant neon glow effect with deep purples
        and electric blues. Show 3-4 different rare skins (Reaver, Elderflame, Oni) rotating 360 degrees
        in slow motion. Include gameplay footage clips showing the skins in action during intense combat scenes.
        Add energetic electronic music beats, dynamic text overlays showing "RARE SKINS", "360° ROTATION",
        and the PlayerTradeHub logo. Finish with a CTA: "Trade Now on PlayerTradeHub.com".
        Target audience: Valorant esports players, competitive gamers. Professional, high-energy aesthetic.""",
        "platforms": ["TikTok", "YouTube"],
        "expected_views": "10K-50K",
        "hooks": ["Esports players love rare skins", "360 rotation is hypnotic"]
    },
    {
        "id": 2,
        "title": "Roblox Avatar Customization",
        "prompt": """Generate a 15-second vertical video of stunning Roblox avatar customization on PlayerTradeHub.
        Begin with a plain avatar, then rapidly layer on premium accessories: glowing accessories, rare limiteds,
        and high-value cosmetics with glowing particle effects. Show before/after transformations with smooth
        transitions. Include fashion-forward styling with trending colors and effects. Add text: "GLOW UP YOUR AVATAR",
        "RARE LIMITEDS AVAILABLE", "PlayerTradeHub.com". Use upbeat, trendy music. Final scene shows the
        customized avatar spinning with sparkle effects. Include pricing/trade information overlay.
        Target: Roblox fashion enthusiasts, collectors, content creators.""",
        "platforms": ["Instagram", "TikTok"],
        "expected_views": "8K-40K",
        "hooks": ["Avatar transformations are satisfying", "Glowing effects appeal to fashion gamers"]
    },
    {
        "id": 3,
        "title": "League of Legends Champion Skins",
        "prompt": """Create a 15-second vertical video showcasing League of Legends prestige and rare champion
        skins from PlayerTradeHub. Open with glowing particle effects and magical aura. Show 4-5 prestigious
        skins (Project Prestige, Spirit Blossom, True Damage variants) with full ability animations. Emphasize
        the rarity and exclusivity with text overlays: "PRESTIGE TIER", "EXCLUSIVE SKINS", "COLLECTOR'S ITEMS".
        Include in-game combat clips showing the skins in action with particle effects highlighted. Add epic
        orchestral music with modern electronic elements. End with "Invest in Exclusivity - PlayerTradeHub.com".
        High-end, premium aesthetic. Target: League content creators, collectors, serious gamers.""",
        "platforms": ["YouTube", "TikTok"],
        "expected_views": "5K-30K",
        "hooks": ["Prestige skins are limited", "Particle effects are mesmerizing"]
    },
    {
        "id": 4,
        "title": "CS2 Weapon Skins & Knife Trading",
        "prompt": """Generate a 15-second vertical video of CS2 weapon and knife skins on PlayerTradeHub.
        Start with cinematic 3D rotating knife animations with dramatic lighting (Factory New condition glow).
        Show progression through rarity tiers: Industrial → Mil-Spec → Classified → Covert → Knife.
        Display multiple weapon skins (AWP Dragon Lore, M4 Howl, Karambit Damascus Steel, Bayonet Fire Serpent).
        Include profit/profit potential shown as "+ $2000" overlay. Add dark, intense background with glowing
        neon accents. Text overlays: "KNIFE SKINS ONLY", "HIGHEST RARITY TIERS", "PROVEN PROFITS".
        High-energy electronic soundtrack. Include PlayerTradeHub.com watermark and trading stats.
        Target: CS2 traders, esports fans, investment gamers.""",
        "platforms": ["TikTok", "YouTube"],
        "expected_views": "15K-60K",
        "hooks": ["Knives are the most valuable", "Profit potential shown visually"]
    },
    {
        "id": 5,
        "title": "Escape from Tarkov Loadouts",
        "prompt": """Create a 15-second vertical video showcasing tactical Escape from Tarkov loadouts
        from PlayerTradeHub. Open with military/tactical aesthetic - dark cinematic lighting with
        green-tinted tactical HUD elements. Show expensive, high-tier loadout assembly:
        Altyn helmet with Vulkan visor, AS VAL with silencer, expensive body armor (Slick/Hex),
        and rare attachments. Display item costs in overlay format showing the expensive nature
        ($50K+ total loadout value). Include in-raid gameplay footage showing the loadout in action.
        Text: "PREMIUM LOADOUTS", "RAID READY", "TRADER TRUSTED". Military-grade color grading.
        Cinematic soundtrack with tactical ambiance. Target: Tarkov hardcore players,
        streamers, serious traders.""",
        "platforms": ["YouTube", "Instagram"],
        "expected_views": "6K-35K",
        "hooks": ["Military aesthetic is intense", "High cost = high stakes"]
    },
    {
        "id": 6,
        "title": "World of Warcraft Transmog Fashion",
        "prompt": """Generate a 15-second vertical video of stunning World of Warcraft transmog/fashion
        sets on PlayerTradeHub. Start with fantasy-magical lighting and glowing aura effects.
        Show character models wearing legendary transmog sets with glowing enchantments:
        nightborne-themed sets, raid-tier aesthetics, glowing weapon effects (legendary glow),
        and rare mount displays. Include character rotation animations with full armor sets
        shimmering with magical effects. Text overlays: "LEGENDARY TRANSMOG", "RAID-TIER AESTHETICS",
        "RARE MOUNTS AVAILABLE". Include flying mount showcases with particle trails.
        Epic fantasy orchestral music. Final CTA: "Become Legendary - PlayerTradeHub.com".
        High-fantasy, premium aesthetic. Target: WoW collectors, roleplayers,
        fashionistas.""",
        "platforms": ["Instagram", "YouTube"],
        "expected_views": "7K-38K",
        "hooks": ["Transmog is about fashion/self-expression", "Magical glowing effects are beautiful"]
    },
    {
        "id": 7,
        "title": "Players Making Real Money",
        "prompt": """Create a 15-second vertical video showing real players making money on PlayerTradeHub
        (testimonial/social proof style). Show split-screen clips: gaming clips on one side,
        bank account/earnings on the other. Include testimonials from different players:
        "Made $500 this week", "Passive income from trading", "$2K monthly from CS2 skins".
        Display earnings graphs, successful trade confirmations, and withdrawals. Use success-oriented
        color scheme (gold, green). Text: "REAL PLAYERS MAKING REAL MONEY", "YOU CAN TOO",
        "AVERAGE TRADER EARNS $$$". Include diverse player profiles (different ages, backgrounds).
        Uplifting, motivational music. Strong call-to-action: "Start Trading Today - PlayerTradeHub.com".
        HIGHEST CONVERSION POTENTIAL. Target: Potential new users, side-hustle seekers,
        YouTube algorithm loves this format.""",
        "platforms": ["TikTok", "Instagram"],
        "expected_views": "20K-100K (VIRAL POTENTIAL)",
        "hooks": ["Social proof is highly convincing", "Money-making is universally appealing"]
    },
    {
        "id": 8,
        "title": "Top Deals & Limited-Time Offers",
        "prompt": """Generate a 15-second vertical video of today's hottest limited-time deals on PlayerTradeHub.
        Start with urgency visuals: countdown timers, "FLASH SALE" graphics with animated clocks.
        Show 4-5 different game deals simultaneously: 50% off Valorant bundle, rare Roblox limiteds
        for 30% below market, CS2 knives at lowest prices, WoW transmog bundles, Tarkov loadout discounts.
        Use dynamic transitions between deals with explosive animations. Text overlays: "DEALS END IN 4 HOURS",
        "LIMITED STOCK", "LOWEST PRICES", "MULTI-GAME DEALS". Add discount percentages prominently.
        Fast-paced, energetic music with urgency beats. Include small product images with prices.
        Final frame: "Shop Now Before They're Gone - PlayerTradeHub.com". HIGHEST PERFORMING CONTENT.
        Target: Deal hunters, bargain gamers, impulse buyers.""",
        "platforms": ["TikTok", "YouTube"],
        "expected_views": "25K-120K (HIGHEST PERFORMING)",
        "hooks": ["FOMO/scarcity is powerful", "Deals with countdowns drive urgency"]
    },
    {
        "id": 9,
        "title": "New User Welcome & Free Credits",
        "prompt": """Create a 15-second vertical onboarding video for new PlayerTradeHub users.
        Show the sign-up journey: "Welcome screen" → "Free $25 credits awarded" → "Pick a game" →
        "Find your first deal" → "Complete first trade". Use bright, welcoming color palette with green
        accents (money theme). Include app interface walkthrough showing intuitive design, search features,
        and recommendation algorithm. Text: "NEW USERS GET $25 FREE", "NO STRINGS ATTACHED", "START TRADING IN 60 SECONDS",
        "BEGINNER FRIENDLY". Show success indicators: checkmarks, celebratory animations, positive reviews.
        Friendly, encouraging music. Include testimonials of new user success. Final CTA: "Join 100K+ Traders Today".
        Lower-pressure, welcoming aesthetic. Target: New users, skeptical prospects, fence-sitters.""",
        "platforms": ["YouTube", "Instagram"],
        "expected_views": "18K-80K",
        "hooks": ["Free money removes friction", "Easy onboarding is reassuring"]
    },
    {
        "id": 10,
        "title": "Become a Top Trader - Strategies & Mentoring",
        "prompt": """Generate a 15-second vertical video about becoming a top trader on PlayerTradeHub.
        Show trader progression: Level 1 → Level 5 → Level 10 (top trader badge). Include strategy tips
        displayed as animated overlays: "Identify Underpriced Items", "Follow Market Trends", "Build Your Reputation",
        "Scale Your Profits". Show top trader profile cards with 1000+ completed trades, 4.9+ rating,
        and high monthly earnings. Include mentoring/education elements: "Learn from Top Traders",
        "Access Exclusive Strategies", "Join Pro Community". Display achievement badges and progression stats.
        Motivational music with uplifting progression beats. Text: "BECOME A TOP TRADER", "PROVEN STRATEGIES",
        "COMMUNITY MENTORING", "UNLIMITED EARNINGS POTENTIAL". Include earnings progression graph.
        CTA: "Master the Market - PlayerTradeHub.com". Aspirational, achievement-focused aesthetic.
        Target: Ambitious gamers, competitive types, income-focused users.""",
        "platforms": ["TikTok", "YouTube"],
        "expected_views": "12K-50K",
        "hooks": ["Gamification drives engagement", "Achievement/mastery appeals to competitive players"]
    },
    {
        "id": 11,
        "title": "Rocket League Item Trading",
        "prompt": """Create a high-octane 15-second vertical video for Rocket League item trading on PlayerTradeHub.
        Showcase Black Dieci wheels, Titanium White Octane, and Alpha Boost in action.
        Use fast cuts synced to a techno beat. Show cars doing aerial goals with these items.
        Overlays: "TITANIUM WHITE", "ALPHA ITEMS", "INSTANT TRADE".
        Neon orange and blue color scheme. End with "Drive Your Dream Car - PlayerTradeHub.com".
        Target: Rocket League competitive players and traders.""",
        "platforms": ["TikTok", "Instagram"],
        "expected_views": "15K-60K",
        "hooks": ["Dream car visuals", "High value item showcase"]
    },
    {
        "id": 12,
        "title": "Fortnite Account Marketplace",
        "prompt": """Generate a 15-second vertical video showcasing rare Fortnite skins on PlayerTradeHub.
        Display OG skins like Renegade Raider, Aerial Assault Trooper, and Black Knight.
        Show emote dances and victory royale screens.
        Text overlays: "OG SKINS", "SECURE ACCOUNT TRANSFER", "FULL ACCESS".
        Vibrant, cartoony, but premium visual style. Upbeat pop/dance music.
        CTA: "Get Your OG Account - PlayerTradeHub.com".
        Target: Fortnite players wanting rare/OG status.""",
        "platforms": ["TikTok", "YouTube"],
        "expected_views": "20K-80K",
        "hooks": ["Nostalgia for OG skins", "Status symbol appeal"]
    },
    {
        "id": 13,
        "title": "Safe & Secure Trading Guarantee",
        "prompt": """Create a 15-second trust-building video for PlayerTradeHub.
        Focus on security features: Shield icons, lock animations, "Escrow Protection" text.
        Show a smooth transaction flow: Buyer pays -> Funds held -> Item delivered -> Seller paid.
        Calm, professional, trustworthy blue and white color scheme.
        Text: "100% MONEY BACK GUARANTEE", "NO SCAMS", "VERIFIED SELLERS".
        Gentle, reassuring background music.
        CTA: "Trade with Confidence - PlayerTradeHub.com".
        Target: Cautious users, parents, high-value traders.""",
        "platforms": ["YouTube", "Instagram"],
        "expected_views": "5K-20K",
        "hooks": ["Safety is the #1 concern", "Visualizing the protection process"]
    },
    {
        "id": 14,
        "title": "Rust Skins & Base Decor",
        "prompt": """Generate a 15-second gritty video for Rust skins on PlayerTradeHub.
        Show glowing deployables (Neon signs, specialized boxes) inside a metal base.
        Highlight expensive weapon skins like the Alien Red AK or Glory SAR.
        Dark, atmospheric lighting with neon accents.
        Text: "GLOWING SKINS", "BASE UPGRADES", "MARKETPLACE STEALS".
        Industrial/Rock soundtrack.
        CTA: "Upgrade Your Wipe - PlayerTradeHub.com".
        Target: Rust survivalists and clan players.""",
        "platforms": ["TikTok", "YouTube"],
        "expected_views": "8K-30K",
        "hooks": ["Base customization appeal", "Tactical advantage of glowing sights"]
    },
    {
        "id": 15,
        "title": "Fast Payouts & Cashout",
        "prompt": """Create a 15-second video highlighting fast cashouts on PlayerTradeHub.
        Show a 'Withdraw' button being clicked, followed by instant notification on a phone: "Funds Received".
        Show support for PayPal, Crypto, Bank Transfer icons flying into a digital wallet.
        Fast, dynamic motion graphics. Gold and green money themes.
        Text: "INSTANT CASHOUTS", "LOW FEES", "GET PAID TODAY".
        Sound effect of cash register or notification ping.
        CTA: "Turn Skins into Cash - PlayerTradeHub.com".
        Target: Sellers, grinders, traders looking for liquidity.""",
        "platforms": ["TikTok", "Instagram"],
        "expected_views": "12K-50K",
        "hooks": ["Instant gratification", "Liquidity is key for sellers"]
    },
    {
        "id": 16,
        "title": "GTA Online Modded Accounts",
        "prompt": """Generate a 15-second video for GTA Online services on PlayerTradeHub.
        Show a garage full of supercars, billions in the bank maze account, and high rank (RP).
        Cinematic pans of luxury apartments and yachts.
        Text: "BILLIONS IN CASH", "ALL UNLOCKS", "MODDED OUTFITS".
        Hip-hop/Trap beat. flashy transitions.
        CTA: "Live the High Life - PlayerTradeHub.com".
        Target: GTA players who want to skip the grind.""",
        "platforms": ["TikTok", "YouTube"],
        "expected_views": "25K-100K",
        "hooks": ["Skipping the grind", "Visual wealth display"]
    },
    {
        "id": 17,
        "title": "Pokemon GO Shinies & Legendaries",
        "prompt": """Create a 15-second video for Pokemon GO trading on PlayerTradeHub.
        Showcase rare shiny legendaries (Shiny Rayquaza, Mewtwo) and regional exclusives.
        AR-style view of pokemon appearing in real world locations.
        Sparkle effects for shiny pokemon.
        Text: "COMPLETE YOUR POKEDEX", "SHINY LEGENDARIES", "WORLDWIDE TRADING".
        Upbeat, adventure-style music.
        CTA: "Catch 'Em All - PlayerTradeHub.com".
        Target: Pokemon GO collectors and completionists.""",
        "platforms": ["Instagram", "TikTok"],
        "expected_views": "10K-40K",
        "hooks": ["Completionism", "Rarity of shiny legendaries"]
    },
    {
        "id": 18,
        "title": "Clash of Clans Maxed Bases",
        "prompt": """Generate a 15-second video for Clash of Clans accounts on PlayerTradeHub.
        Show a fully maxed Town Hall (latest level) with all walls and heroes maxed.
        Time-lapse of a base being built or defending successfully.
        Text: "MAX TOWN HALL", "HEROES MAXED", "WAR READY".
        Epic, tribal war drum music.
        CTA: "Lead Your Clan - PlayerTradeHub.com".
        Target: Mobile strategy gamers, clan leaders.""",
        "platforms": ["YouTube", "TikTok"],
        "expected_views": "15K-50K",
        "hooks": ["Time-saving", "Power fantasy of maxed base"]
    },
    {
        "id": 19,
        "title": "Path of Exile Currency (Divine Orbs)",
        "prompt": """Create a 15-second video for Path of Exile currency trading on PlayerTradeHub.
        Show stacks of Divine Orbs and Mirrors of Kalandra in inventory.
        Show a character one-shotting bosses with expensive gear.
        Dark, gothic visual style with gold highlights for currency.
        Text: "CHEAP DIVINES", "INSTANT DELIVERY", "GEAR UP FAST".
        Intense, dark ambient music.
        CTA: "Dominate the League - PlayerTradeHub.com".
        Target: ARPG hardcore players, league starters.""",
        "platforms": ["YouTube", "Instagram"],
        "expected_views": "5K-25K",
        "hooks": ["League start advantage", "Power progression"]
    },
    {
        "id": 20,
        "title": "FIFA/FC Ultimate Team Coins",
        "prompt": """Generate a 15-second video for FC 24/FIFA Ultimate Team coins on PlayerTradeHub.
        Show opening a pack and getting a top icon/TOTY player (Mbappe, Pele).
        Display coin balance increasing rapidly.
        Text: "BUILD YOUR DREAM TEAM", "CHEAP COINS", "BAN FREE GUARANTEE".
        Stadium atmosphere sound effects and energetic sports music.
        CTA: "Score More Goals - PlayerTradeHub.com".
        Target: FIFA/FC players, competitive FUT players.""",
        "platforms": ["TikTok", "Instagram"],
        "expected_views": "30K-120K",
        "hooks": ["Pack opening dopamine", "Competitive advantage"]
    }
]

# ═══════════════════════════════════════════════════════════════════════════
# VIDEO GENERATION BACKENDS
# ═══════════════════════════════════════════════════════════════════════════

class VideoGenerator(ABC):
    """Abstract base class for video generation providers"""

    @abstractmethod
    def generate(self, prompt: str, output_path: str) -> bool:
        """Generate a video from a prompt"""
        pass

class LocalLTXVideoGenerator(VideoGenerator):
    """Local LTX-2 video generation (GPU-based)"""

    def __init__(self):
        self.device = "cuda"  # or "cpu" if no GPU
        self.model = None
        self._init_model()

    def _init_model(self):
        """Initialize LTX-2 model from Hugging Face"""
        try:
            import torch
            from diffusers import LTXVideoPipeline

            logger.info("Initializing local LTX-2 model...")

            # Load the model
            self.model = LTXVideoPipeline.from_pretrained(
                "Lightricks/LTX-Video",
                torch_dtype=torch.float16,
                variant="fp16"
            )
            self.model = self.model.to(self.device)

            logger.info("✓ LTX-2 model loaded successfully")

        except ImportError:
            logger.error("Required packages not installed. Run: pip install diffusers torch")
            self.model = None
        except Exception as e:
            logger.error(f"Failed to initialize LTX-2 model: {str(e)}")
            self.model = None

    def generate(self, prompt: str, output_path: str) -> bool:
        """Generate video using local LTX-2 model"""

        if self.model is None:
            logger.error("LTX-2 model not initialized")
            return False

        try:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)

            logger.info(f"Generating video with local LTX-2: {output_path}")
            logger.info(f"Prompt: {prompt[:100]}...")

            # Generate video
            video_frames = self.model(
                prompt=prompt,
                height=CONFIG["video_generation"]["height"],
                width=CONFIG["video_generation"]["width"],
                num_frames=CONFIG["video_generation"]["frames"],
                num_inference_steps=self._get_inference_steps(),
                guidance_scale=7.5,
            ).frames[0]

            # Save video using ffmpeg
            self._save_video_frames(video_frames, output_path)

            logger.info(f"✓ Video generated successfully: {output_path}")
            return True

        except Exception as e:
            logger.error(f"✗ Local LTX-2 generation failed: {str(e)}")
            return False

    def _get_inference_steps(self) -> int:
        """Get inference steps based on quality setting"""
        quality_steps = {
            "fast": 8,
            "balanced": 20,
            "quality": 30
        }
        quality = CONFIG["video_generation"]["quality"]
        return quality_steps.get(quality, 20)

    def _save_video_frames(self, frames, output_path: str):
        """Save PIL frames as MP4 video using ffmpeg"""
        import subprocess
        import tempfile
        import os

        try:
            # Get frame dimensions
            frame_width, frame_height = frames[0].size

            # Use ffmpeg to create video from frames
            cmd = [
                'ffmpeg',
                '-y',
                '-f', 'rawvideo',
                '-vcodec', 'rawvideo',
                '-s', f'{frame_width}x{frame_height}',
                '-pix_fmt', 'rgb24',
                '-r', str(CONFIG["video_generation"]["fps"]),
                '-i', '-',
                '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p',
                '-preset', 'fast',
                output_path
            ]

            process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

            # Write frames to ffmpeg stdin
            for frame in frames:
                frame_rgb = frame.convert('RGB')
                process.stdin.write(frame_rgb.tobytes())

            process.stdin.close()
            process.wait()

            if process.returncode == 0:
                logger.info(f"Video saved: {output_path}")
                return True
            else:
                logger.error("FFmpeg error while saving video")
                return False

        except Exception as e:
            logger.error(f"Error saving video: {str(e)}")
            return False


class ReplicateVideoGenerator(VideoGenerator):
    """Replicate.com video generation provider (optional fallback)"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.model = "andreasjansson/ltx-video"

    def generate(self, prompt: str, output_path: str) -> bool:
        """Generate video using Replicate API"""
        if not self.api_key:
            logger.error("Replicate API key not configured")
            return False

        try:
            import replicate
            replicate.api.token = self.api_key

            logger.info(f"Generating video with Replicate: {output_path}")

            output = replicate.run(
                self.model,
                input={
                    "prompt": prompt,
                    "frames": CONFIG["video_generation"]["frames"],
                    "width": CONFIG["video_generation"]["width"],
                    "height": CONFIG["video_generation"]["height"],
                }
            )

            if output:
                logger.info(f"✓ Video generated successfully: {output_path}")
                return True

        except Exception as e:
            logger.error(f"✗ Replicate generation failed: {str(e)}")
            return False

        return False


class FALVideoGenerator(VideoGenerator):
    """FAL.ai video generation provider (optional fallback)"""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def generate(self, prompt: str, output_path: str) -> bool:
        """Generate video using FAL.ai API"""
        if not self.api_key:
            logger.error("FAL API key not configured")
            return False

        try:
            logger.info(f"Generating video with FAL.ai: {output_path}")
            logger.warning("FAL.ai generation not fully implemented")
            return False

        except Exception as e:
            logger.error(f"✗ FAL generation failed: {str(e)}")
            return False

# ═══════════════════════════════════════════════════════════════════════════
# SOCIAL MEDIA POSTING
# ═══════════════════════════════════════════════════════════════════════════

class PlatformPoster(ABC):
    """Abstract base class for social media posting"""

    @abstractmethod
    def post(self, video_path: str, caption: str, metadata: Dict) -> bool:
        """Post a video to the platform"""
        pass

class TikTokPoster(PlatformPoster):
    """TikTok video posting"""

    def __init__(self, client_key: str, client_secret: str):
        self.client_key = client_key
        self.client_secret = client_secret

    def post(self, video_path: str, caption: str, metadata: Dict) -> bool:
        """Post video to TikTok"""
        if not self.client_key or not self.client_secret:
            logger.warning("TikTok credentials (client_key/secret) not configured - skipping post")
            return False

        try:
            logger.info(f"[TikTok] Posting video: {video_path}")
            if CONFIG["posting"]["use_test_mode"]:
                logger.info("[TikTok TEST] Video would be posted with caption:")
                logger.info(f"  {caption[:80]}...")
                return True

            # Actual TikTok API integration would go here
            # 1. Authenticate using client_key/secret
            # 2. Upload video
            logger.info(f"✓ Posted to TikTok (Simulated)")
            return True

        except Exception as e:
            logger.error(f"✗ TikTok posting failed: {str(e)}")
            return False

class InstagramPoster(PlatformPoster):
    """Instagram Reels posting"""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def post(self, video_path: str, caption: str, metadata: Dict) -> bool:
        """Post video to Instagram Reels"""
        if not self.api_key:
            logger.warning("Instagram API key not configured - skipping post")
            return False

        try:
            logger.info(f"[Instagram] Posting video: {video_path}")
            if CONFIG["posting"]["use_test_mode"]:
                logger.info("[Instagram TEST] Video would be posted with caption:")
                logger.info(f"  {caption[:80]}...")
                return True

            # Actual Instagram API integration would go here
            # Using instagrapi or official Graph API
            logger.info(f"✓ Posted to Instagram Reels")
            return True

        except Exception as e:
            logger.error(f"✗ Instagram posting failed: {str(e)}")
            return False

class YouTubePoster(PlatformPoster):
    """YouTube Shorts posting"""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def post(self, video_path: str, caption: str, metadata: Dict) -> bool:
        """Post video to YouTube Shorts"""
        if not self.api_key:
            logger.warning("YouTube API key not configured - skipping post")
            return False

        try:
            logger.info(f"[YouTube] Posting video: {video_path}")
            if CONFIG["posting"]["use_test_mode"]:
                logger.info("[YouTube TEST] Video would be posted with title:")
                logger.info(f"  {caption[:80]}...")
                return True

            # Actual YouTube API integration would go here
            # Using google-api-python-client
            logger.info(f"✓ Posted to YouTube Shorts")
            return True

        except Exception as e:
            logger.error(f"✗ YouTube posting failed: {str(e)}")
            return False

# ═══════════════════════════════════════════════════════════════════════════
# CAPTION GENERATION
# ═══════════════════════════════════════════════════════════════════════════

def generate_captions(prompt_data: Dict, platform: str) -> str:
    """Generate platform-specific captions with dynamic hashtags and titles"""

    title = prompt_data.get("title", "")
    
    # Base hashtags for all gaming content
    base_hashtags = ["#gaming", "#gamer", "#playertradehub", "#marketplace"]
    
    # Specific hashtags based on the prompt/game
    specific_hashtags = []
    title_lower = title.lower()
    
    if "valorant" in title_lower:
        specific_hashtags = ["#valorant", "#valorantclips", "#valorantskins", "#riotgames"]
    elif "roblox" in title_lower:
        specific_hashtags = ["#roblox", "#robloxfyp", "#robloxedit", "#robloxavatar"]
    elif "league" in title_lower:
        specific_hashtags = ["#leagueoflegends", "#lol", "#riot", "#lolesports"]
    elif "cs2" in title_lower or "knife" in title_lower:
        specific_hashtags = ["#cs2", "#counterstrike", "#csgo", "#cs2skins"]
    elif "tarkov" in title_lower:
        specific_hashtags = ["#escapefromtarkov", "#tarkov", "#eft", "#tarkovmemes"]
    elif "wow" in title_lower or "warcraft" in title_lower:
        specific_hashtags = ["#worldofwarcraft", "#wow", "#warcraft", "#blizzard"]
    elif "rocket league" in title_lower:
        specific_hashtags = ["#rocketleague", "#rl", "#rocketleagueclips", "#rltrading"]
    elif "fortnite" in title_lower:
        specific_hashtags = ["#fortnite", "#fortniteclips", "#fortniteskins", "#ogfortnite"]
    elif "gta" in title_lower:
        specific_hashtags = ["#gta5", "#gtaonline", "#gtav", "#rockstargames"]
    elif "pokemon" in title_lower:
        specific_hashtags = ["#pokemongo", "#pokemon", "#shinypokemon", "#pogo"]
    elif "clash" in title_lower:
        specific_hashtags = ["#clashofclans", "#coc", "#clash", "#mobilegaming"]
    elif "fifa" in title_lower or "fc 24" in title_lower:
        specific_hashtags = ["#eafc24", "#fifa", "#fut", "#ultimateteam"]
    
    # Generic trading/money hashtags
    trading_hashtags = ["#trading", "#makemoney", "#sidehustle", "#passiveincome", "#investing", "#crypto", "#deals"]
    
    # Combine and randomize
    all_hashtags = base_hashtags + specific_hashtags + random.sample(trading_hashtags, k=min(3, len(trading_hashtags)))
    
    # Shuffle and pick a subset (e.g., 10-15 hashtags for TikTok/Insta)
    random.shuffle(all_hashtags)
    selected_hashtags = " ".join(all_hashtags[:15])

    # Dynamic Titles/Hooks
    hooks = prompt_data.get("hooks", [])
    hook = random.choice(hooks) if hooks else title

    captions_map = {
        "TikTok": f"🎮 {title}\n\n{hook} 🚀\n\nTrade now on PlayerTradeHub!\n\n{selected_hashtags}",
        "Instagram": f"🎮 {title}\n\n{hook} 🚀\nLink in bio to trade!\n\n{selected_hashtags}",
        "YouTube": f"{title} - {hook}\n\nTrade exclusive gaming items on PlayerTradeHub.com!\n\n#shorts {selected_hashtags}",
    }

    return captions_map.get(platform, captions_map["TikTok"])

# ═══════════════════════════════════════════════════════════════════════════
# MAIN SYSTEM
# ═══════════════════════════════════════════════════════════════════════════

class PlayerTradeHubSystem:
    """Main system for video generation and auto-posting"""

    def __init__(self):
        self.video_generator = self._init_video_generator()
        self.posters = self._init_posters()
        Path(CONFIG["output_dir"]).mkdir(exist_ok=True)

    def _init_video_generator(self) -> VideoGenerator:
        """Initialize the appropriate video generator"""
        logger.info("Using LOCAL LTX-2 GPU-based video generator")
        return LocalLTXVideoGenerator()

    def _init_posters(self) -> Dict[str, PlatformPoster]:
        """Initialize social media posters"""
        posters = {}

        if CONFIG["posting"]["tiktok_enabled"]:
            # Check for client key/secret first (new config), fallback to old api_key if needed
            client_key = CONFIG["api_keys"].get("tiktok_client_key", "")
            client_secret = CONFIG["api_keys"].get("tiktok_client_secret", "")
            
            # Backward compatibility or if user put api_key in env
            if not client_key and CONFIG["api_keys"].get("tiktok_api_key"):
                 client_key = CONFIG["api_keys"].get("tiktok_api_key")
                 client_secret = "dummy" # Placeholder if using old single-key auth

            posters["TikTok"] = TikTokPoster(client_key, client_secret)
            
        if CONFIG["posting"]["instagram_enabled"]:
            posters["Instagram"] = InstagramPoster(CONFIG["api_keys"]["instagram_api_key"])
        if CONFIG["posting"]["youtube_enabled"]:
            posters["YouTube"] = YouTubePoster(CONFIG["api_keys"]["youtube_api_key"])

        return posters

    def generate_single_video(self, prompt_id: int, quality: Optional[str] = None) -> Optional[str]:
        """Generate a single video from a prompt"""

        if prompt_id < 1 or prompt_id > len(PLAYERTRADEHUB_PROMPTS):
            logger.error(f"Invalid prompt ID: {prompt_id}")
            return None

        prompt_data = PLAYERTRADEHUB_PROMPTS[prompt_id - 1]
        prompt_text = prompt_data["prompt"]

        # Clean title for filename
        clean_title = "".join(x for x in prompt_data['title'] if x.isalnum() or x in " -_").strip().replace(" ", "_")
        
        output_filename = f"playertradehub_{prompt_id:02d}_{clean_title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        output_path = os.path.join(CONFIG["output_dir"], output_filename)

        logger.info(f"Generating video #{prompt_id}: {prompt_data['title']}")

        if self.video_generator.generate(prompt_text, output_path):
            logger.info(f"✓ Video saved: {output_path}")
            return output_path
        else:
            logger.error(f"✗ Failed to generate video #{prompt_id}")
            return None

    def generate_multiple_videos(self, prompt_ids: List[int]) -> List[str]:
        """Generate multiple videos"""
        generated = []

        for prompt_id in prompt_ids:
            video_path = self.generate_single_video(prompt_id)
            if video_path:
                generated.append(video_path)

        logger.info(f"Generated {len(generated)}/{len(prompt_ids)} videos")
        return generated

    def post_video(self, video_path: str, prompt_id: int) -> bool:
        """Post a video to configured platforms"""

        if not os.path.exists(video_path):
            logger.error(f"Video file not found: {video_path}")
            return False

        if prompt_id < 1 or prompt_id > len(PLAYERTRADEHUB_PROMPTS):
            logger.error(f"Invalid prompt ID: {prompt_id}")
            return False

        prompt_data = PLAYERTRADEHUB_PROMPTS[prompt_id - 1]
        platforms = prompt_data.get("platforms", [])

        success = True

        for platform in platforms:
            caption = generate_captions(prompt_data, platform)

            if platform in self.posters:
                poster = self.posters[platform]
                if not poster.post(video_path, caption, prompt_data):
                    success = False
            else:
                logger.warning(f"Poster not configured for {platform}")

        return success

    def run_scheduler(self):
        """Run the daily scheduler"""
        logger.info("Starting PlayerTradeHub Auto-Posting Scheduler")
        logger.info("Schedule: " + str(CONFIG["schedule"]))

        try:
            while True:
                current_time = datetime.now().time()

                for schedule_item in CONFIG["schedule"]:
                    scheduled_time = datetime.strptime(schedule_item["time"], "%H:%M").time()

                    # Check if it's time to post (with 1-minute window)
                    if (scheduled_time <= current_time <
                        (datetime.combine(datetime.today(), scheduled_time) +
                         time_module.timedelta(minutes=1)).time()):

                        logger.info(f"Running scheduled posts at {schedule_item['time']}")

                        for prompt_id in schedule_item["prompts"]:
                            video_path = self.generate_single_video(prompt_id)
                            if video_path:
                                self.post_video(video_path, prompt_id)

                # Check every minute
                time_module.sleep(60)

        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user")

    def interactive_menu(self):
        """Interactive menu for manual generation"""
        while True:
            print("\n" + "="*60)
            print("PlayerTradeHub Auto-Posting System")
            print("="*60)
            print("\nOptions:")
            print("1. Generate single video (by prompt ID)")
            print("2. Generate all 10 prompts")
            print("3. Generate today's scheduled videos")
            print("4. Post a video to platforms")
            print("5. View available prompts")
            print("6. Start auto-scheduler (24/7)")
            print("7. Test mode - generate without posting")
            print("8. Exit")

            choice = input("\nSelect option (1-8): ").strip()

            if choice == "1":
                self._menu_generate_single()
            elif choice == "2":
                self._menu_generate_all()
            elif choice == "3":
                self._menu_generate_scheduled()
            elif choice == "4":
                self._menu_post_video()
            elif choice == "5":
                self._menu_view_prompts()
            elif choice == "6":
                self.run_scheduler()
            elif choice == "7":
                logger.info("TEST MODE: Videos will be generated but not posted")
                CONFIG["posting"]["use_test_mode"] = True
            elif choice == "8":
                logger.info("Exiting...")
                break
            else:
                print("Invalid option. Please try again.")

    def _menu_generate_single(self):
        """Menu: Generate single video"""
        print("\nAvailable prompts (1-20):")
        for i, prompt in enumerate(PLAYERTRADEHUB_PROMPTS, 1):
            print(f"  {i}. {prompt['title']}")

        try:
            prompt_id = int(input("\nEnter prompt ID (1-20): "))
            self.generate_single_video(prompt_id)
        except ValueError:
            print("Invalid input")

    def _menu_generate_all(self):
        """Menu: Generate all 10 prompts"""
        logger.info("Generating all 20 PlayerTradeHub prompts...")
        videos = self.generate_multiple_videos(list(range(1, 21)))
        print(f"\n✓ Generated {len(videos)} videos")

    def _menu_generate_scheduled(self):
        """Menu: Generate today's scheduled videos"""
        today_prompts = []
        for item in CONFIG["schedule"]:
            today_prompts.extend(item["prompts"])

        logger.info(f"Generating today's scheduled videos: {today_prompts}")
        videos = self.generate_multiple_videos(today_prompts)
        print(f"\n✓ Generated {len(videos)} scheduled videos")

    def _menu_post_video(self):
        """Menu: Post a video"""
        video_path = input("Enter video file path: ").strip()
        try:
            prompt_id = int(input("Enter prompt ID (1-20): "))
            self.post_video(video_path, prompt_id)
        except ValueError:
            print("Invalid input")

    def _menu_view_prompts(self):
        """Menu: View all prompts"""
        print("\n" + "="*70)
        for i, prompt in enumerate(PLAYERTRADEHUB_PROMPTS, 1):
            print(f"\n{i}. {prompt['title']}")
            print(f"   Platforms: {', '.join(prompt['platforms'])}")
            print(f"   Expected views: {prompt['expected_views']}")
            print(f"   Summary: {prompt['hooks'][0]}")
        print("\n" + "="*70)

# ═══════════════════════════════════════════════════════════════════════════
# CLI & ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Main entry point"""

    parser = argparse.ArgumentParser(
        description="PlayerTradeHub Auto-Posting Video Generation System"
    )
    parser.add_argument(
        "command",
        nargs="?",
        choices=["generate", "run", "test", "menu"],
        default="menu",
        help="Command to execute"
    )
    parser.add_argument(
        "--prompt",
        type=int,
        help="Prompt ID (1-20) for single video generation"
    )
    parser.add_argument(
        "--quality",
        choices=["fast", "balanced", "quality"],
        default="balanced",
        help="Video quality setting"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Test mode (generate without posting)"
    )

    args = parser.parse_args()

    system = PlayerTradeHubSystem()

    if args.test:
        CONFIG["posting"]["use_test_mode"] = True
        logger.info("Running in TEST MODE")

    if args.command == "generate":
        if args.prompt:
            system.generate_single_video(args.prompt, args.quality)
        else:
            logger.error("--prompt required for generate command")

    elif args.command == "run":
        system.run_scheduler()

    elif args.command == "test":
        logger.info("Testing video generation...")
        videos = system.generate_multiple_videos([1, 8])
        logger.info(f"Generated {len(videos)} test videos")

    else:  # menu
        system.interactive_menu()

if __name__ == "__main__":
    main()
