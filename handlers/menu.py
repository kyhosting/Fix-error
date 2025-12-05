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
        @self.app.on_message(filters.regex("^🔙 MENU UTAMA$") & filters.private)
        async def back_to_menu(client: Client, message: Message):
            await self.handle_back_to_menu(client, message)
        
        @self.app.on_message(filters.regex("^❌ BATAL ❌$") & filters.private)
        async def cancel_operation(client: Client, message: Message):
            await self.handle_cancel(client, message)
    
    async def handle_back_to_menu(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        sessions.clear_session(user_id)
        file_utils.cleanup_temp_files(user_id)
        
        db = await get_db()
        user = await db.get_user(user_id)
        role = user.get('role', 'user') if user else 'user'
        
        keyboard = keyboards.get_main_menu(role, user_id)
        
        await message.reply("```\n📌 Menu Utama\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_cancel(self, client: Client, message: Message):
        user_id = message.from_user.id
        
        sessions.clear_session(user_id)
        file_utils.cleanup_temp_files(user_id)
        
        db = await get_db()
        user = await db.get_user(user_id)
        role = user.get('role', 'user') if user else 'user'
        
        keyboard = keyboards.get_main_menu(role, user_id)
        
        await message.reply("```\n❌ Proses dibatalkan\n```", reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
