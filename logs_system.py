# logs_system.py — CX Checker logs
# • build_custom_log   : CX Checker | Admin result (no price, resp -, card 👑)
# • build_mass_custom  : [𐓷] per-card block
# • build_mass_result_file : hits first, then declined, then error
# • build_mass_progress, build_channel_hit_log, append_raw_block, mask_card, esc

import json

VALID_ID = "5084974483685507801"

_E_KEYS = (
    "bolt","check","cross","star","gem","globe","user","hourglass",
    "loading","bank","gift","rocket","chat","warn","stop","refresh",
    "link","cc","gate","price","bin_info","visa","master","amex",
    "type","level","country","checked_by",
)
_L_E = {k: VALID_ID for k in _E_KEYS}
_L_R = dict(_L_E)
USE_PREMIUM_EMOJI = True


def _pe(eid, fallback):
    if not USE_PREMIUM_EMOJI:
        return fallback
    if not eid:
        return fallback
    s = str(eid)
    if not s.isdigit() or len(s) < 10:
        return fallback
    return f'<tg-emoji emoji-id="{s}">{fallback}</tg-emoji>'


def _E(name, fallback="⚡"):
    return _pe(_L_E.get(name), fallback)


def _R(name, fallback="💳"):
    return _pe(_L_R.get(name), fallback)


def esc(s):
    if s is None:
        return ""
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def mask_card(card):
    if not card:
        return "N/A"
    parts = str(card).split("|")
    pan = parts[0] if parts else ""
    if len(pan) >= 10:
        pan_m = pan[:6] + "*" * (len(pan) - 10) + pan[-4:]
    else:
        pan_m = pan
    if len(parts) >= 4:
        return f"{pan_m}|{parts[1]}|{parts[2]}|{'*' * len(parts[3])}"
    return pan_m


def _status_line(status):
    s = (status or "").lower()
    if s == "charged":  return f"Charged {_E('gem','💎')}"
    if s == "approved": return f"Approved {_E('star','🔥')}"
    if s == "declined": return f"Declined {_E('cross','❌')}"
    if s == "error":    return f"Error {_E('warn','⚠️')}"
    return (status or "Error").capitalize()


def _status_tag(outcome):
    s = (outcome or "").lower()
    if s == "charged":  return "CHARGED"
    if s == "approved": return "APPROVED"
    if s == "declined": return "DECLINED"
    if s == "error":    return "ERROR"
    return (outcome or "ERROR").upper()


def _pretty_raw(raw, max_len=800):
    if raw is None:
        return ""
    if isinstance(raw, str):
        return esc(raw[:max_len])
    try:
        s = json.dumps(raw, indent=2, default=str)
    except Exception:
        s = str(raw)
    if len(s) > max_len:
        s = s[:max_len] + "\n…"
    return esc(s)


def _shorten(text, max_len=60):
    if not text:
        return "-"
    s = str(text).replace("\n", " ").strip()
    if len(s) <= max_len:
        return s
    return s[:max_len].rstrip() + "…"


# ────────────────────────────────────────────────────────────────────────
# SINGLE CHECK RESULT — CX Checker | Admin
# ────────────────────────────────────────────────────────────────────────
def build_custom_log(gate, status, response, user_link, username,
                     user_id, card, amount=None, is_admin=False):
    BOLT = _E("bolt", "⚡")
    GATE = _E("gate", "🔷")
    CARD = _E("cc", "💳")
    CHAT = _E("chat", "💬")

    header = "CX Checker | Admin" if is_admin else "CX Checker"
    card_display = card or "N/A"
    if is_admin:
        card_display = f"{card_display} 👑"
    resp_display = _shorten(response, 60) if response else "-"

    lines = [
        f"{BOLT} <b><i>{header}</i></b>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"{BOLT} <b>Status</b> : <i>{_status_line(status)}</i>",
        f"{GATE} <b>Gate</b>   : <i>{esc(gate or 'Unknown')}</i>",
        f"{CHAT} <b>Resp</b>   : <i>{esc(resp_display)}</i>",
        f"{CARD} <b>Card</b>   : <code>{esc(card_display)}</code>",
        "━━━━━━━━━━━━━━━━━━━━",
    ]
    return "\n".join(lines), None


