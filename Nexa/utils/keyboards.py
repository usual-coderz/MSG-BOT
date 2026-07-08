from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import Config


def force_join_keyboard():
    buttons = []
    for i, link in enumerate(Config.FORCE_SUB_LINKS, 1):
        buttons.append([InlineKeyboardButton(f"𝗃𝗈𝗂𝗇  {i}", url=link)])
    buttons.append([InlineKeyboardButton("𝗂  𝗃𝗈𝗂𝗇𝖾𝖽", callback_data="check_join")])
    return InlineKeyboardMarkup(buttons)


def post_type_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("𝗆𝖾𝖽𝗂𝖺 𝗐𝗂𝗍𝗁 𝗍𝖾𝗑𝗍", callback_data="post_media")],
        [InlineKeyboardButton("𝗏𝗂𝖽𝖾𝗈 𝗐𝗂𝗍𝗁 𝗍𝖾𝗑𝗍", callback_data="post_video")],
    ])


def back_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("𝖻𝖺𝖼𝗄", callback_data="back_info")]
    ])