# systems.py — CX Checker supporting systems (codes / plans / invoices)
#
# Default plans:
#   PRO   — 7 days   — $10  — 13,000 credits
#   ELITE — 15 days  — $15  — 23,000 credits
#   AURA  — 30 days  — $25  — 43,000 credits
#   ROOT  — 60 days  — $50  — 100,000 credits

import os
import json
import time
import random
import string
from datetime import datetime

DB_FILE = "bot_db.json"
CODES_FILE = "codes.json"
PLANS_FILE = "plans.json"
INVOICES_FILE = "invoices.json"


def _load(f, default=None):
    if not os.path.exists(f):
        return default if default is not None else {}
    try:
        with open(f, "r", encoding="utf-8") as fp:
            return json.load(fp)
    except Exception:
        return default if default is not None else {}


def _save(f, data):
    try:
        with open(f, "w", encoding="utf-8") as fp:
            json.dump(data, fp, indent=2, default=str)
    except Exception:
        pass


# ────────────────────────────────────────────────────────────────────────
# INVOICES
# ────────────────────────────────────────────────────────────────────────
def load_invoices():
    return _load(INVOICES_FILE, {})


def save_invoices(i):
    _save(INVOICES_FILE, i)


def new_invoice(uid, plan_key, plan_data, kind="redeem", code=None):
    invs = load_invoices()
    inv_id = "INV-" + str(int(time.time())) + "-" + "".join(
        random.choices(string.ascii_uppercase + string.digits, k=4))
    inv = {
        "id": inv_id,
        "user_id": uid,
        "plan": plan_key,
        "plan_name": plan_data.get("name", plan_key),
        "days": plan_data.get("days", 0),
        "price": plan_data.get("price", "N/A"),
        "kind": kind,
        "code_masked": (code[:4] + "****" + code[-2:]) if code else None,
        "created": time.time(),
    }
    invs[inv_id] = inv
    save_invoices(invs)
    return inv


def fmt_invoice(inv, username=None):
    user_ref = f"@{username}" if username else f"<code>{inv['user_id']}</code>"
    lines = [
        "🧾 <b>INVOICE</b>",
        "━━━━━━━━━━━━━━━━",
        f"<b>ID:</b> <code>{inv['id']}</code>",
        f"<b>User:</b> {user_ref}",
        f"<b>Plan:</b> {inv['plan_name']}",
        f"<b>Duration:</b> {inv['days']} days",
        f"<b>Price:</b> {inv['price']}",
        f"<b>Type:</b> {inv['kind'].upper()}",
    ]
    if inv.get("code_masked"):
        lines.append(f"<b>Code:</b> <code>{inv['code_masked']}</code>")
    lines.append(
        f"<b>Date:</b> {datetime.fromtimestamp(inv['created']).strftime('%Y-%m-%d %H:%M')}")
    lines.append("━━━━━━━━━━━━━━━━")
    return "\n".join(lines)


# ────────────────────────────────────────────────────────────────────────
# CODES
# ────────────────────────────────────────────────────────────────────────
def load_codes():
    return _load(CODES_FILE, {})


def save_codes(c):
    _save(CODES_FILE, c)


# ────────────────────────────────────────────────────────────────────────
# PLANS
# ────────────────────────────────────────────────────────────────────────
def load_plans():
    plans = _load(PLANS_FILE, None)
    if not plans:
        plans = {
            "pro": {
                "name": "PRO", "days": 7, "price": "$10",
                "credits": "13,000", "stock": -1,
            },
            "elite": {
                "name": "ELITE", "days": 15, "price": "$15",
                "credits": "23,000", "stock": -1,
            },
            "aura": {
                "name": "AURA", "days": 30, "price": "$25",
                "credits": "43,000", "stock": -1,
            },
            "root": {
                "name": "ROOT", "days": 60, "price": "$50",
                "credits": "100,000", "stock": -1,
            },
        }
        _save(PLANS_FILE, plans)
    return plans


def save_plans(p):
    _save(PLANS_FILE, p)


# ────────────────────────────────────────────────────────────────────────
# CODE GENERATOR
# ────────────────────────────────────────────────────────────────────────
def gen_code(plan_key, days, count=1, hours=0, amount=0, target_user=None):
    """
    Generates codes.
      plan_key: name of plan (pro / elite / aura / root)
      days/hours: duration
      amount: credits
      target_user: lock a code to a single UID
    """
    codes = load_codes()
    generated = []
    for _ in range(count):
        code = "BOT-" + "".join(
            random.choices(string.ascii_uppercase + string.digits, k=10))
        while code in codes:
            code = "BOT-" + "".join(
                random.choices(string.ascii_uppercase + string.digits, k=10))
        codes[code] = {
            "plan": plan_key,
            "days": days,
            "hours": hours,
            "amount": amount,
            "used_by": None,
            "target_user": target_user,
            "created": time.time(),
        }
        generated.append(code)
    save_codes(codes)
    return generated