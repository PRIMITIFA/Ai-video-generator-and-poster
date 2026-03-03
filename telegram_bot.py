#!/usr/bin/env python3
"""
PlayerTradeHub Telegram Bot
Remote control video generation and auto-posting via Telegram
"""

import os
import logging
import threading
import time
from datetime import datetime
from typing import Dict
from dotenv import load_dotenv
import asyncio

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

# Load environment variables from .env if present
load_dotenv()

# Get token from environment variable or hardcode here
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# Only allow these Telegram user IDs to control the bot
ALLOWED_USERS = [8408767257]  # Replace with your Telegram user ID

# Configuration
BOT_CONFIG = {
    "auto_posting": {
        "enabled": False,
        "tiktok": False,
        "instagram": False,
        "youtube": False
    },
    "scheduler": {
        "enabled": False,
        "videos_per_day": 3,
        "times": ["09:00", "14:00", "20:00"]
    }
}

# System state
system_state = {
    "status": "idle",
    "generating": False,
    "last_video": None,
    "videos_today": 0,
    "total_generated": 0,
    "scheduler_running": False
}

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════
# PERMISSION CHECK
# ═══════════════════════════════════════════════════════════════════════════

def is_authorized(user_id: int) -> bool:
    """Check if user is authorized to use bot"""
    return user_id in ALLOWED_USERS

