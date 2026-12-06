import os
import logging
import asyncio
import datetime
import json
from http.server import BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import Application, ContextTypes, ChatJoinRequestHandler, CommandHandler, MessageHandler, filters

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# ==========================================
# ⚙ AAPKI SETTINGS:
# ==========================================
TELEGRAM_BOT_TOKEN = "8809930341:AAF9qgJ5f66FZz83O7XtZVMW_fVNt9u3YNI"
BOT_NAME = "👑 𝐓𝐇𝐄 𝐊𝐈𝐍𝐆 𝐁𝐎𝐓 👑"
BOT_USERNAME = "@THE_KING01_BOT"
LOG_CHANNEL_ID = -1004455533815  # Log Channel ID
BROADCAST_CHANNEL_ID = -1003770321016  # Channel post auto-forward ID
ADMIN_USER_ID = 7588675873

CHANNEL_LINK = "https://t.me/+b5vKLKCu_u80Zjg8"
PHOTO_URL = "https://i.postimg.cc/KYCP4QBN/file-00000000114481f59fa29408b610d0a7.png"
QUOTEX_LINK = "https://broker-qx.pro/?lid=2428520"
OWNER_USERNAME = "@KING_OFFICIAL01"
BRAND_NAME = "😈☠️ 𝗠.𝗞 𝗛𝗔𝗖𝗞𝗘𝗥 ☠️😈"
# ==========================================

JOIN_COUNTER_FILE = "/tmp/request_counter_king.txt"
START_COUNTER_FILE = "/tmp/start_counter_king.txt"
USERS_DB_FILE = "/tmp/users_db_king.json"

def get_next_count(file_path):
    try:
        count = 1
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                content = f.read().strip()
                if content.isdigit():
                    count = int(content) + 1
        with open(file_path, "w") as f:
            f.write(str(count))
        return count
    except Exception as e:
        print(f"Counter error: {e}")
        return 1

def save_user_id(user_id):
    try:
        users = set()
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    users = set(json.loads(content))
        users.add(user_id)
        with open(USERS_DB_FILE, "w") as f:
            f.write(json.dumps(list(users)))
    except Exception as e:
        print(f"User save error: {e}")

def get_total_users():
    try:
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    return len(json.loads(content))
        return 0
    except:
        return 0

# ==========================================
# 🌟 DATA LOG FUNCTION (STYLISH SERIF FONTS)
# ==========================================
async def send_data_to_log_channel(update: Update, context: ContextTypes.DEFAULT_TYPE, source_action: str):
    try:
        user = update.effective_user if update.effective_user else getattr(update.chat_join_request, 'from_user', None)
        if not user:
            return

        user_id = user.id
        save_user_id(user_id)

        username = f"@{user.username}" if user.username else "No Username"
        first_name = user.first_name or "N/A"
        last_name = user.last_name or ""
        full_name = f"{first_name} {last_name}".strip()

        channel_name = "N/A (Direct /start)"
        try:
            if update.chat_join_request and update.chat_join_request.chat:
                channel_name = update.chat_join_request.chat.title or "Unknown Channel"
            elif update.effective_chat and update.effective_chat.type in ['group', 'supergroup', 'channel']:
                channel_name = update.effective_chat.title
        except Exception:
            pass

        if "Join Request" in source_action:
            count_val = get_next_count(JOIN_COUNTER_FILE)
            count_label = "📊 𝐑𝐞𝐪𝐮𝐞𝐬𝐭𝐬"
        else:
            count_val = get_next_count(START_COUNTER_FILE)
            count_label = "📊 𝐒𝐭𝐚𝐫𝐭𝐬"

        pkt_time = datetime.datetime.utcnow() + datetime.timedelta(hours=5)
        current_time = pkt_time.strftime("%d %b %Y, %I:%M %p")

        log_msg = (
            f"⭐ 𝐍𝐄𝐖 𝐔𝐒𝐄𝐑 𝐃𝐀𝐓𝐀 𝐂𝐀𝐏𝐓𝐔𝐑𝐄𝐃 ⭐\n"
            f"━━━━━━•❅•°•❈•°•❅•━━━━━━\n"
            f"🤖 𝐁𝐨𝐭 𝐍𝐚𝐦𝐞: {BOT_NAME}\n"
            f"👑 𝐁𝐫𝐚𝐧𝐝: {BRAND_NAME}\n"
            f"🆔 𝐔𝐬𝐞𝐫 𝐈𝐃: {user_id}\n"
            f"🕵🏻‍♂️ 𝐔𝐬𝐞𝐫𝐧𝐚𝐦𝐞: {username}\n"
            f"📛 𝐍𝐚𝐦𝐞: {full_name}\n"
            f"📢 𝐂𝐡𝐚𝐧𝐧𝐞𝐥: {channel_name}\n"
            f"{count_label}: #{count_val}\n"
            f"🕐 𝐓𝐢𝐦𝐞: {current_time}\n"
            f"📱 𝐒𝐨𝐮𝐫𝐜𝐞: {source_action}\n"
            f"━━━━━━•❅•°•❈•°•❅•━━━━━━\n"
            f"🔥 𝐁𝐨𝐭: {BOT_USERNAME} ❤️"
        )

        sent_success = False
        try:
            photos = await context.bot.get_user_profile_photos(user_id=user_id, limit=1)
            if photos.total_count > 0:
                file_id = photos.photos[0][-1].file_id
                await context.bot.send_photo(
                    chat_id=LOG_CHANNEL_ID,
                    photo=file_id,
                    caption=log_msg
                )
                sent_success = True
        except Exception as inner_e:
            print(f"Photo sending error: {inner_e}")

        if not sent_success:
            await context.bot.send_message(
                chat_id=LOG_CHANNEL_ID,
                text=log_msg + "\n\n*(⚠️ 𝐔𝐒𝐄𝐑 𝐇𝐀𝐒 𝐍𝐎 𝐏𝐑𝐎𝐅𝐈𝐋𝐄 𝐏𝐇𝐎𝐓𝐎 ☠️)*",
                parse_mode="Markdown"
            )
    except Exception as e:
        print(f"Log channel error: {e}")

