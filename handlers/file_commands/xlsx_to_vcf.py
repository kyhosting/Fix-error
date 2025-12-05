from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message
import os
from openpyxl import load_workbook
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

class XlsxToVcfHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 XLS TO VCF 🜲$") & filters.private)
        async def xlsx_to_vcf_start(client: Client, message: Message):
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
        
        sessions.create_session(user_id, "xlsx_to_vcf", STEPS["ASK_FILE"])
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
📊 XLS TO VCF
───────────────────────────────────────

Kirim file .xls atau .xlsx yang berisi
nomor telepon untuk dikonversi ke .vcf

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "xlsx_to_vcf":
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
            await message.reply("```\n❌ Kirim file Excel!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        filename = message.document.file_name
        if not (filename.endswith('.xls') or filename.endswith('.xlsx')):
            await message.reply("```\n❌ File harus berformat .xls atau .xlsx!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        filepath = file_utils.get_temp_path(user_id, filename)
        await message.download(filepath)
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            wb = load_workbook(filepath)
            ws = wb.active
            all_numbers = []
            
            for row in ws.iter_rows(values_only=True):
                for cell in row:
                    if cell is not None:
                        all_numbers.append(cell)
            
            phone_numbers = []
            for num in all_numbers:
                num_str = str(num).replace('+', '').strip()
                if num_str and num_str.replace('.', '').replace('-', '').isnumeric():
                    phone_numbers.append(num)
            
            if not phone_numbers:
                file_utils.remove_file(filepath)
                await message.reply("```\n❌ Tidak ada nomor telepon ditemukan!\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
                sessions.clear_session(user_id)
                return
            
            sessions.update_session(user_id, step=STEPS["ASK_FILENAME"], data={
                "phone_numbers": phone_numbers,
                "xls_filepath": filepath
            })
            
            cancel_kb = keyboards.get_cancel_keyboard()
            
            text = f"""```
📝 NAMA FILE VCF
───────────────────────────────────────

Total nomor ditemukan: {len(phone_numbers)}

Masukkan nama file output
(tanpa ekstensi .vcf)

Contoh: kontak

───────────────────────────────────────
```"""
            
            await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
            
        except Exception as e:
            file_utils.remove_file(filepath)
            await message.reply(f"```\n❌ Error reading Excel: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
            sessions.clear_session(user_id)
    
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
        xls_filepath = data.get('xls_filepath')
        
        vcf_filepath = file_utils.get_temp_path(user_id, f"{vcf_filename}.vcf")
        
        self.create_vcf_from_excel(phone_numbers, contact_name, vcf_filepath)
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            await message.reply_document(
                document=vcf_filepath,
                file_name=f"{vcf_filename}.vcf",
                caption=f"✅ Berhasil convert XLS to VCF!\n📂 Total: {len(phone_numbers)} kontak"
            )
            await message.reply("Pilih menu:", reply_markup=keyboard)
            
            await db.increment_user_usage(user_id)
            await db.log_action(user_id, "xlsx_to_vcf", {"total": len(phone_numbers)})
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            file_utils.remove_file(xls_filepath)
            file_utils.remove_file(vcf_filepath)
            sessions.clear_session(user_id)
    
    @staticmethod
    def create_vcf_from_excel(phone_numbers, contact_name, filepath):
        with open(filepath, 'w', encoding='utf-8') as f:
            for i, phone in enumerate(phone_numbers, start=1):
                phone_str = str(phone).strip().replace('+', '')
                if phone_str and phone_str.replace('.', '').isnumeric():
                    phone_str = phone_str.split('.')[0]
                    if not phone_str.startswith('0'):
                        phone_str = '+' + phone_str
                    
                    vcf_entry = f"""BEGIN:VCARD
VERSION:3.0
FN:{contact_name} {str(i).zfill(4)}
TEL;TYPE=CELL:{phone_str}
END:VCARD

"""
                    f.write(vcf_entry)
