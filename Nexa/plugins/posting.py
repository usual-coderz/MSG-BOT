import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ParseMode
from config import Config
from Nexa.database import db
from Nexa.utils.keyboards import post_type_keyboard, back_keyboard
from Nexa.utils.texts import (
    POST_SUCCESS_TEXT, COOLDOWN_TEXT, DAILY_LIMIT_TEXT,
    SEND_MEDIA_TEXT,
)


@Client.on_message(
    (filters.photo | filters.video | filters.document | filters.text)
    & filters.private
    & ~filters.command("start")
)
async def handle_media_post(client: Client, message: Message):
    user_id = message.from_user.id
    user_data = db.get_user(user_id)

    expected_type = user_data.get("awaiting_post_type") if user_data else None
    if not expected_type:
        return

    file_id = None
    post_type = None
    media_group_id = message.media_group_id

    # Handle text posts
    if message.text and expected_type == "text":
        post_type = "text"
    # Handle photo/media posts
    elif message.photo and expected_type == "media":
        file_id = message.photo.file_id
        post_type = "media"
    elif message.video and expected_type == "video":
        file_id = message.video.file_id
        post_type = "video"
    elif message.document and expected_type == "media":
        file_id = message.document.file_id
        post_type = "media"
    else:
        await message.reply_text(
            SEND_MEDIA_TEXT.format(post_type=expected_type),
            reply_markup=back_keyboard(),
        )
        return

    can, reason, wait, today_count = db.can_post(user_id)
    if not can:
        if reason == "cooldown":
            minutes = wait // 60 + 1
            text = COOLDOWN_TEXT.format(
                minutes=minutes, today_count=today_count, max_posts=Config.MAX_POSTS_PER_DAY
            )
            await message.reply_text(text, reply_markup=back_keyboard())
        elif reason in ("daily_limit", "locked"):
            bot = await client.get_me()
            referrals = db.referral_count(user_id)
            text = DAILY_LIMIT_TEXT.format(
                max_posts=Config.MAX_POSTS_PER_DAY,
                bot_username=bot.username,
                user_id=user_id,
                referrals=referrals,
                required=Config.REFERRALS_REQUIRED,
            )
            await message.reply_text(text, reply_markup=back_keyboard())
        return

    # 👇 CAPTION MODIFICATION WITH HTML + BLOCKQUOTE 👇
    user = message.from_user

    # Build user mention using HTML
    if user.username:
        user_mention = f'<a href="https://t.me/{user.username}">@{user.username}</a>'
    else:
        full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
        user_mention = f'<a href="tg://user?id={user.id}">{full_name}</a>'

    # Build footer with blockquote
    footer = (
        f"\n\n<blockquote>"
        f"Username: {user_mention}\n"
        f"Contact: @lRBEH\n"
        f"Channel: @mrkter\n"
        f"Group: @mrktgc"
        f"</blockquote>"
    )

    # For text posts: message.text is the main content, no caption
    if post_type == "text":
        original_caption = message.text or ""
    else:
        original_caption = message.caption or ""

    caption = original_caption + footer
    # 👆 CAPTION MODIFICATION ENDS HERE 👆

    db.add_post(user_id, post_type, file_id, caption, media_group_id)

    try:
        if media_group_id:
            await asyncio.sleep(1)

        # Send based on post type
        if post_type == "text":
            # Text post — send as a normal message
            await client.send_message(
                Config.TARGET_CHANNEL_ID,
                text=caption,
                parse_mode=ParseMode.HTML
            )
        else:
            # Media/video post — copy with caption
            await message.copy(
                Config.TARGET_CHANNEL_ID,
                caption=caption,
                parse_mode=ParseMode.HTML
            )
    except Exception as e:
        await message.reply_text(f"forward error: {e}")

    db.users.update_one(
        {"_id": user_id},
        {"$unset": {"awaiting_post_type": "", "temp_msg_id": ""}},
    )

    today_count = db.get_today_count(user_id)
    text = POST_SUCCESS_TEXT.format(
        today_count=today_count, max_posts=Config.MAX_POSTS_PER_DAY
    )

    if Config.POSTER_SUCCESS:
        await message.reply_photo(
            Config.POSTER_SUCCESS,
            caption=text,
            reply_markup=post_type_keyboard(),
        )
    else:
        await message.reply_text(text, reply_markup=post_type_keyboard())