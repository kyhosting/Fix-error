from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ParseMode
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.helpers import helpers

class StartHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.command("start") & filters.private)
        async def start_command(client: Client, message: Message):
            await self.handle_start(client, message)
    
    async def handle_start(self, client: Client, message: Message):
        user_id = message.from_user.id
        username = message.from_user.username
        first_name = message.from_user.first_name
        
        db = await get_db()
        user = await db.create_or_update_user(user_id, username, first_name)
        
        if config.is_owner(user_id):
            await db.update_user_role(user_id, 'owner')
            user = await db.get_user(user_id)
        
        verification = await db.get_user_verification(user_id)
        is_verified = verification and verification.get('status') == 'verified'
        
        if not is_verified:
            await self.send_verification_message(message)
            return
        
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        role_display = helpers.format_role(user.get('role', 'user'))
        
        text = f"""```
╔════════════════════════════════════╗
║          🤖 {config.BOT_NAME}          ║
╠════════════════════════════════════╣
║                                    ║
║  👋 Selamat Datang, {first_name[:12]}!
║                                    ║
║  📊 Role: {role_display}
║  🔢 Limit: {user.get('daily_limit', 10) - user.get('daily_used', 0)}/{user.get('daily_limit', 10)}
║                                    ║
╠════════════════════════════════════╣
║  📌 Pilih menu di bawah untuk     ║
║     memulai menggunakan bot       ║
╠════════════════════════════════════╣
║  📱 Creator: {config.BOT_CREATOR}              ║
╚════════════════════════════════════╝
```"""
        
        await message.reply(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        await db.log_action(user_id, "start", {"verified": True})
    
    async def send_verification_message(self, message: Message):
        group1 = config.REQUIRED_GROUPS[0]
        group2 = config.REQUIRED_GROUPS[1]
        
        text = f"""```
╔════════════════════════════════════╗
║       ⚠️ VERIFIKASI REQUIRED       ║
╠════════════════════════════════════╣
║                                    ║
║  Untuk menggunakan bot ini,       ║
║  silakan join group berikut:      ║
║                                    ║
║  1. {group1['name']}
║  2. {group2['name']}
║                                    ║
║  Setelah join, tekan tombol       ║
║  "✅ Verify" di bawah              ║
║                                    ║
╚════════════════════════════════════╝
```"""
        
        inline_kb = keyboards.get_verification_inline(group1['link'], group2['link'])
        
        await message.reply(text, reply_markup=inline_kb, parse_mode=ParseMode.MARKDOWN)
        
        db = await get_db()
        await db.log_action(message.from_user.id, "start", {"verified": False})
