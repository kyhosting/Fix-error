from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.sessions import sessions
from utils.file_utils import file_utils
from utils.helpers import helpers

STEPS = {
    "ASK_FILE": 1
}

class VcfToTxtHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 VCF TO TXT 🜲$") & filters.private)
        async def vcf_to_txt_start(client: Client, message: Message):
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
        
        sessions.create_session(user_id, "vcf_to_txt", STEPS["ASK_FILE"])
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
♻️ VCF TO TXT
───────────────────────────────────────

Kirim file .vcf untuk mengekstrak
nomor telepon menjadi file .txt

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_step(self, client: Client, message: Message):
        user_id = message.from_user.id
        session = sessions.get_session(user_id)
        
        if not session or session.get("mode") != "vcf_to_txt":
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
        
        vcf_filepath = file_utils.get_temp_path(user_id, message.document.file_name)
        await message.download(vcf_filepath)
        
        txt_filename = message.document.file_name.replace('.vcf', '.txt')
        txt_filepath = file_utils.get_temp_path(user_id, txt_filename)
        
        db = await get_db()
        user = await db.get_user(user_id)
        keyboard = keyboards.get_main_menu(user.get('role', 'user'), user_id)
        
        try:
            total = file_utils.extract_vcf_to_txt(vcf_filepath, txt_filepath)
            
            await message.reply_document(
                document=txt_filepath,
                file_name=txt_filename,
                caption=f"✅ Berhasil extract VCF to TXT!\n📂 Total: {total} nomor"
            )
            await message.reply("Pilih menu:", reply_markup=keyboard)
            
            await db.increment_user_usage(user_id)
            await db.log_action(user_id, "vcf_to_txt", {"total": total})
            
        except Exception as e:
            await message.reply(f"```\n❌ Error: {str(e)}\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        finally:
            file_utils.remove_file(vcf_filepath)
            file_utils.remove_file(txt_filepath)
            sessions.clear_session(user_id)
