from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message
import os
import vobject
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.sessions import sessions
from utils.file_utils import file_utils
from utils.helpers import helpers

STEPS = {
    "ASK_FILE": 1
}

class CekNamaKontakHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 CEK NAMA 🜲$") & filters.private)
        async def cek_nama_start(client: Client, message: Message):
            await self.handle_start(client, message)
    
    async def handle_start(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        db = await get_db()
        user = await db.get_user(user_id)
        
        if not helpers.check_access(user, "FREE"):
            role = helpers.format_role(user.get('role', 'user') if user else 'user')
            text = f"""```
❌ AKSES DITOLAK
───────────────────────────────────────

Anda harus terverifikasi untuk mengakses fitur ini.

───────────────────────────────────────
```"""
            await message.reply(text, parse_mode=ParseMode.MARKDOWN)
            return
        
        sessions.create_session(user_id, "cek_nama_kontak", STEPS["ASK_FILE"])
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
🔍 CEK NAMA KONTAK
───────────────────────────────────────

Kirim file .vcf untuk melihat
daftar nama kontak

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "cek_nama_kontak":
            return False
        
        step = session.get("step", 0)
        
        if step == STEPS["ASK_FILE"]:
            await self.handle_file(client, message)
        
        return True
    
    async def handle_file(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        if not message.document:
            await message.reply("```\n❌ Kirim file .vcf!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        if not message.document.file_name.endswith('.vcf'):
            await message.reply("```\n❌ File harus berformat .vcf!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        filepath = file_utils.get_temp_path(user_id, message.document.file_name)
        await message.download(filepath)
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                vcf_content = f.read()
            
            vcard_list = list(vobject.readComponents(vcf_content))
            
            names = []
            for i, vcard in enumerate(vcard_list[:10], 1):
                if hasattr(vcard, 'fn'):
                    names.append(f"{i}. {vcard.fn.value}")
                else:
                    names.append(f"{i}. (Tanpa nama)")
            
            if len(vcard_list) > 10:
                names.append(f"\n... dan {len(vcard_list) - 10} kontak lainnya")
            
            names_text = '\n'.join(names)
            
            text = f"""```
✅ DAFTAR NAMA KONTAK
───────────────────────────────────────

Total: {len(vcard_list)} kontak

{names_text}

───────────────────────────────────────
```"""
            
            await message.reply(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            file_utils.remove_file(filepath)
            sessions.clear_session(user_id)
