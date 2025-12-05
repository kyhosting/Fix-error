from datetime import datetime, timedelta
import re
import random
import string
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
            "user": "👤 Reguler",
            "reguler": "👤 Reguler",
            "vip": "⭐ VIP",
            "vvip": "💎 VVIP",
            "premium": "💎 PREMIUM",
            "owner": "👑 OWNER"
        }
        return roles.get(role.lower() if role else "user", "👤 Reguler")
    
    @staticmethod
    def format_remaining_time(expired_at) -> str:
        if expired_at is None:
            return "—"
        
        if isinstance(expired_at, str):
            expired_at = Helpers.parse_datetime(expired_at)
            if expired_at is None:
                return "—"
        
        now = datetime.now()
        if expired_at < now:
            return "Expired"
        
        diff = expired_at - now
        days = diff.days
        hours, remainder = divmod(diff.seconds, 3600)
        minutes, _ = divmod(remainder, 60)
        
        if days > 0:
            return f"{days} hari {hours} jam"
        elif hours > 0:
            return f"{hours} jam {minutes} menit"
        else:
            return f"{minutes} menit"
    
    @staticmethod
    def get_user_display_name(first_name: str = "", last_name: str = "", username: str = "") -> str:
        if first_name and last_name:
            return f"{first_name} {last_name}"
        elif first_name:
            return first_name
        elif username:
            return f"@{username}"
        else:
            return "User"
    
    @staticmethod
    def format_status(user: dict) -> str:
        role = user.get('role', 'user')
        expired_at = user.get('expired_at')
        
        role_display = Helpers.format_role(role)
        
        if role in ['vip', 'vvip'] and expired_at:
            remaining = Helpers.format_remaining_time(expired_at)
            if remaining != "—" and remaining != "Expired":
                return f"{role_display} ({remaining})"
            elif remaining == "Expired":
                return "👤 Reguler (Expired)"
        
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
            'reguler': 0,
            'vip': 1,
            'vvip': 2,
            'premium': 2,
            'owner': 3
        }
        
        user_level = role_levels.get(user_role.lower() if user_role else 'user', 0)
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
        if not user:
            return False, "User tidak ditemukan"
        
        daily_used = user.get('daily_used', 0)
        daily_limit = user.get('daily_limit', config.FREE_DAILY_LIMIT)
        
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
    def generate_code(length: int = 12) -> str:
        chars = string.ascii_uppercase + string.digits
        return ''.join(random.choice(chars) for _ in range(length))
    
    @staticmethod
    def validate_phone_number(number: str) -> bool:
        number = number.strip()
        if number.startswith('+') or number.startswith('0'):
            return True
        return False
    
    @staticmethod
    def parse_duration_text(text: str) -> tuple:
        text = text.lower().strip()
        
        days = 0
        hours = 0
        minutes = 0
        
        day_match = re.search(r'(\d+)\s*(hari|day|d)', text)
        month_match = re.search(r'(\d+)\s*(bulan|month|m)', text)
        year_match = re.search(r'(\d+)\s*(tahun|year|y)', text)
        hour_match = re.search(r'(\d+)\s*(jam|hour|h)', text)
        minute_match = re.search(r'(\d+)\s*(menit|minute|min)', text)
        
        if day_match:
            days += int(day_match.group(1))
        if month_match:
            days += int(month_match.group(1)) * 30
        if year_match:
            days += int(year_match.group(1)) * 365
        if hour_match:
            hours = int(hour_match.group(1))
        if minute_match:
            minutes = int(minute_match.group(1))
        
        if days == 0 and hours == 0 and minutes == 0:
            return None, None, None
        
        return days, hours, minutes
    
    @staticmethod
    def format_duration_readable(days: int, hours: int = 0, minutes: int = 0) -> str:
        parts = []
        
        if days >= 365:
            years = days // 365
            remaining_days = days % 365
            parts.append(f"{years} tahun")
            if remaining_days > 0:
                parts.append(f"{remaining_days} hari")
        elif days >= 30:
            months = days // 30
            remaining_days = days % 30
            parts.append(f"{months} bulan")
            if remaining_days > 0:
                parts.append(f"{remaining_days} hari")
        elif days > 0:
            parts.append(f"{days} hari")
        
        if hours > 0:
            parts.append(f"{hours} jam")
        if minutes > 0:
            parts.append(f"{minutes} menit")
        
        return " ".join(parts) if parts else "0 hari"

helpers = Helpers()