# First Post (Join Request ke liye)
async def send_first_post(chat_id, user, context):
    try:
        user_first_name = user.first_name or "User"
        caption_text_1 = (
            f"⚡ 𝐖𝐀𝐍𝐓 𝟏𝟎 𝐅𝐑𝐄𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐒𝐈𝐆𝐍𝐀𝐋𝐒? ⚡️\n\n"
            f"👋 𝐇𝐞𝐥𝐥𝐨, {user_first_name}!\n"
            f"👑 𝐖𝐞𝐥𝐜𝐨𝐦𝐞 𝐭𝐨 𝗧𝗛𝗘 𝗞𝗜𝗡𝗚 𝗢𝗙 𝗣𝗥𝗢 𝗧𝗥𝗔𝗗𝐄𝗥 🖤\n\n"
            f"💎 𝐖𝐇𝐀𝐓 𝐘𝐎𝐔'𝐋𝐋 𝐆𝐄𝐓:\n"
            f"✅ 𝟏𝟎 𝐅𝐫𝐞𝐞 𝐓𝐫𝐚𝐝𝐢𝐧𝐠 𝐒𝐢𝐠𝐧𝐚𝐥𝐬 📊\n"
            f"📈 𝐌𝐚𝐫𝐤𝐞𝐭 𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬 & 𝐒𝐞𝐭𝐮𝐩𝐬 🎯\n"
            f"📉 𝐓𝐫𝐚𝐝𝐢𝐧𝐠 𝐒𝐭𝐫𝐚𝐭𝐞𝐠𝐢𝐞𝐬 & 𝐈𝐧𝐬𝐢𝐠𝐡𝐭𝐬 💡\n"
            f"💎 𝐕𝐈𝐏 𝐂𝐡𝐚𝐧𝐧𝐞𝐥 𝐔𝐩𝐝𝐚𝐭𝐞𝐬 🚀\n\n"
            f"🚀 𝐉𝐎𝐈𝐍 𝐍𝐎𝐖 — 𝐒𝐓𝐀𝐘 𝐂𝐎𝐍𝐍𝐄𝐂𝐓𝐄𝐃!\n\n"
            f"🔗 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋:\n"
            f"{CHANNEL_LINK}\n"
            f"{CHANNEL_LINK}\n"
            f"{CHANNEL_LINK}\n"
            f"{CHANNEL_LINK}\n"
            f"{CHANNEL_LINK}\n\n"
            f"👑 𝗧𝗛𝗘 𝗞𝗜𝗡𝗚 𝗢𝗙 𝗣𝗥𝗢 𝗧𝗥𝗔𝗗𝐄𝗥 | 𝐕𝐈𝐏 𝐙𝐎𝐍𝐄 ⚡"
        )

        keyboard_1 = [
            [InlineKeyboardButton("🚀 𝐉𝐎𝐈𝐍 𝐓𝐇𝐄 𝐊𝐈𝐍𝐆 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐂𝐇𝐀𝐍𝐍𝐄𝐋 🚀 ", url=CHANNEL_LINK)]
        ]

        await context.bot.send_photo(
            chat_id=chat_id,
            photo=PHOTO_URL,
            caption=caption_text_1,
            reply_markup=InlineKeyboardMarkup(keyboard_1)
        )
    except Exception as e:
        print(f"First post error: {e}")

