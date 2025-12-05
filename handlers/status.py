from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ParseMode
from datetime import datetime
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.helpers import helpers

class StatusHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 STATUS 🜲$") & filters.private)
        async def status_command(client: Client, message: Message):
            await self.handle_status(client, message)
        
        @self.app.on_message(filters.regex("^🜲 Profil 🜲$") & filters.private)
        async def profile_command(client: Client, message: Message):
            await self.handle_status(client, message)
    
    async def handle_status(self, client: Client, message: Message):
        user_id = message.from_user.id
        username = message.from_user.username or ""
        first_name = message.from_user.first_name or ""
        last_name = message.from_user.last_name or ""
        
        db = await get_db()
        user = await db.get_user(user_id)
        
        display_name = helpers.get_user_display_name(first_name, last_name, username)
        
        role = "Reguler"
        expired_at = "—"
        limit_remaining = config.FREE_DAILY_LIMIT
        total_requests = 0
        verification_status = "Belum Terverifikasi"
        joined_at = "N/A"
        
        if config.is_owner(user_id):
            role = "OWNER"
            limit_remaining = "∞"
            verification_status = "BYPASS (Owner)"
        elif user:
            user_role = user.get('role', 'user')
            total_requests = user.get('total_requests', 0)
            daily_limit = user.get('daily_limit', config.FREE_DAILY_LIMIT)
            daily_used = user.get('daily_used', 0)
            limit_remaining = max(0, daily_limit - daily_used)
            
            if user_role == 'vvip':
                role = "VVIP"
                expired_at = helpers.format_remaining_time(user.get('expired_at'))
            elif user_role == 'vip':
                role = "VIP"
                expired_at = helpers.format_remaining_time(user.get('expired_at'))
            else:
                role = "Reguler"
            
            verification = await db.get_user_verification(user_id)
            if verification and verification.get('status') == 'verified':
                verification_status = "Terverifikasi ✅"
            else:
                verification_status = "Belum Terverifikasi ❌"
            
            if user.get('joined_at'):
                try:
                    dt = helpers.parse_datetime(user['joined_at'])
                    if dt:
                        joined_at = helpers.format_datetime(dt)
                except:
                    pass
        
        keyboard = keyboards.get_main_menu(user.get('role', 'user') if user else 'user', user_id)
        
        text = f"""```
📊 STATUS AKUN
───────────────────────────────────────

• NAMA          : {display_name}
• ID            : {user_id}
• USERNAME      : @{username if username else "—"}
• ROLE          : {role}
• VERIFIKASI    : {verification_status}
• MASA AKTIF    : {expired_at}
• LIMIT HARIAN  : {limit_remaining}
• TOTAL OPERASI : {total_requests}
• BERGABUNG     : {joined_at[:16] if len(joined_at) > 16 else joined_at}

───────────────────────────────────────
KIFZL DEV BOT (BY @KIFZLDEV)
───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
