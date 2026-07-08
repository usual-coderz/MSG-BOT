from pyrogram import Client, filters
from pyrogram.types import Message
from config import Config
from Nexa.database import db


@Client.on_message(filters.command("stats") & filters.private & filters.user(Config.ADMIN_IDS))
async def stats_handler(client: Client, message: Message):
    total_users = db.users.count_documents({})
    total_posts = db.posts.count_documents({})
    pending = db.posts.count_documents({"status": "pending"})

    text = (
        "── ｓｔａｔｓ ──\n\n"
        f"ｕｓｅｒｓ: {total_users}\n"
        f"ｐｏｓｔｓ: {total_posts}\n"
        f"ｐｅｎｄｉｎｇ: {pending}"
    )
    await message.reply_text(text)


@Client.on_message(filters.command("users") & filters.private & filters.user(Config.ADMIN_IDS))
async def users_handler(client: Client, message: Message):
    count = db.users.count_documents({})
    await message.reply_text(f"── ｕｓｅｒｓ ──\n\nｔｏｔａｌ: {count}")


@Client.on_message(filters.command("broadcast") & filters.private & filters.user(Config.ADMIN_IDS))
async def broadcast_handler(client: Client, message: Message):
    if not message.reply_to_message:
        await message.reply_text("reply to a message to broadcast")
        return

    msg = message.reply_to_message
    users = db.users.find({})
    sent = 0
    failed = 0

    for user in users:
        try:
            await msg.copy(user["_id"])
            sent += 1
        except Exception:
            failed += 1

    await message.reply_text(
        f"── ｂｒｏａｄｃａｓｔ ──\n\n"
        f"ｓｅｎｔ: {sent}\n"
        f"ｆａｉｌｅｄ: {failed}"
    )