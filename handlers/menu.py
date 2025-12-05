from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ParseMode
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.sessions import sessions
from utils.file_utils import file_utils

class MenuHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 Menu Utama 🜲$") & filters.private)
        async def show_main_menu(client: Client, message: Message):
            await self.handle_show_menu(client, message)
        
        @self.app.on_message(filters.regex("^🔙 KEMBALI 🔙$") & filters.private)
        async def back_to_start(client: Client, message: Message):
            await self.handle_back_to_start(client, message)
        
        @self.app.on_message(filters.regex("^🔙 KEMBALI$") & filters.private)
        async def back_from_owner(client: Client, message: Message):
            await self.handle_back_to_start(client, message)
        
        @self.app.on_message(filters.regex("^❌ BATAL ❌$") & filters.private)
        async def cancel_operation(client: Client, message: Message):
            await self.handle_cancel(client, message)
    
    async def handle_show_menu(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        sessions.clear_session(user_id)
        file_utils.cleanup_temp_files(user_id)
        
        db = await get_db()
        user = await db.get_user(user_id)
        role = user.get('role', 'user') if user else 'user'
        
        keyboard = keyboards.get_main_menu(role, user_id)
        
        text = """```
🜲 MENU UTAMA 🜲
───────────────────────────────────────

Pilih menu yang tersedia di bawah ini:

───────────────────────────────────────
⚡ FITUR UTAMA
───────────────────────────────────────
🜲 STATUS             — Cek status akun & akses
🜲 MSG → TXT          — Ubah pesan menjadi teks
🜲 TXT → VCF          — Konversi teks menjadi VCF
🜲 VCF → TXT          — Konversi VCF menjadi teks
🜲 BUAT ADMIN & NAVY  — Kelola admin/Navy
🜲 RAPIKAN TXT        — Bersihkan dan rapikan TXT
🜲 XLS → VCF          — Ekstrak data dari XLS ke VCF
🜲 GABUNG FILE        — Gabungkan beberapa file
🜲 HITUNG KONTAK      — Hitung jumlah kontak
🜲 CEK NAMA KONTAK    — Cek/memperbarui nama kontak
🜲 SPLIT FILE         — Bagi file menjadi beberapa
🎁 REDEEM CODE        — Tukarkan kode redeem

───────────────────────────────────────
KIFZL DEV BOT (BY @KIFZLDEV)
───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_back_to_start(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        sessions.clear_session(user_id)
        file_utils.cleanup_temp_files(user_id)
        
        db = await get_db()
        user = await db.get_user(user_id)
        role = user.get('role', 'user') if user else 'user'
        
        keyboard = keyboards.get_start_keyboard(role, user_id)
        
        await message.reply("```\n🔙 Kembali ke menu awal\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_cancel(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        sessions.clear_session(user_id)
        file_utils.cleanup_temp_files(user_id)
        
        db = await get_db()
        user = await db.get_user(user_id)
        role = user.get('role', 'user') if user else 'user'
        
        keyboard = keyboards.get_main_menu(role, user_id)
        
        await message.reply("```\n❌ Proses dibatalkan\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