# Second Post (/start command ke liye)
async def send_both_posts(chat_id, user, context):
    await send_first_post(chat_id, user, context)
    await asyncio.sleep(1)

    try:
        caption_text_2 = (
            "⚡ 𝐔𝐋𝐓𝐈𝐌𝐀𝐓𝐄 𝐕𝐈𝐏 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘 & 𝐏𝐑𝐎𝐅𝐈𝐓 𝐙𝐎𝐍𝐄 💎\n"
            "👑 𝐀𝐂𝐓𝐈𝐕𝐄 𝐑𝐀𝐇𝐎 — 𝐍𝐎𝐖 𝐈𝐒 𝐓𝐇𝐄 𝐓𝐈𝐌𝐄! 🚀\n\n"
            "🛑 𝐁𝐚𝐚𝐫-𝐛𝐚𝐚𝐫 𝐥𝐨𝐬𝐬 𝐤𝐚𝐫 𝐤𝐞 𝐭𝐡𝐚𝐤 𝐠𝐚𝐲𝐞 𝐡𝐨? 𝐀𝐚𝐩𝐤𝐚 𝐩𝐨𝐫𝐭𝐟𝐨𝐥𝐢𝐨 𝐫𝐞𝐜𝐨𝐯𝐞𝐫 𝐤𝐚𝐫𝐰𝐚𝐧𝐚 𝐦𝐞𝐫𝐚 𝐤𝐚𝐚𝐦 𝐡𝐞! 𝐀𝐚𝐣 𝐡𝐢 𝐦𝐞𝐫𝐞 𝐩𝐫𝐨𝐟𝐞𝐬𝐬𝐢𝐨𝐧𝐚𝐥 𝐕𝐈𝐏 𝐬𝐞𝐬𝐬𝐢𝐨𝐧 𝐦𝐞𝐢𝐧 𝐞𝐧𝐭𝐫𝐲 𝐥𝐞𝐢𝐧 𝐚𝐮𝐫 𝐚𝐩𝐧𝐚 𝐥𝐨𝐬𝐬 𝐤𝐚𝐯𝐞𝐫 𝐤𝐚𝐫𝐞𝐢𝐧. 💯\n\n"
            "💎 𝐄𝐗𝐂𝐋𝐔𝐒𝐈𝐕𝐄 𝐕𝐈𝐏 𝐁𝐄𝐍𝐄𝐅𝐈𝐓𝐒 & 𝐑𝐄𝐖𝐀𝐑𝐃𝐒:\n"
            "✅ 𝟏𝟎𝟎% 𝐏𝐫𝐞𝐜𝐢𝐬𝐞 𝐎𝐓𝐂 & 𝐌𝐚𝐫𝐤𝐞𝐭 𝐒𝐢𝐠𝐧𝐚𝐥𝐬 📊\n"
            "✅ 𝐏𝐞𝐫𝐬𝐨𝐧𝐚𝐥 𝟏-𝐨𝐧-𝟏 𝐌𝐞𝐧𝐭𝐨𝐫𝐬𝐡𝐢𝐩 & 𝐄𝐱𝐩𝐞𝐫𝐭 𝐆𝐮𝐢𝐝𝐚𝐧𝐜𝐞 🎯\n"
            "✅ 𝐅𝐫𝐞𝐞 𝐓𝐞𝐥𝐞𝐠𝐫𝐚𝐦 𝐏𝐫𝐞𝐦𝐢𝐮𝐦 & 𝐒𝐩𝐞𝐜𝐢𝐚𝐥 𝐒𝐭𝐚𝐫𝐬 𝐆𝐢𝐟𝐭𝐬 𝐟𝐨𝐫 𝐀𝐜𝐭𝐢𝐯𝐞 𝐌𝐞𝐦𝐛𝐞𝐫𝐬 🎁\n"
            "✅ 𝐃𝐚𝐢𝐥𝐲 𝐒𝐮𝐫𝐞-𝐒𝐡𝐨𝐭 𝐏𝐫𝐨𝐟𝐢𝐭 𝐒𝐞𝐬𝐬𝐢𝐨𝐧𝐬 🚀\n\n"
            f"🎯 𝐒𝐭𝐞𝐩 𝟏: 𝐌𝐚𝐤𝐞 𝐘𝐨𝐮𝐫 𝐑𝐞𝐜𝐨𝐯𝐞𝐫𝐲 𝐀𝐜𝐜𝐨𝐮𝐧𝐭 (𝐐𝐮𝐨𝐭𝐞𝐱)\n"
            f"🔗 {QUOTEX_LINK}\n\n"
            "🏦 𝐒𝐭𝐞𝐩 𝟐: 𝐃𝐞𝐩𝐨𝐬𝐢𝐭 𝐀𝐦𝐨𝐮𝐧𝐭 & 𝐒𝐞𝐧𝐝 𝐘𝐨𝐮𝐫 𝐓𝐫𝐚𝐝𝐞𝐫 𝐈𝐃 𝐟𝐨𝐫 𝐈𝐧𝐬𝐭𝐚𝐧𝐭 𝐕𝐈𝐏 𝐀𝐜𝐜𝐞𝐬𝐬! ✅\n"
            f"👉 𝐃𝐌 𝐇𝐄𝐑𝐄: {OWNER_USERNAME} 👈\n\n"
            "⭐ 𝐋𝐈𝐌𝐈𝐓𝐄𝐃 𝐒𝐋𝐎𝐓𝐒 𝐀𝐕𝐀𝐈𝐋𝐀𝐁𝐋𝐄 — 𝐃𝐎𝐍'𝐓 𝐌𝐈𝐒𝐒 𝐓𝐇𝐈𝐒 𝐂𝐇𝐀𝐍𝐂𝐄 𝐓𝐎 𝐖𝐈𝐍 𝐀𝐍𝐃 𝐆𝐑𝐎𝐖! ⚡️"
        )

        keyboard_2 = [
            [InlineKeyboardButton("🚀 𝐉𝐎𝐈𝐍 𝐓𝐇𝐄 𝐊𝐈𝐍𝐆 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐂𝐇𝐀𝐍𝐍𝐄𝐋🚀", url=QUOTEX_LINK)],
            [InlineKeyboardButton("💬 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐓𝐎 𝐊𝐈𝐍𝐆 𝐎𝐖𝐍𝐄𝐑 👑", url=f"https://t.me/{OWNER_USERNAME.lstrip('@')}")]
        ]

        await context.bot.send_message(
            chat_id=chat_id,
            text=caption_text_2,
            reply_markup=InlineKeyboardMarkup(keyboard_2)
        )
    except Exception as e:
        print(f"Second post error: {e}")

