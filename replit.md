# KIFZL DEV BOT - Telegram Contact Converter

## Overview
Bot Telegram komprehensif menggunakan Pyrogram v2 dan SQLite yang mengkloning semua fungsionalitas dari proyek referensi Bot-Cv-V3. Bot memiliki fitur identik, UI/UX, dan template pesan.

## Architecture

### Core Components
- **bot.py** - Main entry point, Pyrogram client, message router
- **config.py** - Configuration management, environment variables
- **core/database.py** - SQLite database with async support (aiosqlite)
- **core/logger.py** - Logging setup
- **core/encryption.py** - AES-256 encryption for sensitive data
- **core/security.py** - Rate limiting, anti-flood protection
- **core/crash_handler.py** - Error handling and recovery

### Handlers
- **handlers/start.py** - /start command, welcome message
- **handlers/menu.py** - Main menu navigation
- **handlers/verify.py** - Group membership verification
- **handlers/status.py** - User status and profile
- **handlers/redeem.py** - Redeem code system
- **handlers/owner_panel.py** - Owner-only admin features

### File Processing (12 tools)
1. **txt_to_vcf.py** - Convert TXT to VCF contacts
2. **vcf_to_txt.py** - Convert VCF to TXT
3. **split_file.py** - Split files (6 step wizard)
4. **gabung_file.py** - Merge files
5. **create_admin_navy.py** - Create Admin/Navy VCF (3 modes)
6. **hitung_kontak.py** - Count contacts
7. **msg_to_txt.py** - Convert message to TXT
8. **rapikan_txt.py** - Clean TXT formatting
9. **xlsx_to_vcf.py** - Excel to VCF conversion
10. **cek_nama_kontak.py** - Check contact names

### Utilities
- **utils/keyboards.py** - Reply keyboard management
- **utils/sessions.py** - User session management
- **utils/file_utils.py** - File processing utilities
- **utils/helpers.py** - Helper functions

## Key Features

### Membership System
- **User** - Basic access (verification required)
- **VIP** - Premium features (7 days auto-grant after verification)
- **VVIP** - All features + higher limits
- **Owner** - Full admin access

### Security
- AES-256 encryption for sensitive data
- Rate limiting and anti-flood protection
- RBAC with role hierarchy

### Owner Features
- Bot statistics
- User management
- Redeem code management
- Ban/Unban users
- Broadcast messages
- Multi-bot management

## Required Environment Variables
```
TELEGRAM_API_ID - From my.telegram.org
TELEGRAM_API_HASH - From my.telegram.org
TELEGRAM_BOT_TOKEN - From @BotFather
```

## Recent Changes
- 2024-12-05: Initial implementation with all 12 file processing tools
- Pyrogram v2 framework with SQLite database
- Complete UI/UX matching reference project

## Running the Bot
The bot runs automatically via workflow. Requires:
1. TELEGRAM_API_ID
2. TELEGRAM_API_HASH
3. TELEGRAM_BOT_TOKEN

## Database Schema
Uses SQLite with tables:
- users
- redeem_codes
- user_verifications
- action_logs
- multi_bots
