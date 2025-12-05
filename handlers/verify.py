from pyrogram import Client, filters
from pyrogram.types import CallbackQuery
from pyrogram.enums import ParseMode
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.helpers import helpers

class VerifyHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_callback_query(filters.regex("^verify_membership$"))
        async def verify_callback(client: Client, callback: CallbackQuery):
            await self.handle_verify(client, callback)
    
    async def handle_verify(self, client: Client, callback: CallbackQuery):
        user_id = callback.from_user.id
        
        group1 = config.REQUIRED_GROUPS[0]
        group2 = config.REQUIRED_GROUPS[1]
        
        joined_group1 = await self.check_membership(client, user_id, group1['username'])
        joined_group2 = await self.check_membership(client, user_id, group2['username'])
        
        db = await get_db()
        await db.update_user_verification(user_id, joined_group1, joined_group2)
        
        if joined_group1 and joined_group2:
            user = await db.get_user(user_id)
            current_role = user.get('role', 'user') if user else 'user'
            
            if current_role == 'user' and not config.is_owner(user_id):
                await db.update_user_role(user_id, 'vip', config.VIP_DURATION_DAYS)
            
            user = await db.get_user(user_id)
            keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
            
            text = f"""```
╔════════════════════════════════════╗
║       ✅ VERIFIKASI BERHASIL       ║
╠════════════════════════════════════╣
║                                    ║
║  🎉 Selamat! Anda telah terverifikasi
║                                    ║
║  🎁 Bonus: VIP {config.VIP_DURATION_DAYS} Hari
║                                    ║
║  Nikmati semua fitur premium!     ║
║                                    ║
╚════════════════════════════════════╝
```"""
            
            await callback.message.edit_text(text, parse_mode=ParseMode.MARKDOWN)
            await callback.message.reply("Pilih menu:", reply_markup=keyboard)
            
            await db.log_action(user_id, "verified", {"bonus": f"VIP {config.VIP_DURATION_DAYS} days"})
        
        else:
            status_g1 = "✅" if joined_group1 else "❌"
            status_g2 = "✅" if joined_group2 else "❌"
            
            text = f"""```
╔════════════════════════════════════╗
║       ❌ VERIFIKASI GAGAL          ║
╠════════════════════════════════════╣
║                                    ║
║  Status Join:                      ║
║  {status_g1} {group1['name']}
║  {status_g2} {group2['name']}
║                                    ║
║  Silakan join semua group dan     ║
║  tekan Verify lagi                 ║
║                                    ║
╚════════════════════════════════════╝
```"""
            
            await callback.answer("Verifikasi gagal! Join semua group dulu.", show_alert=True)
            
            inline_kb = keyboards.get_verification_inline(group1['link'], group2['link'])
            await callback.message.edit_text(text, reply_markup=inline_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def check_membership(self, client: Client, user_id: int, chat_username: str) -> bool:
        try:
            member = await client.get_chat_member(f"@{chat_username}", user_id)
            return member.status in ["member", "administrator", "creator"]
        except Exception:
            return False
