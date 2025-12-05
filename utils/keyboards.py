from pyrogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
import config

class KeyboardManager:
    @staticmethod
    def get_start_keyboard(user_role: str, user_id: int = 0) -> ReplyKeyboardMarkup:
        if config.is_owner(user_id):
            buttons = [
                [KeyboardButton("🜲 Menu Utama 🜲")],
                [KeyboardButton("🜲 Monitoring Bot 🜲"), KeyboardButton("🜲 Maintenance 🜲")],
                [KeyboardButton("🜲 Manajemen Grup 🜲"), KeyboardButton("🜲 Owner Panel 🜲")],
                [KeyboardButton("🜲 Pengaturan Grup 🜲"), KeyboardButton("🜲 Sistem Bot 🜲")]
            ]
        else:
            buttons = [
                [KeyboardButton("🜲 Menu Utama 🜲")],
                [KeyboardButton("🜲 VIP 🜲"), KeyboardButton("🜲 VVIP 🜲")],
                [KeyboardButton("🜲 Redeem 🜲"), KeyboardButton("🜲 Profil 🜲")]
            ]
        
        return ReplyKeyboardMarkup(buttons, resize_keyboard=True)
    
    @staticmethod
    def get_main_menu(user_role: str, user_id: int = 0) -> ReplyKeyboardMarkup:
        if config.is_owner(user_id):
            buttons = [
                [KeyboardButton("🜲 MSG TO TXT 🜲"), KeyboardButton("🜲 TXT TO VCF 🜲")],
                [KeyboardButton("🜲 VCF TO TXT 🜲"), KeyboardButton("🜲 XLS TO VCF 🜲")],
                [KeyboardButton("🜲 RAPIKAN TXT 🜲"), KeyboardButton("🜲 GABUNG FILE 🜲")],
                [KeyboardButton("🜲 HITUNG KONTAK 🜲"), KeyboardButton("🜲 CEK NAMA 🜲")],
                [KeyboardButton("🜲 SPLIT FILE 🜲"), KeyboardButton("🜲 CREATE ADM/NAVY 🜲")],
                [KeyboardButton("🜲 STATUS 🜲"), KeyboardButton("🜲 Redeem 🜲")],
                [KeyboardButton("🜲 Owner Panel 🜲"), KeyboardButton("🜲 Monitoring Bot 🜲")],
                [KeyboardButton("🔙 KEMBALI 🔙")]
            ]
        else:
            buttons = [
                [KeyboardButton("🜲 MSG TO TXT 🜲"), KeyboardButton("🜲 TXT TO VCF 🜲")],
                [KeyboardButton("🜲 VCF TO TXT 🜲"), KeyboardButton("🜲 XLS TO VCF 🜲")],
                [KeyboardButton("🜲 RAPIKAN TXT 🜲"), KeyboardButton("🜲 GABUNG FILE 🜲")],
                [KeyboardButton("🜲 HITUNG KONTAK 🜲"), KeyboardButton("🜲 CEK NAMA 🜲")],
                [KeyboardButton("🜲 SPLIT FILE 🜲"), KeyboardButton("🜲 CREATE ADM/NAVY 🜲")],
                [KeyboardButton("🜲 STATUS 🜲"), KeyboardButton("🜲 Redeem 🜲")],
                [KeyboardButton("🔙 KEMBALI 🔙")]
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
                [KeyboardButton("👥 LIHAT USERS")],
                [KeyboardButton("➕ TAMBAH USER"), KeyboardButton("✏️ EDIT USER")],
                [KeyboardButton("🎁 BUAT REDEEM"), KeyboardButton("📊 STATISTIK")],
                [KeyboardButton("🔙 KEMBALI")]
            ],
            resize_keyboard=True
        )
    
    @staticmethod
    def get_verification_inline(group1_link: str, group2_link: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("🜲 Join Grup 1 🜲", url=group1_link)],
            [InlineKeyboardButton("🜲 Join Grup 2 🜲", url=group2_link)],
            [InlineKeyboardButton("🜲 Verifikasi Ulang 🜲", callback_data="verify_membership")]
        ])
    
    @staticmethod
    def get_confirm_inline(action: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ Ya", callback_data=f"confirm_{action}"),
                InlineKeyboardButton("❌ Tidak", callback_data=f"cancel_{action}")
            ]
        ])
    
    @staticmethod
    def get_role_keyboard() -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup(
            [
                [KeyboardButton("FREE"), KeyboardButton("VIP")],
                [KeyboardButton("PREMIUM")],
                [KeyboardButton("❌ BATAL ❌")]
            ],
            resize_keyboard=True
        )
    
    @staticmethod
    def get_redeem_mode_keyboard() -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup(
            [
                [KeyboardButton("🎲 RANDOM"), KeyboardButton("✍️ CUSTOM")],
                [KeyboardButton("❌ BATAL ❌")]
            ],
            resize_keyboard=True
        )

keyboards = KeyboardManager()
