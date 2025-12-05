from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message
import os
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.sessions import sessions
from utils.file_utils import file_utils
from utils.helpers import helpers

STEPS = {
    "ASK_FILE": 1
}

class RapikanTxtHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 RAPIKAN TXT 🜲$") & filters.private)
        async def rapikan_txt_start(client: Client, message: Message):
            await self.handle_start(client, message)
    
    async def handle_start(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        db = await get_db()
        user = await db.get_user(user_id)
        
        if not helpers.check_access(user, "VIP"):
            role = helpers.format_role(user.get('role', 'user') if user else 'user')
            text = f"""```
❌ AKSES DITOLAK
───────────────────────────────────────

Role Anda: {role}
Role Dibutuhkan: ⭐ VIP

Upgrade ke VIP untuk mengakses fitur ini.

───────────────────────────────────────
```"""
            await message.reply(text, parse_mode=ParseMode.MARKDOWN)
            return
        
        can_use, limit_msg = helpers.check_daily_limit(user)
        if not can_use:
            await message.reply(f"```\n❌ {limit_msg}\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        sessions.create_session(user_id, "rapikan_txt", STEPS["ASK_FILE"])
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
🧹 RAPIKAN TXT
───────────────────────────────────────

Kirim file .txt yang ingin dibersihkan
dari spasi, tanda - ( ) / dan karakter
lainnya.

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "rapikan_txt":
            return False
        
        step = session.get("step", 0)
        
        if step == STEPS["ASK_FILE"]:
            await self.handle_file(client, message)
        
        return True
    
    async def handle_file(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        if not message.document:
            await message.reply("```\n❌ Kirim file .txt!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        if not message.document.file_name.endswith('.txt'):
            await message.reply("```\n❌ File harus berformat .txt!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        filepath = file_utils.get_temp_path(user_id, message.document.file_name)
        await message.download(filepath)
        
        self.clean_text_file(filepath)
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            await message.reply_document(
                document=filepath,
                file_name=f"cleaned_{message.document.file_name}",
                caption="✅ Berhasil merapikan TXT!"
            )
            await message.reply("Pilih menu:", reply_markup=keyboard)
            
            await db.increment_user_usage(user_id)
            await db.log_action(user_id, "rapikan_txt", {"filename": message.document.file_name})
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            file_utils.remove_file(filepath)
            sessions.clear_session(user_id)
    
    @staticmethod
    def clean_text_file(filepath: str):
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        cleaned_lines = []
        for line in lines:
            cleaned = ''.join(line.split())
            cleaned = cleaned.replace('-', '')
            cleaned = cleaned.replace('(', '')
            cleaned = cleaned.replace(')', '')
            cleaned = cleaned.replace('/', '')
            cleaned = cleaned.replace('+', '')
            if cleaned:
                cleaned_lines.append(cleaned + '\n')
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(cleaned_lines)
