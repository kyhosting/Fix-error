import aiosqlite
import os
import json
from datetime import datetime, timedelta
from .logger import get_logger

logger = get_logger("database")

DB_PATH = "db/data.db"

class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.connection = None
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    async def connect(self):
        self.connection = await aiosqlite.connect(self.db_path)
        self.connection.row_factory = aiosqlite.Row
        await self.connection.execute("PRAGMA journal_mode=WAL")
        await self.connection.execute("PRAGMA foreign_keys=ON")
        await self.init_tables()
        logger.info("Database connected successfully")
    
    async def close(self):
        if self.connection:
            await self.connection.close()
    
    async def init_tables(self):
        await self.connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                role TEXT DEFAULT 'user' CHECK (role IN ('user', 'vip', 'vvip', 'owner')),
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expired_at TIMESTAMP NULL,
                joined_group INTEGER DEFAULT 0 CHECK (joined_group IN (0, 1)),
                status TEXT DEFAULT 'active' CHECK (status IN ('active', 'banned', 'pending')),
                daily_limit INTEGER DEFAULT 10,
                daily_used INTEGER DEFAULT 0,
                total_requests INTEGER DEFAULT 0,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS redeem_codes (
                code TEXT PRIMARY KEY,
                role TEXT CHECK (role IN ('vip', 'vvip')),
                days INTEGER,
                max_use INTEGER,
                used_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expire_at TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT
            );
            
            CREATE TABLE IF NOT EXISTS user_sessions (
                user_id INTEGER PRIMARY KEY,
                mode TEXT,
                step INTEGER DEFAULT 0,
                data TEXT,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(telegram_id) ON DELETE CASCADE
            );
            
            CREATE TABLE IF NOT EXISTS bot_tokens (
                bot_id INTEGER PRIMARY KEY AUTOINCREMENT,
                bot_name TEXT,
                token_encrypted TEXT,
                owner_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active' CHECK (status IN ('active', 'inactive'))
            );
            
            CREATE TABLE IF NOT EXISTS user_verification (
                user_id INTEGER PRIMARY KEY,
                joined_group1 INTEGER DEFAULT 0,
                joined_group2 INTEGER DEFAULT 0,
                status TEXT DEFAULT 'pending',
                verified_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(telegram_id) ON DELETE CASCADE
            );
        """)
        await self.connection.commit()
    
    async def get_user(self, user_id: int):
        cursor = await self.connection.execute(
            "SELECT * FROM users WHERE telegram_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
    
    async def create_or_update_user(self, user_id: int, username: str = None, first_name: str = None):
        user = await self.get_user(user_id)
        if user:
            await self.connection.execute(
                """UPDATE users SET username = ?, first_name = ?, last_activity = ?
                   WHERE telegram_id = ?""",
                (username, first_name, datetime.now().isoformat(), user_id)
            )
        else:
            await self.connection.execute(
                """INSERT INTO users (telegram_id, username, first_name, role, daily_limit)
                   VALUES (?, ?, ?, 'user', 10)""",
                (user_id, username, first_name)
            )
        await self.connection.commit()
        return await self.get_user(user_id)
    
    async def update_user_role(self, user_id: int, role: str, days: int = 0):
        expired_at = None
        daily_limit = 10
        
        if role == 'vip':
            expired_at = (datetime.now() + timedelta(days=days)).isoformat()
            daily_limit = 50
        elif role == 'vvip':
            expired_at = (datetime.now() + timedelta(days=days)).isoformat()
            daily_limit = 100
        elif role == 'owner':
            daily_limit = 9999
        
        await self.connection.execute(
            """UPDATE users SET role = ?, expired_at = ?, daily_limit = ?
               WHERE telegram_id = ?""",
            (role, expired_at, daily_limit, user_id)
        )
        await self.connection.commit()
    
    async def update_user_verification(self, user_id: int, joined_group1: bool, joined_group2: bool):
        status = 'verified' if (joined_group1 and joined_group2) else 'pending'
        verified_at = datetime.now().isoformat() if status == 'verified' else None
        
        await self.connection.execute(
            """INSERT OR REPLACE INTO user_verification 
               (user_id, joined_group1, joined_group2, status, verified_at)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, int(joined_group1), int(joined_group2), status, verified_at)
        )
        
        await self.connection.execute(
            "UPDATE users SET joined_group = ? WHERE telegram_id = ?",
            (1 if status == 'verified' else 0, user_id)
        )
        await self.connection.commit()
    
    async def get_user_verification(self, user_id: int):
        cursor = await self.connection.execute(
            "SELECT * FROM user_verification WHERE user_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
    
    async def increment_user_usage(self, user_id: int):
        await self.connection.execute(
            """UPDATE users SET daily_used = daily_used + 1, total_requests = total_requests + 1
               WHERE telegram_id = ?""",
            (user_id,)
        )
        await self.connection.commit()
    
    async def reset_daily_usage(self, user_id: int = None):
        if user_id:
            await self.connection.execute(
                "UPDATE users SET daily_used = 0 WHERE telegram_id = ?",
                (user_id,)
            )
        else:
            await self.connection.execute("UPDATE users SET daily_used = 0")
        await self.connection.commit()
    
    async def ban_user(self, user_id: int, banned: bool = True):
        status = 'banned' if banned else 'active'
        await self.connection.execute(
            "UPDATE users SET status = ? WHERE telegram_id = ?",
            (status, user_id)
        )
        await self.connection.commit()
    
    async def create_redeem_code(self, code: str, role: str, days: int, max_use: int, expire_days: int):
        expire_at = (datetime.now() + timedelta(days=expire_days)).isoformat()
        await self.connection.execute(
            """INSERT INTO redeem_codes (code, role, days, max_use, expire_at)
               VALUES (?, ?, ?, ?, ?)""",
            (code, role, days, max_use, expire_at)
        )
        await self.connection.commit()
    
    async def get_redeem_code(self, code: str):
        cursor = await self.connection.execute(
            "SELECT * FROM redeem_codes WHERE code = ?", (code,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None
    
    async def use_redeem_code(self, code: str, user_id: int):
        redeem = await self.get_redeem_code(code)
        if not redeem:
            return {"success": False, "message": "Kode tidak ditemukan"}
        
        if redeem['used_count'] >= redeem['max_use']:
            return {"success": False, "message": "Kode sudah habis digunakan"}
        
        expire_at = datetime.fromisoformat(redeem['expire_at']) if redeem['expire_at'] else None
        if expire_at and expire_at < datetime.now():
            return {"success": False, "message": "Kode sudah expired"}
        
        await self.connection.execute(
            "UPDATE redeem_codes SET used_count = used_count + 1 WHERE code = ?",
            (code,)
        )
        
        await self.update_user_role(user_id, redeem['role'], redeem['days'])
        await self.connection.commit()
        
        return {
            "success": True,
            "type": redeem['role'],
            "duration": redeem['days']
        }
    
    async def get_all_redeem_codes(self):
        cursor = await self.connection.execute("SELECT * FROM redeem_codes ORDER BY created_at DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
    
    async def get_all_users(self):
        cursor = await self.connection.execute("SELECT * FROM users ORDER BY joined_at DESC")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
    
    async def log_action(self, user_id: int, action: str, details: dict = None):
        details_json = json.dumps(details) if details else None
        await self.connection.execute(
            "INSERT INTO logs (user_id, action, details) VALUES (?, ?, ?)",
            (user_id, action, details_json)
        )
        await self.connection.commit()
    
    async def get_session(self, user_id: int):
        cursor = await self.connection.execute(
            "SELECT * FROM user_sessions WHERE user_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        if row:
            session = dict(row)
            if session.get('data'):
                session['data'] = json.loads(session['data'])
            return session
        return None
    
    async def save_session(self, user_id: int, mode: str, step: int = 0, data: dict = None):
        data_json = json.dumps(data) if data else None
        await self.connection.execute(
            """INSERT OR REPLACE INTO user_sessions (user_id, mode, step, data, last_activity)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, mode, step, data_json, datetime.now().isoformat())
        )
        await self.connection.commit()
    
    async def clear_session(self, user_id: int):
        await self.connection.execute(
            "DELETE FROM user_sessions WHERE user_id = ?", (user_id,)
        )
        await self.connection.commit()
    
    async def check_expired_users(self):
        now = datetime.now().isoformat()
        cursor = await self.connection.execute(
            """SELECT telegram_id FROM users 
               WHERE expired_at IS NOT NULL AND expired_at < ? AND role IN ('vip', 'vvip')""",
            (now,)
        )
        rows = await cursor.fetchall()
        
        for row in rows:
            user_id = row[0]
            await self.connection.execute(
                "UPDATE users SET role = 'user', expired_at = NULL, daily_limit = 10 WHERE telegram_id = ?",
                (user_id,)
            )
        
        await self.connection.commit()
        return [row[0] for row in rows]
    
    async def get_statistics(self):
        stats = {}
        
        cursor = await self.connection.execute("SELECT COUNT(*) FROM users")
        stats['total_users'] = (await cursor.fetchone())[0]
        
        cursor = await self.connection.execute("SELECT COUNT(*) FROM users WHERE role = 'vip'")
        stats['vip_users'] = (await cursor.fetchone())[0]
        
        cursor = await self.connection.execute("SELECT COUNT(*) FROM users WHERE role = 'vvip'")
        stats['vvip_users'] = (await cursor.fetchone())[0]
        
        cursor = await self.connection.execute("SELECT COUNT(*) FROM redeem_codes")
        stats['total_codes'] = (await cursor.fetchone())[0]
        
        cursor = await self.connection.execute("SELECT SUM(total_requests) FROM users")
        stats['total_requests'] = (await cursor.fetchone())[0] or 0
        
        return stats

_db_instance = None

async def get_db() -> Database:
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
        await _db_instance.connect()
    return _db_instance
