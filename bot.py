import os
import asyncio
import logging
from pyrogram import Client, idle

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)


class NexaBot(Client):
    def __init__(self):
        super().__init__(
            name="nexa",
            api_id=Config.API_ID,
            api_hash=Config.API_HASH,
            bot_token=Config.BOT_TOKEN,
            plugins=dict(root="Nexa/plugins"),
        )

    async def start(self):
        await super().start()
        log.info("Bot started.")
        await idle()

    async def stop(self, *args):
        await super().stop()
        log.info("Bot stopped.")


if __name__ == "__main__":
    from config import Config

    try:
        loop = asyncio.get_event_loop()
        bot = NexaBot()
        loop.run_until_complete(bot.start())
    except KeyboardInterrupt:
        log.info("Bot stopped by user.")
    except Exception as e:
        log.error(f"Error: {e}")