# ────────────────────────────────────────────────────────────────────────
# PER-CARD BLOCK — [𐓷] mass format
# ────────────────────────────────────────────────────────────────────────
def build_mass_custom(gate, card, outcome, response, amount=None, raw=None, show_raw=False):
    s = (outcome or "").lower()
    mark = {"charged": "🔥", "approved": "✅", "declined": "❌"}.get(s, "⚡")
    amt = f" <i>({esc(str(amount))})</i>" if amount else ""
    lines = [
        f"{mark} <b>{esc(gate or 'Unknown')}</b>",
        f"[𐓷] <b>Status :</b> <i>{_status_tag(outcome)}</i>{amt}",
        f"[𐓷] <b>Gate :</b> <i>{esc(gate or 'Unknown')}</i>",
        f"[𐓷] <b>Resp :</b> <i>{esc(_shorten(response, 200))}</i>",
        f"[𐓷] <b>Card :</b> <code>{esc(card)}</code>",
    ]
    if show_raw and raw:
        raw_str = _pretty_raw(raw, max_len=500)
        lines.append(f"[𐓷] <b>Raw :</b> <pre>{raw_str}</pre>")
    return "\n".join(lines)


# ────────────────────────────────────────────────────────────────────────
# PER-CARD BLOCK — original (kept for compat)
# ────────────────────────────────────────────────────────────────────────
def build_per_card_block(gate, card, outcome, response, amount=None, raw=None, show_raw=False):
    BOLT = _E("bolt", "⚡")
    GATE = _E("gate", "🔷")
    CARD = _E("cc", "💳")
    CHAT = _E("chat", "💬")
    PRICE = _E("price", "💰")

    lines = [
        f"{BOLT} <b>{esc(gate or 'Unknown')}</b>",
        f"{GATE} <b>Status</b> : <i>{_status_line(outcome)}</i>",
    ]
    if amount:
        lines.append(f"{PRICE} <b>Price</b>  : <i>{esc(str(amount))}</i>")
    lines.append(f"{CHAT} <b>Resp</b>   : <i>{esc(_shorten(response, 60))}</i>")
    lines.append(f"{CARD} <b>Card</b>   : <code>{esc(card)}</code>")
    if show_raw and raw:
        raw_str = _pretty_raw(raw, max_len=500)
        lines.append(f"{CHAT} <b>Raw</b>    : <pre>{raw_str}</pre>")
    return "\n".join(lines)


# ────────────────────────────────────────────────────────────────────────
# CHANNEL HIT LOG (legacy) — kept
# ────────────────────────────────────────────────────────────────────────
def build_channel_hit_log(user_link, username, gate, masked_card, response):
    user_ref = f"{user_link} (@{esc(username)})" if username else user_link
    lines = [
        f"{_E('gem','💥')} <b>NEW HIT</b>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"{_E('gate','🔷')} <b>Gate :</b> <i>{esc(gate)}</i>",
        f"{_E('user','👤')} <b>User :</b> {user_ref}",
        f"{_E('cc','💳')} <b>Card :</b> <code>{esc(masked_card)}</code>",
        f"{_E('chat','💬')} <b>Resp :</b> <i>{esc(_shorten(response, 80))}</i>",
        "━━━━━━━━━━━━━━━━━━━━",
    ]
    return "\n".join(lines), None


# ────────────────────────────────────────────────────────────────────────
# RAW APPEND
# ────────────────────────────────────────────────────────────────────────
def append_raw_block(text, raw_response, max_len=800):
    if not raw_response:
        return text
    if isinstance(raw_response, dict):
        safe = {k: v for k, v in raw_response.items()
                if k.lower() not in ("site", "shopify_site", "url",
                                     "store", "domain", "host", "shop_url")}
    else:
        safe = raw_response
    raw_str = _pretty_raw(safe, max_len=max_len)
    if not raw_str:
        return text
    return text + f"\n<b>{_E('chat','📥')} Raw Response</b>\n<pre>{raw_str}</pre>"


