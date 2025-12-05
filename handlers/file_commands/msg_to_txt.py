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
    "ASK_MESSAGE": 1,
    "ASK_FILENAME": 2
}

class MsgToTxtHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 MSG TO TXT 🜲$") & filters.private)
        async def msg_to_txt_start(client: Client, message: Message):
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
        
        sessions.create_session(user_id, "msg_to_txt", STEPS["ASK_MESSAGE"])
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
📨 MSG TO TXT
───────────────────────────────────────

Silakan kirim pesan/teks yang ingin
Anda ubah menjadi file .txt

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "msg_to_txt":
            return False
        
        step = session.get("step", 0)
        
        if step == STEPS["ASK_MESSAGE"]:
            await self.handle_message(client, message)
        elif step == STEPS["ASK_FILENAME"]:
            await self.handle_filename(client, message)
        
        return True
    
    async def handle_message(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        sessions.update_session(user_id, step=STEPS["ASK_FILENAME"], data={
            "msg_content": message.text
        })
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
📝 NAMA FILE
───────────────────────────────────────

Masukkan nama file untuk output
(tanpa ekstensi .txt)

Contoh: kontak_saya

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_filename(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        filename = message.text.strip()
        data = sessions.get_data(user_id)
        msg_content = data.get('msg_content', '')
        
        filepath = file_utils.get_temp_path(user_id, f"{filename}.txt")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(msg_content)
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            await message.reply_document(
                document=filepath,
                file_name=f"{filename}.txt",
                caption="✅ Berhasil convert MSG to TXT!"
            )
            await message.reply("Pilih menu:", reply_markup=keyboard)
            
            await db.increment_user_usage(user_id)
            await db.log_action(user_id, "msg_to_txt", {"filename": filename})
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            file_utils.remove_file(filepath)
            sessions.clear_session(user_id)
