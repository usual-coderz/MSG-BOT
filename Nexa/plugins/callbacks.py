from pyrogram import Client, filters
from pyrogram.types import CallbackQuery
from pyrogram.enums import ParseMode
from config import Config
from Nexa.database import db
from Nexa.utils.helpers import is_user_joined_all
from Nexa.utils.keyboards import force_join_keyboard, post_type_keyboard, back_keyboard
from Nexa.utils.texts import (
    INFO_TEXT, NOT_JOINED_TEXT, SEND_MEDIA_TEXT,
    DAILY_LIMIT_TEXT,
)
from Nexa.plugins.start import send_info


@Client.on_callback_query(filters.regex("^check_join$"))
async def check_join_cb(client: Client, cb: CallbackQuery):
    joined = await is_user_joined_all(client, cb.from_user.id)
    if not joined:
        await cb.answer("not joined all channels", show_alert=True)
        return

    db.mark_force_joined(cb.from_user.id)
    await cb.answer("access granted", show_alert=True)
    await cb.message.delete()

    user_id = cb.from_user.id
    can, reason, wait, today_count = db.can_post(user_id)
    remaining = max(0, Config.MAX_POSTS_PER_DAY - today_count)
    text = INFO_TEXT.format(remaining=remaining, today_count=today_count)

    if Config.POSTER_INFO:
        await cb.message.reply_photo(
            Config.POSTER_INFO, caption=text, reply_markup=post_type_keyboard()
        )
    else:
        await cb.message.reply_text(text, reply_markup=post_type_keyboard())


@Client.on_callback_query(filters.regex("^back_info$"))
async def back_info_cb(client: Client, cb: CallbackQuery):
    await cb.message.delete()
    user_id = cb.from_user.id
    can, reason, wait, today_count = db.can_post(user_id)
    remaining = max(0, Config.MAX_POSTS_PER_DAY - today_count)
    text = INFO_TEXT.format(remaining=remaining, today_count=today_count)

    if Config.POSTER_INFO:
        await cb.message.reply_photo(
            Config.POSTER_INFO, caption=text, reply_markup=post_type_keyboard()
        )
    else:
        await cb.message.reply_text(text, reply_markup=post_type_keyboard())


@Client.on_callback_query(filters.regex("^post_(media|video|text)$"))
async def select_post_type_cb(client: Client, cb: CallbackQuery):
    joined = await is_user_joined_all(client, cb.from_user.id)
    if not joined:
        await cb.answer("access denied", show_alert=True)
        if Config.POSTER_WELCOME:
            await cb.message.reply_photo(
                Config.POSTER_WELCOME,
                caption=NOT_JOINED_TEXT,
                reply_markup=force_join_keyboard(),
            )
        else:
            await cb.message.reply_text(
                NOT_JOINED_TEXT, reply_markup=force_join_keyboard()
            )
        return

    user_id = cb.from_user.id
    can, reason, wait, today_count = db.can_post(user_id)

    if not can:
        if reason == "locked":
            bot_username = (await client.get_me()).username
            referrals = db.referral_count(user_id)
            text = DAILY_LIMIT_TEXT.format(
                max_posts=Config.MAX_POSTS_PER_DAY,
                bot_username=bot_username,
                user_id=user_id,
                referrals=referrals,
                required=Config.REFERRALS_REQUIRED,
            )
            await cb.message.edit_caption(
                caption=text, reply_markup=back_keyboard()
            )
        elif reason == "cooldown":
            minutes = wait // 60 + 1
            await cb.answer(f"wait {minutes} min", show_alert=True)
        else:
            await cb.answer("daily limit reached", show_alert=True)
        return

    # Extract post type from callback data
    post_type = cb.data.split("_")[1]  # "media", "video", or "text"
    await cb.message.delete()

    msg = await cb.message.reply_text(
        SEND_MEDIA_TEXT.format(post_type=post_type.upper()),
        reply_markup=back_keyboard(),
    )

    db.users.update_one(
        {"_id": user_id},
        {"$set": {"awaiting_post_type": post_type, "temp_msg_id": msg.id}},
    )


@Client.on_callback_query(filters.regex("^confirm_post$"))
async def confirm_post_cb(client: Client, cb: CallbackQuery):
    user_id = cb.from_user.id
    user = db.get_user(user_id)

    pending = user.get("pending_post")
    if not pending:
        await cb.answer("No pending post!", show_alert=True)
        return

    try:
        if pending["post_type"] == "text":
            await client.send_message(
                Config.TARGET_CHANNEL_ID,
                pending["caption"],
                parse_mode=ParseMode.HTML
            )
        else:
            await client.send_cached_media(
                Config.TARGET_CHANNEL_ID,
                pending["file_id"],
                caption=pending["caption"],
                parse_mode=ParseMode.HTML
            )

        db.add_post(
            user_id,
            pending["post_type"],
            pending["file_id"],
            pending["caption"],
            pending["media_group_id"]
        )

        db.users.update_one(
            {"_id": user_id},
            {
                "$unset": {
                    "pending_post": "",
                    "awaiting_post_type": "",
                    "temp_msg_id": ""
                }
            }
        )

        await cb.message.edit_text("✅ Your post has been published.")

    except Exception as e:
        await cb.message.edit_text(f"❌ Error:\n{e}")


@Client.on_callback_query(filters.regex("^cancel_post$"))
async def cancel_post_cb(client: Client, cb: CallbackQuery):
    user_id = cb.from_user.id

    db.users.update_one(
        {"_id": user_id},
        {
            "$unset": {
                "pending_post": "",
                "awaiting_post_type": "",
                "temp_msg_id": ""
            }
        }
    )

    await cb.message.edit_text("❌ Post cancelled.")