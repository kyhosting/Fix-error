from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ParseMode
import config
from core.database import get_db
from core.encryption import Encryption
from utils.keyboards import keyboards
from utils.sessions import sessions
from utils.helpers import helpers

class OwnerHandler:
    def __init__(self, app: Client):
        self.app = app
        self.encryption = Encryption(config.ENCRYPTION_KEY)
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.regex("^🜲 Owner Panel 🜲$") & filters.private)
        async def owner_panel(client: Client, message: Message):
            await self.handle_owner_panel(client, message)
        
        @self.app.on_message(filters.regex("^👥 LIHAT USERS$") & filters.private)
        async def user_list(client: Client, message: Message):
            await self.handle_user_list(client, message)
        
        @self.app.on_message(filters.regex("^➕ TAMBAH USER$") & filters.private)
        async def add_user(client: Client, message: Message):
            await self.handle_add_user(client, message)
        
        @self.app.on_message(filters.regex("^✏️ EDIT USER$") & filters.private)
        async def edit_user(client: Client, message: Message):
            await self.handle_edit_user(client, message)
        
        @self.app.on_message(filters.regex("^🎁 BUAT REDEEM$") & filters.private)
        async def create_redeem(client: Client, message: Message):
            await self.handle_create_redeem(client, message)
        
        @self.app.on_message(filters.regex("^📊 STATISTIK$") & filters.private)
        async def statistics(client: Client, message: Message):
            await self.handle_statistics(client, message)
        
        @self.app.on_message(filters.regex("^🜲 Monitoring Bot 🜲$") & filters.private)
        async def monitoring(client: Client, message: Message):
            await self.handle_monitoring(client, message)
    
    async def check_owner(self, message: Message) -> bool:
        user_id = message.from_user.id
        if not config.is_owner(user_id):
            await message.reply("```\n❌ Anda bukan owner!\n```", parse_mode=ParseMode.MARKDOWN)
            return False
        return True
    
    async def handle_owner_panel(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        keyboard = keyboards.get_owner_panel_keyboard()
        
        text = """```
🜲 MENU OWNER
───────────────────────────────────────

Selamat datang, Owner!

Pilih aksi yang ingin dilakukan:

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_user_list(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        db = await get_db()
        users = await db.get_all_users()
        
        if not users:
            await message.reply("```\n❌ Belum ada user terdaftar\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        text = "```\n👥 DAFTAR USERS\n───────────────────────────────────────\n\n"
        
        for i, user in enumerate(users[:20], 1):
            role = user.get('role', 'user').upper()
            username = user.get('username', 'N/A') or 'N/A'
            user_id = user.get('telegram_id', 'N/A')
            text += f"{user_id}: @{username[:12]} ({role})\n"
        
        if len(users) > 20:
            text += f"\n... dan {len(users) - 20} user lainnya\n"
        
        text += f"\nTotal: {len(users)} users\n```"
        
        await message.reply(text, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_add_user(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        sessions.create_session(message.from_user.id, "add_user", 1)
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
👤 TAMBAH USER
───────────────────────────────────────

Masukkan User ID Telegram yang ingin
ditambahkan/diupdate.

Contoh: 123456789

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_edit_user(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        sessions.create_session(message.from_user.id, "edit_user", 1)
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
✏️ EDIT USER
───────────────────────────────────────

Masukkan User ID Telegram yang ingin
diedit.

Contoh: 123456789

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_create_redeem(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        sessions.create_session(message.from_user.id, "create_redeem", 1)
        
        mode_kb = keyboards.get_redeem_mode_keyboard()
        
        text = """```
🎁 BUAT REDEEM CODE
───────────────────────────────────────

Pilih cara membuat kode redeem:

🎲 RANDOM - Bot generate otomatis
✍️ CUSTOM - Ketik sendiri

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=mode_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_statistics(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        db = await get_db()
        stats = await db.get_statistics()
        
        text = f"""```
📊 STATISTIK BOT
───────────────────────────────────────

Total Users  : {stats.get('total_users', 0)}
FREE         : {stats.get('free_users', 0)}
VIP          : {stats.get('vip_users', 0)}
VVIP/PREMIUM : {stats.get('vvip_users', 0)}
OWNER        : 1

Total Codes  : {stats.get('total_codes', 0)}
Total Ops    : {stats.get('total_requests', 0)}

───────────────────────────────────────
```"""
        
        await message.reply(text, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_monitoring(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        text = """```
📊 MONITORING BOT
───────────────────────────────────────

Status: ONLINE ✅
Uptime: Running
Database: Connected

───────────────────────────────────────
```"""
        
        await message.reply(text, parse_mode=ParseMode.MARKDOWN)
    
    async def process_manage_codes(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        text = message.text.strip().upper()
        user_id = message.from_user.id
        db = await get_db()
        session = sessions.get_session(user_id)
        step = session.get('step', 1) if session else 1
        
        if step == 1:
            if text == "🎲 RANDOM":
                code = helpers.generate_code(12)
                sessions.update_session(user_id, step=2, data={"code": code, "mode": "random"})
                
                role_kb = keyboards.get_role_keyboard()
                
                result = f"""```
🎲 RANDOM CODE GENERATED
───────────────────────────────────────

Kode Generated:
{code}

Pilih role untuk kode ini:
(VIP/PREMIUM)

───────────────────────────────────────
```"""
                await message.reply(result, reply_markup=role_kb, parse_mode=ParseMode.MARKDOWN)
                
            elif text == "✍️ CUSTOM":
                sessions.update_session(user_id, step=2, data={"mode": "custom"})
                
                cancel_kb = keyboards.get_cancel_keyboard()
                
                result = """```
✍️ BUAT KODE CUSTOM
───────────────────────────────────────

Masukkan kode redeem yang ingin dibuat
(huruf kapital & angka)

Contoh: VIP2024

───────────────────────────────────────
```"""
                await message.reply(result, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
            else:
                await message.reply("```\n❌ Pilih mode yang valid!\n```", parse_mode=ParseMode.MARKDOWN)
        
        elif step == 2:
            data = sessions.get_data(user_id)
            mode = data.get('mode', 'random')
            
            if mode == "custom":
                code = text
                sessions.update_session(user_id, step=3, data={"code": code})
                
                role_kb = keyboards.get_role_keyboard()
                
                result = """```
📝 KODE TERSIMPAN
───────────────────────────────────────

Pilih role untuk kode ini:
(VIP/PREMIUM)

───────────────────────────────────────
```"""
                await message.reply(result, reply_markup=role_kb, parse_mode=ParseMode.MARKDOWN)
            else:
                if text in ["VIP", "PREMIUM", "FREE"]:
                    role = "vip" if text == "VIP" else "vvip"
                    sessions.update_session(user_id, step=4, data={"role": role})
                    
                    cancel_kb = keyboards.get_cancel_keyboard()
                    
                    result = """```
⏰ DURASI VIP
───────────────────────────────────────

Masukkan durasi dengan format:
• 7 hari
• 1 bulan
• 3 bulan

───────────────────────────────────────
```"""
                    await message.reply(result, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
                else:
                    await message.reply("```\n❌ Pilih role yang valid!\n```", parse_mode=ParseMode.MARKDOWN)
        
        elif step == 3:
            if text in ["VIP", "PREMIUM", "FREE"]:
                role = "vip" if text == "VIP" else "vvip"
                sessions.update_session(user_id, step=4, data={"role": role})
                
                cancel_kb = keyboards.get_cancel_keyboard()
                
                result = """```
⏰ DURASI VIP
───────────────────────────────────────

Masukkan durasi dengan format:
• 7 hari
• 1 bulan
• 3 bulan

───────────────────────────────────────
```"""
                await message.reply(result, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
            else:
                await message.reply("```\n❌ Pilih role yang valid!\n```", parse_mode=ParseMode.MARKDOWN)
        
        elif step == 4:
            days, hours, minutes = helpers.parse_duration_text(message.text)
            if days is None:
                await message.reply("```\n❌ Format tidak valid!\nGunakan: 7 hari, 1 bulan, dll\n```", parse_mode=ParseMode.MARKDOWN)
                return
            
            data = sessions.get_data(user_id)
            code = data.get('code')
            role = data.get('role', 'vip')
            
            await db.create_redeem_code(code, role, days, 1, 30)
            
            sessions.clear_session(user_id)
            keyboard = keyboards.get_owner_panel_keyboard()
            
            duration_text = helpers.format_duration_readable(days, hours, minutes)
            
            result = f"""```
✅ KODE BERHASIL DIBUAT
───────────────────────────────────────

📦 Kode    : {code}
⭐ Tipe    : {role.upper()}
⏰ Durasi  : {duration_text}
👥 Max Use : 1

───────────────────────────────────────
```"""
            
            await message.reply(result, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
    
    async def process_ban_unban(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        text = message.text.strip().upper()
        db = await get_db()
        
        if text.startswith("BAN "):
            try:
                user_id = int(text.split()[1])
                await db.ban_user(user_id, True)
                await message.reply(f"```\n✅ User {user_id} berhasil di-ban\n```", parse_mode=ParseMode.MARKDOWN)
            except (ValueError, IndexError):
                await message.reply("```\n❌ Format salah! Gunakan: BAN [USER_ID]\n```", parse_mode=ParseMode.MARKDOWN)
        
        elif text.startswith("UNBAN "):
            try:
                user_id = int(text.split()[1])
                await db.ban_user(user_id, False)
                await message.reply(f"```\n✅ User {user_id} berhasil di-unban\n```", parse_mode=ParseMode.MARKDOWN)
            except (ValueError, IndexError):
                await message.reply("```\n❌ Format salah! Gunakan: UNBAN [USER_ID]\n```", parse_mode=ParseMode.MARKDOWN)
        else:
            await message.reply("```\n❌ Command tidak dikenali\n```", parse_mode=ParseMode.MARKDOWN)
        
        sessions.clear_session(message.from_user.id)
    
    async def process_broadcast(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        db = await get_db()
        users = await db.get_all_users()
        
        broadcast_text = message.text
        success = 0
        failed = 0
        
        for user in users:
            try:
                await client.send_message(user['telegram_id'], broadcast_text)
                success += 1
            except Exception:
                failed += 1
        
        sessions.clear_session(message.from_user.id)
        
        keyboard = keyboards.get_owner_panel_keyboard()
        
        result = f"""```
✅ BROADCAST SELESAI
───────────────────────────────────────

✅ Berhasil: {success}
❌ Gagal: {failed}

───────────────────────────────────────
```"""
        
        await message.reply(result, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
    
    async def process_multi_bot(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        text = message.text.strip()
        db = await get_db()
        
        if text.upper() == "LIST":
            cursor = await db.connection.execute("SELECT * FROM bot_tokens ORDER BY created_at DESC")
            bots = await cursor.fetchall()
            
            if not bots:
                await message.reply("```\n❌ Belum ada bot terdaftar\n```", parse_mode=ParseMode.MARKDOWN)
                return
            
            result = "```\n🤖 DAFTAR BOT\n───────────────────────────────────────\n"
            for bot in bots:
                result += f"ID: {bot['bot_id']} | {bot['bot_name']} | {bot['status']}\n"
            result += "```"
            
            await message.reply(result, parse_mode=ParseMode.MARKDOWN)
        
        elif text.upper().startswith("ADD "):
            token = text[4:].strip()
            if not token:
                await message.reply("```\n❌ Format salah! Gunakan: ADD [TOKEN]\n```", parse_mode=ParseMode.MARKDOWN)
                return
            
            try:
                encrypted_token = self.encryption.encrypt_token(token)
                bot_name = token.split(":")[0] if ":" in token else "Unknown"
                
                await db.connection.execute(
                    """INSERT INTO bot_tokens (bot_name, token_encrypted, owner_id, status)
                       VALUES (?, ?, ?, 'active')""",
                    (bot_name, encrypted_token, message.from_user.id)
                )
                await db.connection.commit()
                
                await message.reply(f"```\n✅ Bot berhasil ditambahkan!\n\nNama: {bot_name}\nToken: ****{token[-8:]}\n```", parse_mode=ParseMode.MARKDOWN)
            except Exception as e:
                await message.reply(f"```\n❌ Error: {str(e)}\n```", parse_mode=ParseMode.MARKDOWN)
        
        elif text.upper().startswith("DELETE "):
            try:
                bot_id = int(text[7:].strip())
                await db.connection.execute("DELETE FROM bot_tokens WHERE bot_id = ?", (bot_id,))
                await db.connection.commit()
                await message.reply(f"```\n✅ Bot ID {bot_id} berhasil dihapus\n```", parse_mode=ParseMode.MARKDOWN)
            except (ValueError, IndexError):
                await message.reply("```\n❌ Format salah! Gunakan: DELETE [ID]\n```", parse_mode=ParseMode.MARKDOWN)
        else:
            await message.reply("```\n❌ Command tidak dikenali\n```", parse_mode=ParseMode.MARKDOWN)
