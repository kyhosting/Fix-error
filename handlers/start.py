from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ParseMode
from datetime import datetime
import config
from core.database import get_db
from utils.keyboards import keyboards
from utils.helpers import helpers

class StartHandler:
    def __init__(self, app: Client):
        self.app = app
        self.register_handlers()
    
    def register_handlers(self):
        @self.app.on_message(filters.command("start") & filters.private)
        async def start_command(client: Client, message: Message):
            await self.handle_start(client, message)
    
    async def handle_start(self, client: Client, message: Message):
        user_id = message.from_user.id
        username = message.from_user.username or ""
        first_name = message.from_user.first_name or ""
        last_name = message.from_user.last_name or ""
        
        db = await get_db()
        user = await db.create_or_update_user(user_id, username, first_name)
        
        if config.is_owner(user_id):
            await db.update_user_role(user_id, 'owner')
            user = await db.get_user(user_id)
        
        verification = await db.get_user_verification(user_id)
        is_verified = verification and verification.get('status') == 'verified'
        
        if not is_verified and not config.is_owner(user_id):
            await self.send_verification_message(message)
            return
        
        display_name = helpers.get_user_display_name(first_name, last_name, username)
        
        role = "Reguler"
        expired_at = "—"
        limit_remaining = config.FREE_DAILY_LIMIT
        total_requests = 0
        verification_status = "Belum Terverifikasi"
        
        if config.is_owner(user_id):
            role = "OWNER"
            limit_remaining = "∞"
            verification_status = "BYPASS (Owner)"
        elif user:
            user_role = user.get('role', 'user')
            total_requests = user.get('total_requests', 0)
            daily_limit = user.get('daily_limit', config.FREE_DAILY_LIMIT)
            daily_used = user.get('daily_used', 0)
            limit_remaining = max(0, daily_limit - daily_used)
            
            if user_role == 'vvip':
                role = "VVIP"
                expired_at = helpers.format_remaining_time(user.get('expired_at'))
            elif user_role == 'vip':
                role = "VIP"
                expired_at = helpers.format_remaining_time(user.get('expired_at'))
            else:
                role = "Reguler"
            
            if is_verified:
                verification_status = "Terverifikasi ✅"
            else:
                verification_status = "Belum Terverifikasi ❌"
        
        welcome_text = f"""```
🎌  KIFZL DEV BOT
(BY @KIFZLDEV)
───────────────────────────────────────

"KONNICHIWA, WATASHI WA KIFZL_BOT DESU"
Saya siap bantu convert file & management kontak.
✦ Created by: @KIFZLDEV

───────────────────────────────────────
📍 STATUS AKUN
───────────────────────────────────────
• NAMA          : {display_name}
• ID            : {user_id}
• ROLE          : {role}
• VERIFIKASI    : {verification_status}
• MASA AKTIF    : {expired_at}
• LIMIT HARIAN  : {limit_remaining}
• TOTAL OPERASI : {total_requests}

───────────────────────────────────────
⚡ FITUR UTAMA
───────────────────────────────────────
🜲 STATUS               — Cek akses
🜲 MSG → TXT            — Convert
🜲 TXT → VCF            — Convert
🜲 VCF → TXT            — Ekstrak
🜲 CREATE ADM & NAVY    — Buat kontak admin/navy
🜲 RAPIKAN TXT          — Bersihkan format
🜲 XLS → VCF            — Convert XLS
🜲 GABUNG FILE          — Gabungkan
🜲 HITUNG KONTAK        — Hitung kontak
🜲 CEK NAMA KONTAK      — Validasi nama
🜲 SPLIT FILE           — Bagi file
🎁 REDEEM CODE          — Aktivasi

───────────────────────────────────────
```"""
        
        keyboard = keyboards.get_start_keyboard(user.get('role', 'user') if user else 'user', user_id)
        
        try:
            photos = await message.from_user.get_profile_photos(limit=1)
            if photos and photos.total_count > 0:
                await message.reply_photo(
                    photo=photos.photos[0][0].file_id,
                    caption=welcome_text,
                    reply_markup=keyboard
                )
            else:
                await message.reply(welcome_text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        except Exception:
            await message.reply(welcome_text, reply_markup=keyboard, parse_mode=ParseMode.MARKDOWN)
        
        await db.log_action(user_id, "start", {"verified": True})
    
    async def send_verification_message(self, message: Message):
        user_name = message.from_user.first_name or message.from_user.username or "User"
        group1 = config.REQUIRED_GROUPS[0]
        group2 = config.REQUIRED_GROUPS[1]
        
        text = f"""```
⚠️ VERIFIKASI REQUIRED
───────────────────────────────────────

Hai {user_name}! 👋

Untuk menggunakan bot ini, kamu perlu
bergabung ke grup berikut:

🜲 {group1['name']}
🜲 {group2['name']}

Setelah join kedua grup, tekan tombol
"🜲 Verifikasi Ulang 🜲" di bawah ini

───────────────────────────────────────
```"""
        
        inline_kb = keyboards.get_verification_inline(group1['link'], group2['link'])
        
        await message.reply(text, reply_markup=inline_kb, parse_mode=ParseMode.MARKDOWN)
        
        db = await get_db()
        await db.log_action(message.from_user.id, "start", {"verified": False})
