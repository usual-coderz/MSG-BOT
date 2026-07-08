from pyrogram import Client
from pyrogram.enums import ChatMemberStatus
from pyrogram.errors import UserNotParticipant
from config import Config


async def is_user_joined_all(client: Client, user_id: int) -> bool:
    for chat_id in Config.FORCE_SUB_IDS:
        try:
            member = await client.get_chat_member(chat_id, user_id)
            if member.status in (
                ChatMemberStatus.LEFT,
                ChatMemberStatus.BANNED,
                ChatMemberStatus.RESTRICTED,
            ):
                return False
        except UserNotParticipant:
            return False
        except Exception:
            continue
    return True