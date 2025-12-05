import time
from collections import defaultdict
from .logger import get_logger

logger = get_logger("security")

class Security:
    def __init__(self):
        self.user_requests = defaultdict(list)
        self.rate_limit_window = 60
        self.rate_limit_max = 30
        self.banned_users = set()
    
    def check_rate_limit(self, user_id: int) -> tuple:
        if user_id in self.banned_users:
            return False, "Akun Anda dibanned."
        
        current_time = time.time()
        self.user_requests[user_id] = [
            t for t in self.user_requests[user_id]
            if current_time - t < self.rate_limit_window
        ]
        
        if len(self.user_requests[user_id]) >= self.rate_limit_max:
            return False, f"Rate limit tercapai. Coba lagi dalam {self.rate_limit_window} detik."
        
        self.user_requests[user_id].append(current_time)
        return True, ""
    
    def ban_user(self, user_id: int):
        self.banned_users.add(user_id)
        logger.info(f"User {user_id} banned")
    
    def unban_user(self, user_id: int):
        self.banned_users.discard(user_id)
        logger.info(f"User {user_id} unbanned")
    
    def is_banned(self, user_id: int) -> bool:
        return user_id in self.banned_users

security = Security()
