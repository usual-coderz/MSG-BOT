from datetime import datetime, timezone
from pymongo import MongoClient
from config import Config


class Database:
    def __init__(self):
        self.client = MongoClient(Config.MONGO_URI)
        self.db = self.client[Config.DB_NAME]
        self.users = self.db["users"]
        self.posts = self.db["posts"]
        self.referrals = self.db["referrals"]

    # ---------- User ----------

    def add_user(self, user_id, username=None, full_name=None):
        self.users.update_one(
            {"_id": user_id},
            {
                "$set": {
                    "username": username,
                    "full_name": full_name,
                    "last_active": datetime.now(timezone.utc),
                }
            },
            upsert=True,
        )

    def get_user(self, user_id):
        return self.users.find_one({"_id": user_id})

    def has_passed_force_join(self, user_id):
        user = self.get_user(user_id)
        return user.get("force_joined", False) if user else False

    def mark_force_joined(self, user_id):
        self.users.update_one(
            {"_id": user_id}, {"$set": {"force_joined": True}}
        )

    # ---------- Post Limits ----------

    def can_post(self, user_id):
        now = datetime.now(timezone.utc)
        user = self.get_user(user_id)

        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_count = self.posts.count_documents(
            {"user_id": user_id, "created_at": {"$gte": today_start}}
        )

        if user and user.get("posting_locked"):
            return False, "locked", 0, today_count

        if today_count >= Config.MAX_POSTS_PER_DAY:
            return False, "daily_limit", 0, today_count

        last = self.posts.find_one(
            {"user_id": user_id}, sort=[("created_at", -1)]
        )
        if last:
            last_time = last["created_at"]
            # Ensure both are offset-aware
            if last_time.tzinfo is None:
                last_time = last_time.replace(tzinfo=timezone.utc)
            elapsed = (now - last_time).total_seconds()
            if elapsed < Config.COOLDOWN_SECONDS:
                wait = int(Config.COOLDOWN_SECONDS - elapsed)
                return False, "cooldown", wait, today_count

        return True, None, 0, today_count

    def add_post(self, user_id, post_type, file_id, caption, media_group_id=None):
        now = datetime.now(timezone.utc)
        doc = {
            "user_id": user_id,
            "type": post_type,
            "file_id": file_id,
            "caption": caption or "",
            "media_group_id": media_group_id,
            "created_at": now,
            "status": "pending",
        }
        self.posts.insert_one(doc)

        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        count = self.posts.count_documents(
            {"user_id": user_id, "created_at": {"$gte": today_start}}
        )
        if count >= Config.MAX_POSTS_PER_DAY:
            self.users.update_one(
                {"_id": user_id}, {"$set": {"posting_locked": True}}
            )

    def get_today_count(self, user_id):
        start = datetime.now(timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        return self.posts.count_documents(
            {"user_id": user_id, "created_at": {"$gte": start}}
        )

    # ---------- Referrals ----------

    def add_referral(self, referrer_id, referred_id):
        self.referrals.update_one(
            {"referrer_id": referrer_id, "referred_id": referred_id},
            {"$setOnInsert": {"created_at": datetime.now(timezone.utc)}},
            upsert=True,
        )

    def referral_count(self, user_id):
        return self.referrals.count_documents({"referrer_id": user_id})

    def unlock_posting(self, user_id):
        if self.referral_count(user_id) >= Config.REFERRALS_REQUIRED:
            self.users.update_one(
                {"_id": user_id}, {"$set": {"posting_locked": False}}
            )
            self.referrals.delete_many({"referrer_id": user_id})
            return True
        return False


db = Database()