async def check_auth(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check authorization and send error if not authorized"""
    if not is_authorized(update.effective_user.id):
        await update.message.reply_text(
            "❌ You are not authorized to use this bot.\n"
            f"Your ID: {update.effective_user.id}"
        )
        return False
    return True

# ═══════════════════════════════════════════════════════════════════════════
# COMMAND HANDLERS
# ═══════════════════════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command"""
    if not await check_auth(update, context):
        return

    keyboard = [
        [
            InlineKeyboardButton("🎬 Generate Video", callback_data="generate"),
            InlineKeyboardButton("📊 Status", callback_data="status")
        ],
        [
            InlineKeyboardButton("⚙️ Settings", callback_data="settings"),
            InlineKeyboardButton("🤖 Scheduler", callback_data="scheduler")
        ],
        [
            InlineKeyboardButton("📋 Logs", callback_data="logs"),
            InlineKeyboardButton("ℹ️ Help", callback_data="help")
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "🎬 *PlayerTradeHub Remote Control*\n\n"
        "Control your video generation system via Telegram!\n\n"
        "Select an option below:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    if not await check_auth(update, context):
        return

    help_text = """
*Available Commands:*

/start - Main menu
/help - Show this message
/status - Check system status
/generate - Generate a video
/scheduler - Control scheduler
/config - Show configuration
/reset - Reset system state

*Inline Buttons:*
- 🎬 Generate Video
- 📊 Status
- ⚙️ Settings
- 🤖 Scheduler
- 📋 Logs

*Tips:*
- Videos are saved to output_videos/ folder
- Check logs to see generation details
- Enable auto-posting to post to platforms
- Use scheduler for 24/7 generation
    """

    await update.message.reply_text(help_text, parse_mode="Markdown")

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check system status"""
    if not await check_auth(update, context):
        return

    status_text = f"""
*📊 System Status*

Status: {system_state['status'].upper()}
Generating: {'🟢 Yes' if system_state['generating'] else '🔴 No'}
Videos Today: {system_state['videos_today']}
Total Generated: {system_state['total_generated']}
Scheduler: {'🟢 Running' if system_state['scheduler_running'] else '🔴 Stopped'}

*Auto-Posting:*
Enabled: {'✅ Yes' if BOT_CONFIG['auto_posting']['enabled'] else '❌ No'}
TikTok: {'✅' if BOT_CONFIG['auto_posting']['tiktok'] else '❌'}
Instagram: {'✅' if BOT_CONFIG['auto_posting']['instagram'] else '❌'}
YouTube: {'✅' if BOT_CONFIG['auto_posting']['youtube'] else '❌'}

Last Video: {system_state['last_video'] or 'Never'}
    """

    keyboard = [
        [InlineKeyboardButton("🔄 Refresh", callback_data="status")],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu")]
    ]

    await update.message.reply_text(
        status_text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

# ═══════════════════════════════════════════════════════════════════════════
# CALLBACK HANDLERS (Button Presses)
# ═══════════════════════════════════════════════════════════════════════════

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button presses"""
    query = update.callback_query
    await query.answer()

    if query.data == "generate":
        await generate_menu(query, context)

    elif query.data == "status":
        await show_status(query, context)

    elif query.data == "settings":
        await settings_menu(query, context)

    elif query.data == "scheduler":
        await scheduler_menu(query, context)

    elif query.data == "logs":
        await show_logs(query, context)

    elif query.data == "help":
        await show_help(query, context)

    elif query.data == "menu":
        await show_menu(query, context)

    elif query.data.startswith("generate_"):
        prompt_id = int(query.data.split("_")[1])
        await generate_video(query, context, prompt_id)

    elif query.data.startswith("quality_"):
        quality = query.data.split("_")[1]
        await set_quality_and_generate(query, context, quality)

    elif query.data == "toggle_auto_posting":
        BOT_CONFIG["auto_posting"]["enabled"] = not BOT_CONFIG["auto_posting"]["enabled"]
        await settings_menu(query, context)

    elif query.data.startswith("toggle_"):
        platform = query.data.split("_")[1]
        BOT_CONFIG["auto_posting"][platform] = not BOT_CONFIG["auto_posting"][platform]
        await settings_menu(query, context)

    elif query.data == "start_scheduler":
        system_state["scheduler_running"] = True
        await query.edit_message_text("✅ Scheduler started!")
        await scheduler_menu(query, context)

    elif query.data == "stop_scheduler":
        system_state["scheduler_running"] = False
        await query.edit_message_text("❌ Scheduler stopped!")
        await scheduler_menu(query, context)

async def generate_menu(query, context):
    """Show generate menu with prompt selection"""
    keyboard = [
        [InlineKeyboardButton("1️⃣ Valorant", callback_data="generate_1"),
         InlineKeyboardButton("2️⃣ Roblox", callback_data="generate_2")],
        [InlineKeyboardButton("3️⃣ LoL", callback_data="generate_3"),
         InlineKeyboardButton("4️⃣ CS2", callback_data="generate_4")],
        [InlineKeyboardButton("5️⃣ Tarkov", callback_data="generate_5"),
         InlineKeyboardButton("6️⃣ WoW", callback_data="generate_6")],
        [InlineKeyboardButton("7️⃣ Making $", callback_data="generate_7"),
         InlineKeyboardButton("8️⃣ Top Deals", callback_data="generate_8")],
        [InlineKeyboardButton("9️⃣ New Users", callback_data="generate_9"),
         InlineKeyboardButton("🔟 Top Trader", callback_data="generate_10")],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu")]
    ]

    await query.edit_message_text(
        "🎬 *Select Prompt to Generate*\n\n"
        "1. Valorant Skins\n"
        "2. Roblox Avatar\n"
        "3. League of Legends\n"
        "4. CS2 Knives\n"
        "5. Tarkov Loadouts\n"
        "6. WoW Transmog\n"
        "7. Making Money ⭐\n"
        "8. Top Deals ⭐\n"
        "9. New User Bonus\n"
        "10. Top Trader\n\n"
        "Pick one:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def generate_video(query, context, prompt_id: int):
    """Generate a video"""
    try:
        from playertradehub_auto_poster import PlayerTradeHubSystem

        await query.edit_message_text(
            f"🎬 Generating Prompt #{prompt_id}...\n"
            f"Quality: Balanced\n"
            f"Please wait..."
        )

        async def _generate_and_send():
            try:
                system = PlayerTradeHubSystem()
                system_state["generating"] = True
                video_path = await asyncio.to_thread(system.generate_single_video, prompt_id, "balanced")

                if video_path:
                    system_state["total_generated"] += 1
                    system_state["videos_today"] += 1
                    system_state["last_video"] = datetime.now().strftime("%H:%M:%S")
                    system_state["generating"] = False

                    with open(video_path, 'rb') as video_file:
                        await context.bot.send_video(
                            chat_id=query.message.chat_id,
                            video=video_file,
                            caption=f"✅ Video generated!\n\nPrompt: #{prompt_id}\nSaved: {video_path}"
                        )
                else:
                    await context.bot.send_message(
                        chat_id=query.message.chat_id,
                        text="❌ Generation failed!"
                    )
            except Exception as e:
                await context.bot.send_message(
                    chat_id=query.message.chat_id,
                    text=f"❌ Error: {str(e)}"
                )

        context.application.create_task(_generate_and_send())

    except Exception as e:
        await query.edit_message_text(f"❌ Error: {str(e)}")

async def set_quality_and_generate(query, context, quality: str):
    """Set quality and generate"""
    await query.edit_message_text(f"Quality set to: {quality}\n\nSelect prompt to generate:")

async def show_status(query, context):
    """Show status"""
    status_text = f"""
*📊 System Status*

Status: {system_state['status'].upper()}
Generating: {'🟢 Yes' if system_state['generating'] else '🔴 No'}
Videos Today: {system_state['videos_today']}
Total Generated: {system_state['total_generated']}
Scheduler: {'🟢 Running' if system_state['scheduler_running'] else '🔴 Stopped'}

*Auto-Posting:*
Enabled: {'✅ Yes' if BOT_CONFIG['auto_posting']['enabled'] else '❌ No'}
TikTok: {'✅' if BOT_CONFIG['auto_posting']['tiktok'] else '❌'}
Instagram: {'✅' if BOT_CONFIG['auto_posting']['instagram'] else '❌'}
YouTube: {'✅' if BOT_CONFIG['auto_posting']['youtube'] else '❌'}

Last Video: {system_state['last_video'] or 'Never'}
    """

    keyboard = [
        [InlineKeyboardButton("🔄 Refresh", callback_data="status")],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu")]
    ]

    await query.edit_message_text(
        status_text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def settings_menu(query, context):
    """Settings menu"""
    keyboard = [
        [InlineKeyboardButton(
            f"{'✅' if BOT_CONFIG['auto_posting']['enabled'] else '❌'} Auto-Posting",
            callback_data="toggle_auto_posting"
        )],
        [InlineKeyboardButton(
            f"{'✅' if BOT_CONFIG['auto_posting']['tiktok'] else '❌'} TikTok",
            callback_data="toggle_tiktok"
        )],
        [InlineKeyboardButton(
            f"{'✅' if BOT_CONFIG['auto_posting']['instagram'] else '❌'} Instagram",
            callback_data="toggle_instagram"
        )],
        [InlineKeyboardButton(
            f"{'✅' if BOT_CONFIG['auto_posting']['youtube'] else '❌'} YouTube",
            callback_data="toggle_youtube"
        )],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu")]
    ]

    await query.edit_message_text(
        "⚙️ *Settings*\n\n"
        "Click to toggle:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def scheduler_menu(query, context):
    """Scheduler menu"""
    keyboard = [
        [InlineKeyboardButton(
            "▶️ Start" if not system_state['scheduler_running'] else "⏹️ Stop",
            callback_data="start_scheduler" if not system_state['scheduler_running'] else "stop_scheduler"
        )],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu")]
    ]

    schedule_text = f"""
*🤖 Scheduler*

Status: {'🟢 Running' if system_state['scheduler_running'] else '🔴 Stopped'}
Videos/Day: {BOT_CONFIG['scheduler']['videos_per_day']}
Times: {', '.join(BOT_CONFIG['scheduler']['times'])}

Auto-Posting: {'✅ Enabled' if BOT_CONFIG['auto_posting']['enabled'] else '❌ Disabled'}
    """

    await query.edit_message_text(
        schedule_text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def show_logs(query, context):
    """Show recent logs"""
    try:
        log_file = f"logs/playertradehub_{datetime.now().strftime('%Y%m%d')}.log"

        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                lines = f.readlines()[-10:]  # Last 10 lines

            logs_text = "📋 *Recent Logs*\n\n`" + "".join(lines) + "`"

            if len(logs_text) > 4096:  # Telegram message limit
                logs_text = logs_text[:4090] + "...`"

        else:
            logs_text = "📋 *Logs*\n\nNo logs yet"

    except Exception as e:
        logs_text = f"❌ Error reading logs: {str(e)}"

    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="menu")]]

    await query.edit_message_text(
        logs_text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def show_help(query, context):
    """Show help"""
    help_text = """
*📖 Help*

/start - Main menu
/status - Check status
/help - Show this

*Features:*
✅ Generate videos (all 10 prompts)
✅ Monitor in real-time
✅ Auto-posting to TikTok, Instagram, YouTube
✅ 24/7 scheduler
✅ View logs
✅ Easy button interface

*Tips:*
- Videos save to output_videos/
- Check status regularly
- Enable scheduler for 24/7 generation
    """

    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="menu")]]

    await query.edit_message_text(
        help_text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def show_menu(query, context):
    """Show main menu"""
    keyboard = [
        [
            InlineKeyboardButton("🎬 Generate", callback_data="generate"),
            InlineKeyboardButton("📊 Status", callback_data="status")
        ],
        [
            InlineKeyboardButton("⚙️ Settings", callback_data="settings"),
            InlineKeyboardButton("🤖 Scheduler", callback_data="scheduler")
        ],
        [
            InlineKeyboardButton("📋 Logs", callback_data="logs"),
            InlineKeyboardButton("ℹ️ Help", callback_data="help")
        ]
    ]

    await query.edit_message_text(
        "🎬 *PlayerTradeHub Remote Control*\n\n"
        "Select an option:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

# ═══════════════════════════════════════════════════════════════════════════
# ERROR HANDLER
# ═══════════════════════════════════════════════════════════════════════════

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log errors"""
    logger.error(f"Exception: {context.error}")

# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Start the bot"""
    if TELEGRAM_BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ ERROR: Set TELEGRAM_BOT_TOKEN!")
        print("\nOptions:")
        print("1. Set environment variable: set TELEGRAM_BOT_TOKEN=your_token")
        print("2. Edit telegram_bot.py and replace YOUR_BOT_TOKEN_HERE")
        return

    logger.info("Starting PlayerTradeHub Telegram Bot")
    logger.info(f"Allowed users: {ALLOWED_USERS}")

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("status", status_command))

    # Button handler
    app.add_handler(CallbackQueryHandler(button_callback))

    # Error handler
    app.add_error_handler(error_handler)

    # Start bot
    logger.info("Bot started! Waiting for messages...")
    app.run_polling()

if __name__ == '__main__':
    main()
