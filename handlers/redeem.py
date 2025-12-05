from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ParseMode
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.sessions import sessions

class RedeemHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 Redeem 🜲$") & filters.private)
        async def redeem_menu(client: Client, message: Message):
            await self.handle_redeem_menu(client, message)
    
    async def handle_redeem_menu(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        sessions.create_session(user_id, "redeem", 1)
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
🎁 REDEEM CODE
───────────────────────────────────────

Masukkan kode redeem Anda untuk
mengaktifkan VIP/VVIP.

───────────────────────────────────────
📌 Cara mendapatkan kode:
───────────────────────────────────────
• Hubungi admin/owner
• Ikuti event/promo
• Gabung grup VIP

Silakan masukkan kode:
───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_redeem_code(self, client: Client, message: Message):
        user_id = message.from_user.id
        code = message.text.strip().upper()
        
        db = await get_db()
        user = await db.get_user(user_id)
        
        result = await db.use_redeem_code(code, user_id)
        
        sessions.clear_session(user_id)
        
        role = user.get('role', 'user') if user else 'user'
        keyboard = keyboards.get_main_menu(role, user_id)
        
        if result['success']:
            role_type = result['type'].upper()
            duration = result['duration']
            
            text = f"""```
🎉 REDEEM BERHASIL!
───────────────────────────────────────

🔑 Kode    : {code}
⭐ Akses   : {role_type}
🕒 Durasi  : {duration} hari

───────────────────────────────────────
Selamat menikmati fitur premium!
───────────────────────────────────────
```"""
            
            user = await db.get_user(user_id)
            keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
            
            await db.log_action(user_id, "redeem_success", {"code": code, "type": role_type})
        else:
            text = f"""```
❌ REDEEM GAGAL
───────────────────────────────────────

{result['message']}

───────────────────────────────────────
```"""
            
            await db.log_action(user_id, "redeem_failed", {"code": code, "reason": result['message']})
        
        await message.reply(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