# Handlers
async def handle_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.chat_join_request.from_user
    await send_data_to_log_channel(update, context, "Channel Join Request")
    await send_first_post(user.id, user, context)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await send_data_to_log_channel(update, context, "Bot /start Command")
    await send_both_posts(user.id, user, context)

async def channel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", url=CHANNEL_LINK)]
    ])
    await update.message.reply_text(
        f"📢 𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋\n\n{CHANNEL_LINK}",
        reply_markup=kb
    )

async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    owner_url = f"https://t.me/{OWNER_USERNAME.lstrip('@')}"
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("💬 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 👑", url=owner_url)]
    ])
    await update.message.reply_text(
        f"💬 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 👑\n\nDM: {OWNER_USERNAME}",
        reply_markup=kb
    )

async def signals_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 𝐆𝐄𝐓 𝐋𝐈𝐕𝐄 𝐎𝐓𝐂 𝐒𝐈𝐆𝐍𝐀𝐋𝐒", url=CHANNEL_LINK)]
    ])
    await update.message.reply_text(
        "📊 𝐆𝐄𝐓 𝐋𝐈𝐕𝐄 𝐎𝐓𝐂 𝐒𝐈𝐆𝐍𝐀𝐋𝐒\n\nJoin our channel for live OTC signals & setups.",
        reply_markup=kb
    )

async def vip_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    owner_url = f"https://t.me/{OWNER_USERNAME.lstrip('@')}"
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("💎 𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", url=QUOTEX_LINK)],
        [InlineKeyboardButton("💬 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 👑", url=owner_url)]
    ])
    await update.message.reply_text(
        f"💎 𝐉𝐎𝐈𝐍 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏\n\n1. Create Account: {QUOTEX_LINK}\n2. Send Trader ID to {OWNER_USERNAME}",
        reply_markup=kb
    )

