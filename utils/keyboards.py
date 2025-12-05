from pyrogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
import config

class KeyboardManager:
    @staticmethod
    def get_main_menu(user_role: str, user_id: int = 0) -> ReplyKeyboardMarkup:
        buttons = [
            [KeyboardButton("📨 MSG TO TXT"), KeyboardButton("🏷️ TXT to VCF")],
            [KeyboardButton("♻️ VCF to TXT"), KeyboardButton("📊 XLS TO VCF")],
            [KeyboardButton("🧹 RAPIKAN TXT"), KeyboardButton("🗄️ GABUNG FILE")],
            [KeyboardButton("🔢 HITUNG KONTAK"), KeyboardButton("🔍 CEK NAMA")],
            [KeyboardButton("✂️ SPLIT FILE"), KeyboardButton("📨 CREATE ADMIN & NAVY")],
            [KeyboardButton("📊 STATUS"), KeyboardButton("🎁 REDEEM")]
        ]
        
        if user_role == "owner" or config.is_owner(user_id):
            buttons.append([KeyboardButton("👑 OWNER PANEL")])
        
        buttons.append([KeyboardButton("🔙 MENU UTAMA")])
        
        return ReplyKeyboardMarkup(buttons, resize_keyboard=True)
    
    @staticmethod
    def get_start_keyboard(user_role: str, user_id: int = 0) -> ReplyKeyboardMarkup:
        if config.is_owner(user_id):
            buttons = [
                [KeyboardButton("🔷 Menu Utama 🔷")],
                [KeyboardButton("📊 Monitoring Bot"), KeyboardButton("🔧 Maintenance")],
                [KeyboardButton("👥 Manajemen Grup"), KeyboardButton("👑 OWNER PANEL")],
                [KeyboardButton("⚙️ Pengaturan"), KeyboardButton("🛡️ Sistem Bot")]
            ]
        else:
            buttons = [
                [KeyboardButton("🔷 Menu Utama 🔷")],
                [KeyboardButton("⭐ VIP"), KeyboardButton("💎 VVIP")],
                [KeyboardButton("🎁 REDEEM"), KeyboardButton("👤 Profil")]
            ]
        
        return ReplyKeyboardMarkup(buttons, resize_keyboard=True)
    
    @staticmethod
    def get_cancel_keyboard() -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup(
            [[KeyboardButton("❌ BATAL ❌")]],
            resize_keyboard=True
        )
    
    @staticmethod
    def get_done_cancel_keyboard() -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup(
            [
                [KeyboardButton("✅ SELESAI ✅")],
                [KeyboardButton("❌ BATAL ❌")]
            ],
            resize_keyboard=True
        )
    
    @staticmethod
    def get_split_mode_keyboard() -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup(
            [
                [KeyboardButton("PER KONTAK"), KeyboardButton("PER BAGIAN")],
                [KeyboardButton("❌ BATAL ❌")]
            ],
            resize_keyboard=True
        )
    
    @staticmethod
    def get_admin_navy_mode_keyboard() -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup(
            [
                [KeyboardButton("MODE A - GUIDED")],
                [KeyboardButton("MODE B - AUTO PARSE")],
                [KeyboardButton("MODE C - MINIMAL")],
                [KeyboardButton("❌ BATAL ❌")]
            ],
            resize_keyboard=True
        )
    
    @staticmethod
    def get_owner_panel_keyboard() -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup(
            [
                [KeyboardButton("📊 BOT STATS"), KeyboardButton("👥 USER LIST")],
                [KeyboardButton("🎁 MANAGE CODES"), KeyboardButton("🚫 BAN/UNBAN")],
                [KeyboardButton("📢 BROADCAST"), KeyboardButton("🤖 MULTI BOT")],
                [KeyboardButton("🔙 MENU UTAMA")]
            ],
            resize_keyboard=True
        )
    
    @staticmethod
    def get_verification_inline(group1_link: str, group2_link: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("🔷 Join Grup 1 🔷", url=group1_link)],
            [InlineKeyboardButton("🔷 Join Grup 2 🔷", url=group2_link)],
            [InlineKeyboardButton("🔷 Verifikasi Ulang 🔷", callback_data="verify_membership")]
        ])
    
    @staticmethod
    def get_confirm_inline(action: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ Ya", callback_data=f"confirm_{action}"),
                InlineKeyboardButton("❌ Tidak", callback_data=f"cancel_{action}")
            ]
        ])

keyboards = KeyboardManager()
