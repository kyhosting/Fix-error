from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ParseMode
import os
import re
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.sessions import sessions
from utils.file_utils import file_utils
from utils.helpers import helpers

STEPS = {
    "ASK_FILE": 1,
    "ASK_FILENAME": 2,
    "ASK_CONTACTNAME": 3
}

class TxtToVcfHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 TXT TO VCF 🜲$") & filters.private)
        async def txt_to_vcf_start(client: Client, message: Message):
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
        
        sessions.create_session(user_id, "txt_to_vcf", STEPS["ASK_FILE"])
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
🏷️ TXT TO VCF
───────────────────────────────────────

Kirim file .txt yang berisi nomor telepon
untuk dikonversi menjadi file .vcf

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "txt_to_vcf":
            return False
        
        step = session.get("step", 0)
        
        if step == STEPS["ASK_FILE"]:
            await self.handle_file(client, message)
        elif step == STEPS["ASK_FILENAME"]:
            await self.handle_filename(client, message)
        elif step == STEPS["ASK_CONTACTNAME"]:
            await self.handle_contactname(client, message)
        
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
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        numbers = re.findall(r'\d+', content)
        
        if not numbers:
            file_utils.remove_file(filepath)
            db = await get_db()
            user = await db.get_user(user_id)
            keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
            await message.reply("```\n❌ Tidak ada nomor ditemukan!\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
            sessions.clear_session(user_id)
            return
        
        sessions.update_session(user_id, step=STEPS["ASK_FILENAME"], data={
            "phone_numbers": numbers,
            "txt_filepath": filepath
        })
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = f"""```
📝 NAMA FILE VCF
───────────────────────────────────────

Total nomor ditemukan: {len(numbers)}

Masukkan nama file output
(tanpa ekstensi .vcf)

Contoh: kontak

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_filename(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        sessions.update_session(user_id, step=STEPS["ASK_CONTACTNAME"], data={
            "vcf_filename": message.text.strip()
        })
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
👤 NAMA KONTAK
───────────────────────────────────────

Masukkan format nama kontak
(akan ditambah nomor urut otomatis)

Contoh: kontak
Hasil: kontak 0001, kontak 0002, ...

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_contactname(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        contact_name = message.text.strip()
        data = sessions.get_data(user_id)
        phone_numbers = data.get('phone_numbers', [])
        vcf_filename = data.get('vcf_filename', 'output')
        txt_filepath = data.get('txt_filepath')
        
        vcf_filepath = file_utils.get_temp_path(user_id, f"{vcf_filename}.vcf")
        
        file_utils.create_vcf_file(vcf_filepath, phone_numbers, contact_name)
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            await message.reply_document(
                document=vcf_filepath,
                file_name=f"{vcf_filename}.vcf",
                caption=f"✅ Berhasil convert TXT to VCF!\n📂 Total: {len(phone_numbers)} kontak"
            )
            await message.reply("Pilih menu:", reply_markup=keyboard)
            
            await db.increment_user_usage(user_id)
            await db.log_action(user_id, "txt_to_vcf", {"total": len(phone_numbers)})
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            file_utils.remove_file(txt_filepath)
            file_utils.remove_file(vcf_filepath)
            sessions.clear_session(user_id)