# ────────────────────────────────────────────────────────────────────────
# MASS PROGRESS
# ────────────────────────────────────────────────────────────────────────
def build_mass_progress(gate, done, total, hits, running=True, current=None):
    BOLT = _E("bolt", "⚡")
    GATE = _E("gate", "🔷")
    CARD = _E("cc", "💳")
    state = "Running" if running else "Stopped"
    pct = int((done / total) * 100) if total else 0
    bar_len = 12
    filled = int(bar_len * done / total) if total else 0
    bar = "█" * filled + "░" * (bar_len - filled)
    lines = [
        f"{BOLT} <b><i>MASS CHECK — {esc(gate)}</i></b>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"{BOLT} <b>State</b>    : <i>{state}</i>",
        f"{GATE} <b>Progress</b> : <i>{done}/{total} ({pct}%)</i>",
        f"{bar}",
        f"{_E('gem','💥')} <b>Hits</b>     : <i>{hits}</i>",
    ]
    if current:
        lines.append(f"{CARD} <b>Now</b>      : <code>{esc(current)}</code>")
    return "\n".join(lines)


# ────────────────────────────────────────────────────────────────────────
# MASS RESULT FILE — hits first, then declined, then error
# ────────────────────────────────────────────────────────────────────────
def build_mass_result_file(gate, results_per_card, stats, elapsed, stopped=False):
    from datetime import datetime
    out = []
    out.append("═" * 60)
    out.append(f"CX Checker — MASS {gate.upper()}")
    out.append(f"Generated : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    out.append(f"Elapsed   : {elapsed:.1f}s")
    out.append(f"Stopped   : {'YES' if stopped else 'NO'}")
    out.append("═" * 60)
    out.append("")
    out.append("SUMMARY")
    out.append("-" * 60)
    out.append(f"Total    : {stats.get('total',0)}")
    out.append(f"Charged  : {stats.get('charged',0)}")
    out.append(f"Approved : {stats.get('approved',0)}")
    out.append(f"Declined : {stats.get('declined',0)}")
    out.append(f"Error    : {stats.get('error',0)}")
    out.append("")

    hits     = [r for r in results_per_card if r["outcome"] in ("charged", "approved")]
    declined = [r for r in results_per_card if r["outcome"] == "declined"]
    errored  = [r for r in results_per_card if r["outcome"] == "error"]

    if hits:
        out.append("=" * 60)
        out.append(f"✅ CHARGED / APPROVED ({len(hits)})")
        out.append("=" * 60)
        for r in hits:
            out.append(f"[{r['outcome'].upper()}] {r['card']}")
            if r.get("amount"):
                out.append(f"  Price : {r['amount']}")
            out.append(f"  Resp  : {r.get('response', '-')}")
            if r.get("raw"):
                try:
                    s = json.dumps(r["raw"], default=str) if not isinstance(r["raw"], str) else r["raw"]
                except Exception:
                    s = str(r["raw"])
                out.append(f"  Raw   : {s[:400]}")
            out.append("")

    if declined:
        out.append("=" * 60)
        out.append(f"❌ DECLINED ({len(declined)})")
        out.append("=" * 60)
        for r in declined:
            out.append(f"[{r['outcome'].upper()}] {r['card']}")
            out.append(f"  Resp  : {r.get('response', '-')}")
            out.append("")

    if errored:
        out.append("=" * 60)
        out.append(f"⚠️ ERROR ({len(errored)})")
        out.append("=" * 60)
        for r in errored:
            out.append(f"[{r['outcome'].upper()}] {r['card']}")
            out.append(f"  Resp  : {r.get('response', '-')}")
            out.append("")

    return "\n".join(out)


# ────────────────────────────────────────────────────────────────────────
# HIT DISPLAY HELPER
# ────────────────────────────────────────────────────────────────────────
def fmt_hit(entry, show_card=True):
    ts = entry.get("ts", 0)
    try:
        from datetime import datetime
        ts_str = datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        ts_str = "N/A"
    outcome = (entry.get("outcome") or "").lower()
    if outcome == "charged":
        badge = "✅ CHARGED"
    elif outcome == "approved":
        badge = "🔥 APPROVED"
    else:
        badge = "❔ " + (outcome or "unknown").upper()
    username = entry.get("username") or ""
    user_ref = f"@{esc(username)}" if username else f"<code>{entry.get('user_id')}</code>"
    card_str = f"<code>{esc(entry.get('card'))}</code>" if show_card else "<i>[hidden]</i>"
    return "\n".join([
        f"{badge} — <b>{esc(entry.get('gate'))}</b>",
        f"👤 {user_ref}",
        f"💳 {card_str}",
        f"📝 {esc((entry.get('message') or '')[:120])}",
        f"🕐 {ts_str}",
        f"🆔 <code>{entry.get('id', 'N/A')}</code>",
    ])


def status_emoji(outcome):
    return _status_line(outcome)