from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message
import os
import re
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.sessions import sessions
from utils.file_utils import file_utils
from utils.helpers import helpers

STEPS = {
    "ASK_FILE": 1
}

class HitungKontakHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 HITUNG KONTAK 🜲$") & filters.private)
        async def hitung_kontak_start(client: Client, message: Message):
            await self.handle_start(client, message)
    
    async def handle_start(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        db = await get_db()
        user = await db.get_user(user_id)
        
        sessions.create_session(user_id, "hitung_kontak", STEPS["ASK_FILE"])
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
🔢 HITUNG KONTAK
───────────────────────────────────────

Kirim file .txt atau .vcf untuk 
menghitung jumlah kontak/nomor

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "hitung_kontak":
            return False
        
        step = session.get("step", 0)
        
        if step == STEPS["ASK_FILE"]:
            await self.handle_file(client, message)
        
        return True
    
    async def handle_file(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        if not message.document:
            await message.reply("```\n❌ Kirim file .txt atau .vcf!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        filename = message.document.file_name
        if not (filename.endswith('.txt') or filename.endswith('.vcf')):
            await message.reply("```\n❌ File harus berformat .txt atau .vcf!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        filepath = file_utils.get_temp_path(user_id, filename)
        await message.download(filepath)
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            if filename.endswith('.txt'):
                numbers = file_utils.read_txt_numbers(filepath)
                total = len(numbers)
            else:
                contacts = file_utils.read_vcf_contacts(filepath)
                total = len(contacts)
            
            text = f"""```
✅ HASIL PERHITUNGAN
───────────────────────────────────────

Nama File  : {filename}
Total Kontak: {total}

───────────────────────────────────────
```"""
            
            await message.reply(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            file_utils.remove_file(filepath)
            sessions.clear_session(user_id)
