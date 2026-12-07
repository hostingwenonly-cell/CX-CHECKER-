# verify_system.py — Easy join verification
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

FEEDBACK_CHANNEL_ID = -1004414183012
LOG_GROUP_ID        = -1003833027281

VERIFY_CHANNEL_ID = FEEDBACK_CHANNEL_ID
VERIFY_GROUP_ID   = LOG_GROUP_ID

VERIFY_CHANNEL_URL = "https://t.me/p_r_v_l_f_s"
VERIFY_GROUP_URL   = "https://t.me/Blacklistedcarder0"

OWNER_ID = 8685134338
ADMIN_IDS = {8685134338}

def _is_admin(uid):
    return uid in ADMIN_IDS

async def _is_member(ctx, chat_id, user_id):
    try:
        m = await ctx.bot.get_chat_member(chat_id, user_id)
        return getattr(m, "status", "") in ("member", "administrator", "creator")
    except Exception as e:
        print(f"[VERIFY_ERR {chat_id}] {e}")
        return True # Fail open so users aren't locked out if bot is not admin

def _verify_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Join Channel", url=VERIFY_CHANNEL_URL)],
        [InlineKeyboardButton("👥 Join Group", url=VERIFY_GROUP_URL)],
        [InlineKeyboardButton("✅ Verified — Continue", callback_data="verify_check")],
    ])

def get_verify_msg():
    return (
        '<tg-emoji emoji-id="6174632717750115359">❓</tg-emoji> <b>Aᴄᴄᴇss Rᴇsᴛʀɪᴄᴛᴇᴅ</b>\n'
        '<tg-emoji emoji-id="5116151848855667552">🚫</tg-emoji>\n\n'
        '<tg-emoji emoji-id="6124902618574625426">👑</tg-emoji> <b>Tᴏ Usᴇ Tʜɪs Bᴏᴛ Yᴏᴜ Mᴜsᴛ Bᴇ Nᴇᴇᴅ ᴛᴏ Jᴏɪɴ Oᴜʀ </b>\n'
        '<b>Cʜᴀɴɴᴇʟ & Gʀᴏᴜᴘ Cʜᴀᴛ.</b>\n\n'
        '<tg-emoji emoji-id="4904845878868575100">😇</tg-emoji> <b>Cʟɪᴄᴋ Vᴇʀɪғʏ Aғᴛᴇʀ Jᴏɪɴɪɴɢ.</b>'
    )

async def check_user_verified(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> bool:
    u = update.effective_user
    if _is_admin(u.id): return True
        
    a = await _is_member(ctx, VERIFY_CHANNEL_ID, u.id)
    b = await _is_member(ctx, VERIFY_GROUP_ID, u.id)
    
    return a and b

async def _save_verified(uid):
    try:
        from whoo import set_verified
        set_verified(uid, True)
    except ImportError:
        pass

async def cb_verify(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    ok = await check_user_verified(update, ctx)
    if ok:
        await _save_verified(update.effective_user.id)
        try:
            await q.message.edit_text(
                "✅ <b><i>Verified!</i></b>\n<i>Send /start to continue.</i>",
                parse_mode="HTML")
        except Exception: 
            pass
    else:
        try:
            await q.message.edit_text(get_verify_msg(), parse_mode="HTML",
                                      reply_markup=_verify_kb(),
                                      disable_web_page_preview=True)
        except Exception: 
            pass

async def require_verified(update: Update, ctx: ContextTypes.DEFAULT_TYPE, safe_send_func) -> bool:
    u = update.effective_user
    if _is_admin(u.id): return True
        
    try:
        from whoo import is_verified
        if is_verified(u.id): return True
    except ImportError:
        pass
        
    ok = await check_user_verified(update, ctx)
    if ok:
        await _save_verified(u.id)
        return True
        
    await safe_send_func(update.message, get_verify_msg(), parse_mode="HTML",
                         reply_markup=_verify_kb(), disable_web_page_preview=True)
    return False