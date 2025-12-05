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
        @self.app.on_message(filters.regex("^👑 OWNER PANEL$") & filters.private)
        async def owner_panel(client: Client, message: Message):
            await self.handle_owner_panel(client, message)
        
        @self.app.on_message(filters.regex("^📊 BOT STATS$") & filters.private)
        async def bot_stats(client: Client, message: Message):
            await self.handle_bot_stats(client, message)
        
        @self.app.on_message(filters.regex("^👥 USER LIST$") & filters.private)
        async def user_list(client: Client, message: Message):
            await self.handle_user_list(client, message)
        
        @self.app.on_message(filters.regex("^🎁 MANAGE CODES$") & filters.private)
        async def manage_codes(client: Client, message: Message):
            await self.handle_manage_codes(client, message)
        
        @self.app.on_message(filters.regex("^🚫 BAN/UNBAN$") & filters.private)
        async def ban_unban(client: Client, message: Message):
            await self.handle_ban_unban(client, message)
        
        @self.app.on_message(filters.regex("^📢 BROADCAST$") & filters.private)
        async def broadcast(client: Client, message: Message):
            await self.handle_broadcast(client, message)
        
        @self.app.on_message(filters.regex("^🤖 MULTI BOT$") & filters.private)
        async def multi_bot(client: Client, message: Message):
            await self.handle_multi_bot(client, message)
    
    async def check_owner(self, message: Message) -> bool:
        user_id = message.from_user.id
        if not config.is_owner(user_id):
            await message.reply("```\n❌ Akses ditolak! Hanya owner yang bisa mengakses fitur ini.\n```", parse_mode=ParseMode.MARKDOWN)
            return False
        return True
    
    async def handle_owner_panel(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        keyboard = keyboards.get_owner_panel_keyboard()
        
        text = """```
╔════════════════════════════════════╗
║          👑 OWNER PANEL            ║
╠════════════════════════════════════╣
║                                    ║
║  Pilih menu untuk mengelola bot   ║
║                                    ║
╚════════════════════════════════════╝
```"""
        
        await message.reply(text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_bot_stats(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        db = await get_db()
        stats = await db.get_statistics()
        
        text = f"""```
╔════════════════════════════════════╗
║           📊 BOT STATS             ║
╠════════════════════════════════════╣
║                                    ║
║  👥 Total Users: {stats['total_users']}
║  ⭐ VIP Users: {stats['vip_users']}
║  💎 VVIP Users: {stats['vvip_users']}
║                                    ║
║  🎁 Total Codes: {stats['total_codes']}
║  📈 Total Requests: {stats['total_requests']}
║                                    ║
╚════════════════════════════════════╝
```"""
        
        await message.reply(text, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_user_list(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        db = await get_db()
        users = await db.get_all_users()
        
        if not users:
            await message.reply("```\n❌ Belum ada user terdaftar\n```", parse_mode=ParseMode.MARKDOWN)
            return
        
        text = """```
╔════════════════════════════════════╗
║           👥 USER LIST             ║
╠════════════════════════════════════╣
"""
        
        for i, user in enumerate(users[:20], 1):
            role = helpers.format_role(user['role'])
            username = user.get('username', 'N/A') or 'N/A'
            text += f"║ {i}. @{username[:12]} - {role}\n"
        
        if len(users) > 20:
            text += f"║\n║ ... dan {len(users) - 20} user lainnya\n"
        
        text += "╚════════════════════════════════════╝\n```"
        
        await message.reply(text, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_manage_codes(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        sessions.create_session(message.from_user.id, "manage_codes", 1)
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
🎁 MANAGE REDEEM CODES
───────────────────────────────────────

Pilih aksi:
1. Ketik "CREATE VIP X Y Z" 
   (X=jumlah hari, Y=max use, Z=expire days)
   
2. Ketik "CREATE VVIP X Y Z"
   (X=jumlah hari, Y=max use, Z=expire days)

3. Ketik "LIST" untuk melihat kode aktif

4. Ketik "DELETE [KODE]" untuk hapus kode

Contoh: CREATE VIP 30 10 7
(VIP 30 hari, max 10x pakai, expire 7 hari)

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_ban_unban(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        sessions.create_session(message.from_user.id, "ban_unban", 1)
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
🚫 BAN/UNBAN USER
───────────────────────────────────────

Pilih aksi:
1. Ketik "BAN [USER_ID]" untuk ban user
2. Ketik "UNBAN [USER_ID]" untuk unban user

Contoh: BAN 123456789

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_broadcast(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        sessions.create_session(message.from_user.id, "broadcast", 1)
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
📢 BROADCAST MESSAGE
───────────────────────────────────────

Ketik pesan yang ingin di-broadcast
ke semua user.

Pesan akan dikirim dalam format Markdown.

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_multi_bot(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        sessions.create_session(message.from_user.id, "multi_bot", 1)
        
        cancel_kb = keyboards.get_cancel_keyboard()
        
        text = """```
🤖 MULTI BOT MANAGEMENT
───────────────────────────────────────

Pilih aksi:
1. Ketik "ADD [TOKEN]" untuk tambah bot
2. Ketik "LIST" untuk lihat daftar bot
3. Ketik "DELETE [ID]" untuk hapus bot

Token akan dienkripsi sebelum disimpan.

───────────────────────────────────────
```"""
        
        await message.reply(text, reply_markup=cancel_kb, parse_mode=ParseMode.MARKDOWN)
    
    async def process_manage_codes(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        text = message.text.strip().upper()
        db = await get_db()
        
        if text == "LIST":
            codes = await db.get_all_redeem_codes()
            if not codes:
                await message.reply("```\n❌ Belum ada kode redeem\n```")
                return
            
            result = "```\n🎁 DAFTAR KODE REDEEM\n───────────────────────────────────────\n"
            for code in codes[:10]:
                result += f"📦 {code['code']} | {code['role'].upper()} | {code['days']}d | {code['used_count']}/{code['max_use']}\n"
            result += "```"
            
            await message.reply(result, parse_mode=ParseMode.MARKDOWN)
        
        elif text.startswith("CREATE"):
            parts = text.split()
            if len(parts) < 5:
                await message.reply("```\n❌ Format salah! Gunakan: CREATE VIP/VVIP X Y Z\n```")
                return
            
            role = parts[1].lower()
            if role not in ['vip', 'vvip']:
                await message.reply("```\n❌ Role harus VIP atau VVIP\n```")
                return
            
            try:
                days = int(parts[2])
                max_use = int(parts[3])
                expire_days = int(parts[4])
            except ValueError:
                await message.reply("```\n❌ Parameter harus angka!\n```")
                return
            
            code = helpers.generate_code(8)
            await db.create_redeem_code(code, role, days, max_use, expire_days)
            
            result = f"""```
✅ KODE BERHASIL DIBUAT
───────────────────────────────────────

📦 Kode: {code}
⭐ Tipe: {role.upper()}
⏰ Durasi: {days} hari
👥 Max Use: {max_use}
📅 Expire: {expire_days} hari

───────────────────────────────────────
```"""
            
            await message.reply(result, parse_mode=ParseMode.MARKDOWN)
        
        elif text.startswith("DELETE"):
            parts = text.split()
            if len(parts) < 2:
                await message.reply("```\n❌ Format salah! Gunakan: DELETE [KODE]\n```")
                return
            
            code = parts[1]
            await message.reply(f"```\n✅ Kode {code} akan dihapus (fitur coming soon)\n```", parse_mode=ParseMode.MARKDOWN)
    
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
                await message.reply("```\n❌ Format salah! Gunakan: BAN [USER_ID]\n```")
        
        elif text.startswith("UNBAN "):
            try:
                user_id = int(text.split()[1])
                await db.ban_user(user_id, False)
                await message.reply(f"```\n✅ User {user_id} berhasil di-unban\n```", parse_mode=ParseMode.MARKDOWN)
            except (ValueError, IndexError):
                await message.reply("```\n❌ Format salah! Gunakan: UNBAN [USER_ID]\n```")
        else:
            await message.reply("```\n❌ Command tidak dikenali\n```")
    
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
        
        await message.reply(result, reply_markup=keyboard)
    
    async def process_multi_bot(self, client: Client, message: Message):
        if not await self.check_owner(message):
            return
        
        text = message.text.strip()
        db = await get_db()
        
        if text.upper() == "LIST":
            cursor = await db.connection.execute("SELECT * FROM bot_tokens ORDER BY created_at DESC")
            bots = await cursor.fetchall()
            
            if not bots:
                await message.reply("```\n❌ Belum ada bot terdaftar\n```")
                return
            
            result = "```\n🤖 DAFTAR BOT\n───────────────────────────────────────\n"
            for bot in bots:
                result += f"ID: {bot['bot_id']} | {bot['bot_name']} | {bot['status']}\n"
            result += "```"
            
            await message.reply(result, parse_mode=ParseMode.MARKDOWN)
        
        elif text.upper().startswith("ADD "):
            token = text[4:].strip()
            if not token:
                await message.reply("```\n❌ Format salah! Gunakan: ADD [TOKEN]\n```")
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
                await message.reply("```\n❌ Format salah! Gunakan: DELETE [ID]\n```")
        else:
            await message.reply("```\n❌ Command tidak dikenali\n```")
