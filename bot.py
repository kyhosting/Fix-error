import os
import sys
import asyncio
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pyrogram import Client, filters
from pyrogram.types import Message
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import config
from core.database import get_db
from core.logger import setup_logger, get_logger
from core.crash_handler import CrashHandler
from core.security import security

from utils.keyboards import keyboards
from utils.sessions import sessions

setup_logger()
logger = get_logger()

app = Client(
    name="kifzl_bot",
    api_id=config.TELEGRAM_API_ID,
    api_hash=config.TELEGRAM_API_HASH,
    bot_token=config.TELEGRAM_BOT_TOKEN,
    workdir="."
)

scheduler = AsyncIOScheduler()
crash_handler = CrashHandler()

class Handlers:
    start = None
    menu = None
    verify = None
    status = None
    redeem = None
    owner = None
    txt_to_vcf = None
    vcf_to_txt = None
    split_file = None
    gabung_file = None
    create_admin_navy = None
    hitung_kontak = None
    msg_to_txt = None
    rapikan_txt = None
    xlsx_to_vcf = None
    cek_nama_kontak = None

handlers = Handlers()

def register_handlers():
    from handlers.start import StartHandler
    from handlers.menu import MenuHandler
    from handlers.verify import VerifyHandler
    from handlers.status import StatusHandler
    from handlers.redeem import RedeemHandler
    from handlers.owner_panel import OwnerHandler
    from handlers.file_commands.txt_to_vcf import TxtToVcfHandler
    from handlers.file_commands.vcf_to_txt import VcfToTxtHandler
    from handlers.file_commands.split_file import SplitFileHandler
    from handlers.file_commands.gabung_file import GabungFileHandler
    from handlers.file_commands.create_admin_navy import CreateAdminNavyHandler
    from handlers.file_commands.hitung_kontak import HitungKontakHandler
    from handlers.file_commands.msg_to_txt import MsgToTxtHandler
    from handlers.file_commands.rapikan_txt import RapikanTxtHandler
    from handlers.file_commands.xlsx_to_vcf import XlsxToVcfHandler
    from handlers.file_commands.cek_nama_kontak import CekNamaKontakHandler
    
    handlers.start = StartHandler(app)
    handlers.menu = MenuHandler(app)
    handlers.verify = VerifyHandler(app)
    handlers.status = StatusHandler(app)
    handlers.redeem = RedeemHandler(app)
    handlers.owner = OwnerHandler(app)
    
    handlers.txt_to_vcf = TxtToVcfHandler(app)
    handlers.vcf_to_txt = VcfToTxtHandler(app)
    handlers.split_file = SplitFileHandler(app)
    handlers.gabung_file = GabungFileHandler(app)
    handlers.create_admin_navy = CreateAdminNavyHandler(app)
    handlers.hitung_kontak = HitungKontakHandler(app)
    handlers.msg_to_txt = MsgToTxtHandler(app)
    handlers.rapikan_txt = RapikanTxtHandler(app)
    handlers.xlsx_to_vcf = XlsxToVcfHandler(app)
    handlers.cek_nama_kontak = CekNamaKontakHandler(app)

@app.on_message(filters.private & ~filters.command("start"))
async def message_router(client: Client, message: Message):
    user_id = message.from_user.id
    
    db = await get_db()
    user = await db.get_user(user_id)
    
    if user and user.get('status') == 'banned':
        await message.reply("```\n❌ Akun Anda dibanned. Hubungi admin.\n```")
        return
    
    allowed, error_msg = security.check_rate_limit(user_id)
    if not allowed:
        await message.reply(f"```\n❌ {error_msg}\n```")
        return
    
    session = sessions.get_session(user_id)
    
    if session:
        mode = session.get("mode")
        
        if mode == "txt_to_vcf" and handlers.txt_to_vcf:
            await handlers.txt_to_vcf.process_step(client, message)
            return
        elif mode == "vcf_to_txt" and handlers.vcf_to_txt:
            await handlers.vcf_to_txt.process_step(client, message)
            return
        elif mode == "split_file" and handlers.split_file:
            await handlers.split_file.process_step(client, message)
            return
        elif mode == "gabung_file" and handlers.gabung_file:
            await handlers.gabung_file.process_step(client, message)
            return
        elif mode == "create_admin_navy" and handlers.create_admin_navy:
            await handlers.create_admin_navy.process_step(client, message)
            return
        elif mode == "hitung_kontak" and handlers.hitung_kontak:
            await handlers.hitung_kontak.process_step(client, message)
            return
        elif mode == "msg_to_txt" and handlers.msg_to_txt:
            await handlers.msg_to_txt.process_step(client, message)
            return
        elif mode == "rapikan_txt" and handlers.rapikan_txt:
            await handlers.rapikan_txt.process_step(client, message)
            return
        elif mode == "xlsx_to_vcf" and handlers.xlsx_to_vcf:
            await handlers.xlsx_to_vcf.process_step(client, message)
            return
        elif mode == "cek_nama_kontak" and handlers.cek_nama_kontak:
            await handlers.cek_nama_kontak.process_step(client, message)
            return
        elif mode == "redeem" and handlers.redeem:
            await handlers.redeem.process_redeem_code(client, message)
            return
        elif mode == "manage_codes" and handlers.owner:
            await handlers.owner.process_manage_codes(client, message)
            return
        elif mode == "ban_unban" and handlers.owner:
            await handlers.owner.process_ban_unban(client, message)
            return
        elif mode == "broadcast" and handlers.owner:
            await handlers.owner.process_broadcast(client, message)
            return
        elif mode == "multi_bot" and handlers.owner:
            await handlers.owner.process_multi_bot(client, message)
            return

async def check_expired_memberships():
    try:
        db = await get_db()
        expired_users = await db.check_expired_users()
        if expired_users:
            logger.info(f"Expired {len(expired_users)} user memberships")
    except Exception as e:
        logger.error(f"Error checking expired memberships: {e}")

async def reset_daily_limits():
    try:
        db = await get_db()
        await db.reset_daily_usage()
        logger.info("Daily limits reset for all users")
    except Exception as e:
        logger.error(f"Error resetting daily limits: {e}")

def setup_scheduler():
    scheduler.add_job(check_expired_memberships, 'interval', hours=1)
    scheduler.add_job(reset_daily_limits, 'cron', hour=0, minute=0)
    scheduler.start()
    logger.info("Scheduler started")

async def main():
    logger.info("Starting KIFZL DEV BOT...")
    
    db = await get_db()
    logger.info("Database connected")
    
    register_handlers()
    logger.info("Handlers registered")
    
    setup_scheduler()
    
    crash_handler.client = app
    crash_handler.owner_id = config.OWNER_ID
    
    try:
        logger.info(f"Bot starting... Owner ID: {config.OWNER_ID}")
        await app.start()
        logger.info("Bot started successfully!")
        
        me = await app.get_me()
        logger.info(f"Bot: @{me.username}")
        
        await asyncio.Event().wait()
        
    except Exception as e:
        await crash_handler.handle_error(e, "main")
        raise
    finally:
        scheduler.shutdown()
        await app.stop()
        logger.info("Bot stopped")

if __name__ == "__main__":
    asyncio.run(main())
