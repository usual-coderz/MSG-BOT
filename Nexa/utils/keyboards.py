from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import Config


def force_join_keyboard():
    buttons = []
    for i, link in enumerate(Config.FORCE_SUB_LINKS, 1):
        buttons.append([InlineKeyboardButton(f"Join {i}", url=link)])
    buttons.append([InlineKeyboardButton("I Joined", callback_data="check_join")])
    return InlineKeyboardMarkup(buttons)


def post_type_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Media With Text", callback_data="post_media")],
        [InlineKeyboardButton("Video With Text", callback_data="post_video")],
        [InlineKeyboardButton("Text Only", callback_data="post_text")],
    ])


def back_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Back", callback_data="back_info")]
    ])


# NEW
def confirm_post_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Yes", callback_data="confirm_post"),
            InlineKeyboardButton("❌ No", callback_data="cancel_post")
        ]
    ])