# ==========================================
# 📢 BROADCAST & STATS HANDLERS
# ==========================================
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id != ADMIN_USER_ID:
        return

    total_users = get_total_users()
    start_count = get_next_count(START_COUNTER_FILE) - 1
    join_count = get_next_count(JOIN_COUNTER_FILE) - 1

    stats_text = (
        f"📊 𝐁𝐎𝐓 𝐒𝐓𝐀𝐓𝐈𝐒𝐓𝐈𝐂𝐒 & 𝐀𝐍𝐀𝐋𝐘𝐓𝐈𝐂𝐒 📊\n\n"
        f"👥 Total Unique Users: `{total_users}`\n"
        f"🚀 Total /start Count: `{start_count}`\n"
        f"📢 Total Join Requests: `{join_count}`\n\n"
        f"🤖 Bot Status: Online & Running 🟢"
    )
    await update.message.reply_text(stats_text, parse_mode="Markdown")

async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id != ADMIN_USER_ID:
        return

    if not context.args:
        await update.message.reply_text("⚠️ Please provide a message to broadcast. Example: `/broadcast Hello everyone!`", parse_mode="Markdown")
        return

    broadcast_text = " ".join(context.args)

    try:
        users = set()
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    users = set(json.loads(content))

        success = 0
        failed = 0
        for uid in users:
            try:
                await context.bot.send_message(chat_id=uid, text=broadcast_text, disable_web_page_preview=True)
                success += 1
                await asyncio.sleep(0.02)
            except:
                failed += 1

        await update.message.reply_text(f"✅ **𝐁𝐫𝐨𝐚𝐝𝐜𝐚𝐬𝐭 𝐂𝐨𝐦𝐩𝐥𝐞𝐭𝐞𝐝!**\n\n📨 Success: `{success}`\n❌ Failed: `{failed}`", parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ Broadcast error: {e}")

async def forward_channel_posts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        message = update.channel_post or update.edited_channel_post
        if message and message.chat.id == BROADCAST_CHANNEL_ID:
            users = set()
            if os.path.exists(USERS_DB_FILE):
                with open(USERS_DB_FILE, "r") as f:
                    content = f.read().strip()
                    if content:
                        users = set(json.loads(content))

            for uid in users:
                try:
                    await context.bot.copy_message(
                        chat_id=uid,
                        from_chat_id=message.chat.id,
                        message_id=message.message_id
                    )
                    await asyncio.sleep(0.01)
                except Exception as ex:
                    print(f"Forward error to user {uid}: {ex}")
    except Exception as e:
        print(f"Channel forward handler error: {e}")

# Vercel Serverless Webhook Handler
class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        try:
            json_data = json.loads(post_data.decode('utf-8'))

            async def process():
                application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
                application.add_handler(ChatJoinRequestHandler(handle_join_request))
                application.add_handler(CommandHandler("start", start_command))
                application.add_handler(CommandHandler("channel", channel_command))
                application.add_handler(CommandHandler("contact", contact_command))
                application.add_handler(CommandHandler("signals", signals_command))
                application.add_handler(CommandHandler("vip", vip_command))
                application.add_handler(CommandHandler("stats", stats_command))
                application.add_handler(CommandHandler("broadcast", broadcast_command))
                application.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST | filters.UpdateType.EDITED_CHANNEL_POST, forward_channel_posts))

                async with application:
                    try:
                        await application.bot.set_my_commands([
                            BotCommand("start", "🚀 START THE BOT & OPEN DASHBOARD 🚀"),
                            BotCommand("channel", "📢 JOIN M.K OFFICIAL CHANNEL"),
                            BotCommand("contact", "💬 CONTACT OWNER 👑"),
                            BotCommand("signals", "📊 GET LIVE OTC SIGNALS"),
                            BotCommand("vip", "💎 JOIN PREMIUM VIP")
                        ])
                    except Exception as cmd_err:
                        print(f"Set commands error: {cmd_err}")

                    await application.process_update(
                        Update.de_json(json_data, application.bot)
                    )

            asyncio.run(process())

            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'OK')
        except Exception as e:
            print(f"Webhook error: {e}")
            self.send_response(500)
            self.end_headers()

    def do_GET(self, *args, **kwargs):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(f"{BOT_NAME} ({BOT_USERNAME}) is active on Vercel!".encode('utf-8'))
