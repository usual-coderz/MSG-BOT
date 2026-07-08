from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import Config


def force_join_keyboard():
    buttons = []
    for i, link in enumerate(Config.FORCE_SUB_LINKS, 1):
        buttons.append([InlineKeyboardButton(f"j o i n  {i}", url=link)])
    buttons.append([InlineKeyboardButton("i  j o i n e d", callback_data="check_join")])
    return InlineKeyboardMarkup(buttons)


def post_type_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("m e d i a  w i t h  t e x t", callback_data="post_media")],
        [InlineKeyboardButton("v i d e o  w i t h  t e x t", callback_data="post_video")],
    ])


def back_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("b a c k", callback_data="back_info")]
    ])