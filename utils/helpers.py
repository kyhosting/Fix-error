from datetime import datetime, timedelta
import re
import config

class Helpers:
    @staticmethod
    def format_datetime(dt: datetime = None) -> str:
        if dt is None:
            dt = datetime.now()
        return dt.strftime("%d/%m/%Y %H:%M:%S")
    
    @staticmethod
    def format_date(dt: datetime = None) -> str:
        if dt is None:
            dt = datetime.now()
        return dt.strftime("%d/%m/%Y")
    
    @staticmethod
    def parse_datetime(dt_str: str) -> datetime:
        try:
            return datetime.fromisoformat(dt_str)
        except:
            return None
    
    @staticmethod
    def format_role(role: str) -> str:
        roles = {
            "user": "👤 User",
            "vip": "⭐ VIP",
            "vvip": "💎 VVIP",
            "owner": "👑 Owner"
        }
        return roles.get(role, "👤 User")
    
    @staticmethod
    def format_status(user: dict) -> str:
        role = user.get('role', 'user')
        expired_at = user.get('expired_at')
        
        role_display = Helpers.format_role(role)
        
        if role in ['vip', 'vvip'] and expired_at:
            exp_dt = Helpers.parse_datetime(expired_at)
            if exp_dt:
                remaining = exp_dt - datetime.now()
                if remaining.days > 0:
                    return f"{role_display} ({remaining.days} hari lagi)"
                elif remaining.total_seconds() > 0:
                    hours = int(remaining.total_seconds() // 3600)
                    return f"{role_display} ({hours} jam lagi)"
                else:
                    return "👤 User (Expired)"
        
        return role_display
    
    @staticmethod
    def check_access(user: dict, required_role: str) -> bool:
        required_lower = required_role.lower()
        
        if required_lower == 'free':
            return True
        
        if not user:
            return False
        
        user_role = user.get('role', 'user')
        user_id = user.get('telegram_id', 0)
        
        if user_id and config.is_owner(user_id):
            return True
        
        if user_role == 'owner':
            return True
        
        role_levels = {
            'user': 0,
            'vip': 1,
            'vvip': 2,
            'owner': 3
        }
        
        user_level = role_levels.get(user_role, 0)
        required_level = role_levels.get(required_lower, 0)
        
        if user_level < required_level:
            return False
        
        if user_role in ['vip', 'vvip']:
            expired_at = user.get('expired_at')
            if expired_at:
                exp_dt = Helpers.parse_datetime(expired_at)
                if exp_dt and exp_dt < datetime.now():
                    return False
        
        return True
    
    @staticmethod
    def check_daily_limit(user: dict) -> tuple:
        daily_used = user.get('daily_used', 0)
        daily_limit = user.get('daily_limit', 10)
        
        if daily_used >= daily_limit:
            return False, f"Limit harian tercapai ({daily_used}/{daily_limit})"
        
        return True, f"Sisa limit: {daily_limit - daily_used}/{daily_limit}"
    
    @staticmethod
    def extract_phone_numbers(text: str) -> list:
        patterns = [
            r'\+\d{10,15}',
            r'0\d{9,13}',
            r'\d{10,15}'
        ]
        
        numbers = []
        for pattern in patterns:
            found = re.findall(pattern, text)
            numbers.extend(found)
        
        return list(set(numbers))
    
    @staticmethod
    def remove_emojis(text: str) -> str:
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"
            "\U0001F300-\U0001F5FF"
            "\U0001F680-\U0001F6FF"
            "\U0001F1E0-\U0001F1FF"
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "]+", flags=re.UNICODE
        )
        return emoji_pattern.sub(r'', text)
    
    @staticmethod
    def generate_code(length: int = 8) -> str:
        import random
        import string
        chars = string.ascii_uppercase + string.digits
        return ''.join(random.choice(chars) for _ in range(length))

helpers = Helpers()
