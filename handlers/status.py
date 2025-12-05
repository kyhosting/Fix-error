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
        @self.app.on_message(filters.regex("^📊 STATUS$") & filters.private)
        async def status_command(client: Client, message: Message):
            await self.handle_status(client, message)
    
    async def handle_status(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        db = await get_db()
        user = await db.get_user(user_id)
        
        if not user:
            await message.reply("```\n❌ User tidak ditemukan\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        role = user.get('role', 'user')
        role_display = helpers.format_role(role)
        
        expired_info = "Selamanya"
        if role in ['vip', 'vvip'] and user.get('expired_at'):
            exp_dt = helpers.parse_datetime(user['expired_at'])
            if exp_dt:
                remaining = exp_dt - datetime.now()
                if remaining.days > 0:
                    expired_info = f"{remaining.days} hari lagi"
                elif remaining.total_seconds() > 0:
                    hours = int(remaining.total_seconds() // 3600)
                    expired_info = f"{hours} jam lagi"
                else:
                    expired_info = "EXPIRED"
        
        daily_used = user.get('daily_used', 0)
        daily_limit = user.get('daily_limit', 10)
        total_requests = user.get('total_requests', 0)
        
        joined_at = user.get('joined_at', 'N/A')
        if joined_at != 'N/A':
            try:
                dt = helpers.parse_datetime(joined_at)
                if dt:
                    joined_at = helpers.format_datetime(dt)
            except:
                pass
        
        text = f"""```
╔════════════════════════════════════╗
║           📊 STATUS USER           ║
╠════════════════════════════════════╣
║                                    ║
║  👤 Username: @{user.get('username', 'N/A')}
║  🆔 ID: {user_id}
║                                    ║
╠════════════════════════════════════╣
║                                    ║
║  ⭐ Role: {role_display}
║  ⏰ Expired: {expired_info}
║                                    ║
╠════════════════════════════════════╣
║                                    ║
║  📊 Limit Hari Ini: {daily_used}/{daily_limit}
║  📈 Total Request: {total_requests}
║                                    ║
╠════════════════════════════════════╣
║                                    ║
║  📅 Bergabung: {joined_at[:16]}
║                                    ║
╚════════════════════════════════════╝
```"""
        
        keyboard = keyboards.get_main_menu(role, user_id)
        await message.reply(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
