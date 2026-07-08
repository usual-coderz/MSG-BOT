from pyrogram import Client, filters
from pyrogram.types import Message
from config import Config
from Nexa.database import db
from Nexa.utils.helpers import is_user_joined_all
from Nexa.utils.keyboards import force_join_keyboard, post_type_keyboard
from Nexa.utils.texts import WELCOME_TEXT, INFO_TEXT, NOT_JOINED_TEXT


@Client.on_message(filters.command("start") & filters.private)
async def start_handler(client: Client, message: Message):
    user = message.from_user
    db.add_user(user.id, user.username, user.first_name)

    if len(message.command) > 1:
        ref = message.command[1]
        if ref.startswith("ref_"):
            try:
                rid = int(ref.split("_")[1])
                if rid != user.id:
                    if not db.referrals.find_one({"referred_id": user.id}):
                        db.add_referral(rid, user.id)
                        db.unlock_posting(rid)
            except (ValueError, IndexError):
                pass

    joined = await is_user_joined_all(client, user.id)
    if not joined:
        if Config.POSTER_WELCOME:
            await message.reply_photo(
                Config.POSTER_WELCOME,
                caption=WELCOME_TEXT,
                reply_markup=force_join_keyboard(),
            )
        else:
            await message.reply_text(WELCOME_TEXT, reply_markup=force_join_keyboard())
        return

    db.mark_force_joined(user.id)
    await send_info(client, message)


async def send_info(client: Client, msg: Message):
    user_id = msg.from_user.id
    can, reason, wait, today_count = db.can_post(user_id)
    remaining = max(0, Config.MAX_POSTS_PER_DAY - today_count)
    text = INFO_TEXT.format(remaining=remaining, today_count=today_count)

    if Config.POSTER_INFO:
        await msg.reply_photo(
            Config.POSTER_INFO,
            caption=text,
            reply_markup=post_type_keyboard(),
        )
    else:
        await msg.reply_text(text, reply_markup=post_type_keyboard())