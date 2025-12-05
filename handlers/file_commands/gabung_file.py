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
    "ASK_FILES": 1,
    "ASK_FILENAME": 2
}

class GabungFileHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 GABUNG FILE 🜲$") & filters.private)
        async def gabung_file_start(client: Client, message: Message):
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
        
        sessions.create_session(user_id, "gabung_file", STEPS["ASK_FILES"], data={
            "merge_files": []
        })
        
        done_cancel_kb = keyboards.get_done_cancel_keyboard()
        
        text = """```
🗄️ GABUNG FILE
───────────────────────────────────────

Kirim file-file yang ingin digabung
(format .txt atau .vcf)

Kirim satu per satu, lalu tekan
"✅ SELESAI ✅" jika sudah

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=done_cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "gabung_file":
            return False
        
        step = session.get("step", 0)
        
        if step == STEPS["ASK_FILES"]:
            await self.handle_files(client, message)
        elif step == STEPS["ASK_FILENAME"]:
            await self.handle_filename(client, message)
        
        return True
    
    async def handle_files(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        if message.text == "✅ SELESAI ✅":
            data = sessions.get_data(user_id)
            merge_files = data.get('merge_files', [])
            
            if len(merge_files) < 2:
                await message.reply("```\n❌ Minimal 2 file untuk digabung!\n```", parse_mode=ParseMode.MARKDOWN)
                return
            
            sessions.update_session(user_id, step=STEPS["ASK_FILENAME"])
            
            cancel_kb = keyboards.get_cancel_keyboard()
            
            text = f"""```
📝 NAMA FILE OUTPUT
───────────────────────────────────────

Total file: {len(merge_files)}

Masukkan nama file hasil gabungan
(tanpa ekstensi)

───────────────────────────────────────
```"""
            
            await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
            return
        
        if not message.document:
            await message.reply("```\n❌ Kirim file .txt atau .vcf!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        filename = message.document.file_name
        if not (filename.endswith('.txt') or filename.endswith('.vcf')):
            await message.reply("```\n❌ File harus .txt atau .vcf!\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        file_type = 'txt' if filename.endswith('.txt') else 'vcf'
        data = sessions.get_data(user_id)
        merge_files = data.get('merge_files', [])
        
        if merge_files:
            first_type = merge_files[0]['type']
            if file_type != first_type:
                await message.reply(f"```\n❌ Semua file harus format .{first_type}!\n```", parse_mode=ParseMode.MARKDOWN)
                return
        
        filepath = file_utils.get_temp_path(user_id, f"{len(merge_files)}_{filename}")
        await message.download(filepath)
        
        merge_files.append({
            'path': filepath,
            'type': file_type,
            'name': filename
        })
        
        sessions.set_data(user_id, 'merge_files', merge_files)
        
        await message.reply(f"```\n✅ File #{len(merge_files)} ditambahkan!\n\nKirim file lagi atau tekan SELESAI\n```", parse_mode=ParseMode.MARKDOWN)
    
    async def handle_filename(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        output_name = message.text.strip()
        data = sessions.get_data(user_id)
        merge_files = data.get('merge_files', [])
        file_type = merge_files[0]['type']
        
        filepaths = [f['path'] for f in merge_files]
        output_filepath = file_utils.get_temp_path(user_id, f"{output_name}.{file_type}")
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            if file_type == 'txt':
                total = file_utils.merge_txt_files(filepaths, output_filepath)
            else:
                total = file_utils.merge_vcf_files(filepaths, output_filepath)
            
            await message.reply_document(
                document=output_filepath,
                file_name=f"{output_name}.{file_type}",
                caption=f"✅ Berhasil gabung {len(merge_files)} file!\n📂 Total: {total} kontak"
            )
            await message.reply("Pilih menu:", reply_markup=keyboard)
            
            await db.increment_user_usage(user_id)
            await db.log_action(user_id, "gabung_file", {"total_files": len(merge_files), "total_contacts": total})
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            for f in merge_files:
                file_utils.remove_file(f['path'])
            file_utils.remove_file(output_filepath)
            sessions.clear_session(user_id)
