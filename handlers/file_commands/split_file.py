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
    "ASK_FILE": 1,
    "ASK_OUTPUT_NAME": 2,
    "ASK_FILE_PREFIX": 3,
    "ASK_CONTACT_PREFIX": 4,
    "ASK_SPLIT_MODE": 5,
    "ASK_SPLIT_VALUE": 6
}

class SplitFileHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 SPLIT FILE 🜲$") & filters.private)
        async def split_file_start(client: Client, message: Message):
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
        
        sessions.create_session(user_id, "split_file", STEPS["ASK_FILE"])
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
✂️ SPLIT FILE
───────────────────────────────────────

Kirim file .txt atau .vcf yang ingin
dipecah menjadi beberapa file

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "split_file":
            return False
        
        step = session.get("step", 0)
        
        if step == STEPS["ASK_FILE"]:
            await self.handle_file(client, message)
        elif step == STEPS["ASK_OUTPUT_NAME"]:
            await self.handle_output_name(client, message)
        elif step == STEPS["ASK_FILE_PREFIX"]:
            await self.handle_file_prefix(client, message)
        elif step == STEPS["ASK_CONTACT_PREFIX"]:
            await self.handle_contact_prefix(client, message)
        elif step == STEPS["ASK_SPLIT_MODE"]:
            await self.handle_split_mode(client, message)
        elif step == STEPS["ASK_SPLIT_VALUE"]:
            await self.handle_split_value(client, message)
        
        return True
    
    async def handle_file(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        if not message.document:
            await message.reply("```\n❌ Kirim file .txt atau .vcf!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        filename = message.document.file_name
        if not (filename.endswith('.txt') or filename.endswith('.vcf')):
            await message.reply("```\n❌ File harus .txt atau .vcf!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        filepath = file_utils.get_temp_path(user_id, filename)
        await message.download(filepath)
        
        file_type = 'txt' if filename.endswith('.txt') else 'vcf'
        
        sessions.update_session(user_id, step=STEPS["ASK_OUTPUT_NAME"], data={
            "split_file": filepath,
            "split_type": file_type
        })
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
📝 NAMA FILE OUTPUT
───────────────────────────────────────

Masukkan nama dasar file output
(tanpa ekstensi)

Contoh: kontak
Hasil: kontak1, kontak2, kontak3...

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_output_name(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        sessions.update_session(user_id, step=STEPS["ASK_FILE_PREFIX"], data={
            "output_name": message.text.strip()
        })
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
🔢 AWALAN NOMOR FILE
───────────────────────────────────────

Masukkan awalan nomor file

Contoh: 1
Hasil: kontak1, kontak2, kontak3...

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_file_prefix(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        try:
            file_prefix = int(message.text.strip())
        except ValueError:
            await message.reply("```\n❌ Masukkan angka yang valid!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        sessions.update_session(user_id, step=STEPS["ASK_CONTACT_PREFIX"], data={
            "file_prefix": file_prefix
        })
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
👤 AWALAN NOMOR KONTAK
───────────────────────────────────────

Masukkan awalan nomor kontak

Contoh: 01
Hasil: kontak 01, kontak 02, kontak 03...

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_contact_prefix(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        try:
            contact_prefix = int(message.text.strip())
        except ValueError:
            await message.reply("```\n❌ Masukkan angka yang valid!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        sessions.update_session(user_id, step=STEPS["ASK_SPLIT_MODE"], data={
            "contact_prefix": contact_prefix
        })
        
        mode_kb = keyboards.get_split_mode_keyboard()
        
        text = """```
⚙️ MODE SPLIT
───────────────────────────────────────

Pilih mode split file:

PER KONTAK: Split berdasarkan jumlah
            kontak per file

PER BAGIAN: Bagi file menjadi X bagian

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=mode_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_split_mode(self, client: Client, message: Message):
        user_id = message.from_user.id
        mode = message.text.strip()
        
        if mode not in ["PER KONTAK", "PER BAGIAN"]:
            await message.reply("```\n❌ Pilih mode yang valid!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        sessions.update_session(user_id, step=STEPS["ASK_SPLIT_VALUE"], data={
            "split_mode": mode
        })
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        if mode == "PER KONTAK":
            text = """```
🔢 JUMLAH KONTAK PER FILE
───────────────────────────────────────

Masukkan jumlah kontak per file

Contoh: 50
(Setiap file akan berisi 50 kontak)

───────────────────────────────────────
```"""
        else:
            text = """```
🔢 JUMLAH BAGIAN
───────────────────────────────────────

Masukkan berapa bagian file akan dibagi

Contoh: 5
(File akan dibagi menjadi 5 file)

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_split_value(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        try:
            split_value = int(message.text.strip())
        except ValueError:
            await message.reply("```\n❌ Masukkan angka yang valid!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        data = sessions.get_data(user_id)
        filepath = data.get('split_file')
        file_type = data.get('split_type')
        output_name = data.get('output_name')
        file_prefix = data.get('file_prefix')
        contact_prefix = data.get('contact_prefix')
        split_mode = data.get('split_mode')
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        output_files = []
        
        try:
            if file_type == 'vcf':
                output_files = file_utils.split_vcf_file(
                    filepath, split_value, split_mode,
                    output_name, file_prefix, contact_prefix, user_id
                )
            else:
                output_files = file_utils.split_txt_file(
                    filepath, split_value, split_mode,
                    output_name, file_prefix, user_id
                )
            
            for output_file in output_files:
                await message.reply_document(
                    document=output_file,
                    file_name=os.path.basename(output_file).replace(f"{user_id}_", "")
                )
            
            await message.reply(
                f"✅ Berhasil split!\n📂 Total: {len(output_files)} file\n📁 Nama: {output_name}",
                reply_markup=keyboard
            )
            
            await db.increment_user_usage(user_id)
            await db.log_action(user_id, "split_file", {"total_files": len(output_files)})
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            file_utils.remove_file(filepath)
            for output_file in output_files:
                file_utils.remove_file(output_file)
            sessions.clear_session(user_id)
