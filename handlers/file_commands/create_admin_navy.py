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
    "ASK_MODE": 1,
    "ASK_ADMIN_NUM": 2,
    "ASK_NAVY_NUM": 3,
    "ASK_FILENAME": 4,
    "ASK_CONTACTNAME": 5,
    "ASK_BLOCK_INPUT": 6
}

class CreateAdminNavyHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 CREATE ADM/NAVY 🜲$") & filters.private)
        async def create_admin_navy_start(client: Client, message: Message):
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
        
        sessions.create_session(user_id, "create_admin_navy", STEPS["ASK_MODE"])
        
        mode_kb = keyboards.get_admin_navy_mode_keyboard()
        
        text = """```
📨 CREATE ADMIN & NAVY
───────────────────────────────────────

Pilih mode yang ingin digunakan:

MODE A - GUIDED
Input bertahap (satu per satu)

MODE B - AUTO PARSE
Input block teks otomatis

MODE C - MINIMAL
Input satu nomor minimal

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=mode_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "create_admin_navy":
            return False
        
        step = session.get("step", 0)
        
        if step == STEPS["ASK_MODE"]:
            await self.handle_mode(client, message)
        elif step == STEPS["ASK_ADMIN_NUM"]:
            await self.handle_admin_num(client, message)
        elif step == STEPS["ASK_NAVY_NUM"]:
            await self.handle_navy_num(client, message)
        elif step == STEPS["ASK_FILENAME"]:
            await self.handle_filename(client, message)
        elif step == STEPS["ASK_CONTACTNAME"]:
            await self.handle_contactname(client, message)
        elif step == STEPS["ASK_BLOCK_INPUT"]:
            await self.handle_block_input(client, message)
        
        return True
    
    async def handle_mode(self, client: Client, message: Message):
        user_id = message.from_user.id
        mode_text = message.text.strip()
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        if mode_text == "MODE A - GUIDED":
            sessions.update_session(user_id, step=STEPS["ASK_ADMIN_NUM"], data={"mode": "A"})
            
            text = """```
📞 NOMOR ADMIN
───────────────────────────────────────

MODE A - GUIDED

Kirimkan nomor Admin
(format +62... atau 0...)

Bisa kirim beberapa nomor dengan enter

───────────────────────────────────────
```"""
            await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
            
        elif mode_text == "MODE B - AUTO PARSE":
            sessions.update_session(user_id, step=STEPS["ASK_BLOCK_INPUT"], data={"mode": "B"})
            
            text = """```
📋 INPUT BLOCK
───────────────────────────────────────

MODE B - AUTO PARSE

Kirim block teks dengan format:
ADMIN
+628123456789
NAVY
+628987654321

Bot akan parse otomatis!

───────────────────────────────────────
```"""
            await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
            
        elif mode_text == "MODE C - MINIMAL":
            sessions.update_session(user_id, step=STEPS["ASK_ADMIN_NUM"], data={"mode": "C"})
            
            text = """```
📞 NOMOR TELEPON
───────────────────────────────────────

MODE C - MINIMAL

Kirim 1 nomor telepon
(format +62... atau 0...)

───────────────────────────────────────
```"""
            await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
        else:
            await message.reply("```\n❌ Pilih mode yang valid!\n```", parse_mode=ParseMode.MARKDOWN)
    
    async def handle_admin_num(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        admin_numbers = message.text.strip().split('\n')
        admin_numbers = [num.strip() for num in admin_numbers if num.strip()]
        
        data = sessions.get_data(user_id)
        mode = data.get('mode', 'A')
        
        sessions.set_data(user_id, 'admin_numbers', admin_numbers)
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        if mode == 'C':
            sessions.update_session(user_id, step=STEPS["ASK_FILENAME"], data={"navy_numbers": []})
            
            text = """```
📝 NAMA FILE
───────────────────────────────────────

Masukkan nama file output
(tanpa ekstensi .vcf)

Contoh: ADMIN DAN NAVY

───────────────────────────────────────
```"""
        else:
            sessions.update_session(user_id, step=STEPS["ASK_NAVY_NUM"])
            
            text = """```
🚢 NOMOR NAVY
───────────────────────────────────────

Kirimkan nomor Navy
(format +62... atau 0...)

Bisa kirim beberapa nomor dengan enter

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_navy_num(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        navy_numbers = message.text.strip().split('\n')
        navy_numbers = [num.strip() for num in navy_numbers if num.strip()]
        
        sessions.update_session(user_id, step=STEPS["ASK_FILENAME"], data={"navy_numbers": navy_numbers})
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
📝 NAMA FILE
───────────────────────────────────────

Masukkan nama file output
(tanpa ekstensi .vcf)

Contoh: ADMIN DAN NAVY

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
👤 FORMAT NAMA KONTAK
───────────────────────────────────────

Masukkan format nama kontak

Contoh: admin
Hasil: admin 01, navy 01

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_contactname(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        contact_format = message.text.strip()
        data = sessions.get_data(user_id)
        
        admin_numbers = data.get('admin_numbers', [])
        navy_numbers = data.get('navy_numbers', [])
        vcf_filename = data.get('vcf_filename', 'output')
        
        vcf_filepath = file_utils.get_temp_path(user_id, f"{vcf_filename}.vcf")
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            with open(vcf_filepath, 'w', encoding='utf-8') as f:
                index = 1
                for phone in admin_numbers:
                    entry = file_utils.create_vcf_entry(phone, f"{contact_format} {str(index).zfill(2)}")
                    f.write(entry)
                    index += 1
                
                for phone in navy_numbers:
                    entry = file_utils.create_vcf_entry(phone, f"navy {str(index).zfill(2)}")
                    f.write(entry)
                    index += 1
            
            total_contacts = len(admin_numbers) + len(navy_numbers)
            
            await message.reply_document(
                document=vcf_filepath,
                file_name=f"{vcf_filename}.vcf",
                caption=f"✅ Berhasil create ADMIN & NAVY!\n📂 Total: {total_contacts} kontak\n   Admin: {len(admin_numbers)} | Navy: {len(navy_numbers)}"
            )
            await message.reply("Pilih menu:", reply_markup=keyboard)
            
            await db.increment_user_usage(user_id)
            await db.log_action(user_id, "create_admin_navy", {
                "admin": len(admin_numbers),
                "navy": len(navy_numbers)
            })
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            file_utils.remove_file(vcf_filepath)
            sessions.clear_session(user_id)
    
    async def handle_block_input(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        block_text = message.text.strip()
        lines = block_text.split('\n')
        
        admin_numbers = []
        navy_numbers = []
        current_category = None
        
        for line in lines:
            line = line.strip()
            if line.upper() == 'ADMIN':
                current_category = 'ADMIN'
            elif line.upper() == 'NAVY':
                current_category = 'NAVY'
            elif line and (line.startswith('+') or line.startswith('0') or line.isdigit()):
                if current_category == 'ADMIN':
                    admin_numbers.append(line)
                elif current_category == 'NAVY':
                    navy_numbers.append(line)
        
        if not admin_numbers and not navy_numbers:
            await message.reply("```\n❌ Tidak ada nomor valid ditemukan!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        sessions.update_session(user_id, step=STEPS["ASK_FILENAME"], data={
            "admin_numbers": admin_numbers,
            "navy_numbers": navy_numbers
        })
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = f"""```
📝 NAMA FILE
───────────────────────────────────────

Total parsed:
Admin: {len(admin_numbers)}
Navy: {len(navy_numbers)}

Masukkan nama file output
(tanpa ekstensi .vcf)

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
