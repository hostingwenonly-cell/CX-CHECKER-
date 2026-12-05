# mass_checker.py — per-gate mass with per-card result capture + stop + file
# • per-card timeout (45s) — fixes the "stuck at one spot" hang
# • cancel checked before and after semaphore
# • hits fire log_hit to channel/group after gather
import asyncio, os, time
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes
import logs_system

_CANCEL_FLAGS = {}

PER_CARD_TIMEOUT = 45
CONCURRENCY = 5
PROGRESS_THROTTLE = 1.2
CHUNK_LIMIT = 3800


def _kb_stop(gate):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("🛑 Stop", callback_data=f"massstop_{gate}")
    ]])


def _kb_none():
    return InlineKeyboardMarkup([])


def _is_cancelled(chat_id):
    return _CANCEL_FLAGS.get(chat_id, False)


async def cb_mass_stop(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    _CANCEL_FLAGS[q.message.chat.id] = True
    try:
        await q.answer("Stop requested — finishing current cards...")
    except Exception:
        pass


async def run_mass(update, ctx, gate_key, runner, gate_title, cards, is_admin):
    uid = update.effective_user.id
    chat_id = update.effective_chat.id
    _CANCEL_FLAGS[chat_id] = False
    total = len(cards)
    if total == 0:
        return
    start_ts = time.time()
    stats = {"total": total, "charged": 0, "approved": 0, "declined": 0, "error": 0}
    results_per_card = []
    last_edit = 0.0

    try:
        progress_msg = await update.message.reply_text(
            logs_system.build_mass_progress(gate_title, 0, total, 0, True),
            parse_mode="HTML", reply_markup=_kb_stop(gate_key),
        )
    except Exception as e:
        print(f"[MASS_PROGRESS_INIT_ERR] {e}")
        progress_msg = None

    done = 0
    lock = asyncio.Lock()
    sem = asyncio.Semaphore(CONCURRENCY)

    async def worker(card):
        nonlocal done
        if _is_cancelled(chat_id):
            return
        async with sem:
            if _is_cancelled(chat_id):
                return
            try:
                res = await asyncio.wait_for(runner(uid, card), timeout=PER_CARD_TIMEOUT)
            except asyncio.TimeoutError:
                res = {"outcome": "error", "message": "timeout", "card": card}
            except asyncio.CancelledError:
                res = {"outcome": "error", "message": "cancelled", "card": card}
            except Exception as e:
                res = {"outcome": "error", "message": str(e)[:200], "card": card}
            if not isinstance(res, dict):
                res = {"outcome": "error", "message": "invalid", "card": card}

            outcome = (res.get("outcome") or "error").lower()
            if outcome not in stats:
                outcome = "error"

            async with lock:
                stats[outcome] += 1
                done += 1
                results_per_card.append({
                    "card": card,
                    "outcome": outcome,
                    "response": res.get("message", "-"),
                    "raw": res.get("raw_response"),
                    "amount": res.get("amount") or res.get("amount_inr"),
                })

                now = time.time()
                if progress_msg and (now - last_edit >= PROGRESS_THROTTLE or done == total):
                    text = logs_system.build_mass_progress(
                        gate_title, done, total,
                        stats["charged"] + stats["approved"], True, card)
                    try:
                        await progress_msg.edit_text(
                            text, parse_mode="HTML",
                            reply_markup=_kb_stop(gate_key))
                    except Exception:
                        pass
                    last_edit = now

    try:
        await asyncio.gather(*(worker(c) for c in cards))
    except Exception as e:
        print(f"[MASS_GATHER_ERR] {e}")

    elapsed = time.time() - start_ts
    stopped = _is_cancelled(chat_id)
    _CANCEL_FLAGS.pop(chat_id, None)

    # ── fire hit logs to channel/group for every charged/approved ────
    username = update.effective_user.username
    for r in results_per_card:
        if r["outcome"] not in ("charged", "approved"):
            continue
        try:
            bin_data = None
            try:
                from chira import lookup_bin  # or dee — swap if needed
                bin_data = await lookup_bin(r["card"].split("|")[0][:8])
            except Exception:
                pass
            try:
                from chira import log_hit     # or dee — swap if needed
                await log_hit(ctx, gate_title, r["card"], r["outcome"],
                              r.get("response", ""), uid, username,
                              amount=r.get("amount"), bin_info=bin_data)
            except Exception as e:
                print(f"[MASS_HITLOG_ERR] {e}")
        except Exception as e:
            print(f"[MASS_HITLOG_OUTER] {e}")

    # ── final progress edit ─────────────────────────────────────────
    if progress_msg:
        try:
            await progress_msg.edit_text(
                logs_system.build_mass_progress(
                    gate_title, stats["total"], total,
                    stats["charged"] + stats["approved"], False)
                + f"\n\n✅ Done in {elapsed:.1f}s" + (" (stopped)" if stopped else ""),
                parse_mode="HTML", reply_markup=_kb_none())
        except Exception:
            pass

    # ── per-card result messages (chunked) ──────────────────────────
    headers = [
        f"{logs_system._E('bolt','⚡')} <b><i>MASS {gate_title.upper()} — RESULTS</i></b>",
        "━━━━━━━━━━━━━━━━━━━━",
    ]
    chunk = headers[:]
    chunk_len = sum(len(x) for x in chunk)

    async def _flush(buf):
        if not buf:
            return
        try:
            await update.message.reply_text(
                "\n".join(buf), parse_mode="HTML",
                disable_web_page_preview=True)
        except Exception as e:
            print(f"[MASS_CHUNK_ERR] {e}")

    for r in results_per_card:
        block = logs_system.build_per_card_block(
            gate=gate_title,
            card=r["card"],
            outcome=r["outcome"],
            response=r["response"],
            amount=r["amount"],
            raw=r.get("raw"),
            show_raw=is_admin,
        )
        blen = len(block) + len("━━━━━━━━━━━━━━━━━━━━") + 2
        if chunk_len + blen > CHUNK_LIMIT:
            await _flush(chunk)
            chunk = [block, "━━━━━━━━━━━━━━━━━━━━"]
            chunk_len = len(block) + len("━━━━━━━━━━━━━━━━━━━━") + 2
        else:
            chunk.append(block)
            chunk.append("━━━━━━━━━━━━━━━━━━━━")
            chunk_len += blen

    if chunk:
        await _flush(chunk)

    # ── result file ─────────────────────────────────────────────────
    content = logs_system.build_mass_result_file(
        gate=gate_title,
        results_per_card=results_per_card,
        stats=stats,
        elapsed=elapsed,
        stopped=stopped,
    )
    fname = f"mass_{gate_key}_{int(time.time())}.txt"
    try:
        with open(fname, "w", encoding="utf-8") as f:
            f.write(content)
        with open(fname, "rb") as f:
            await update.message.reply_document(
                document=f, filename=fname,
                caption=(
                    f"📊 <b>MASS {gate_title.upper()}</b>\n"
                    f"Total: {stats['total']} | "
                    f"Hits: {stats['charged'] + stats['approved']}\n"
                    f"Elapsed: {elapsed:.1f}s"),
                parse_mode="HTML")
        os.remove(fname)
    except Exception as e:
        try:
            await update.message.reply_text(f"⚠️ File send failed: {e}")
        except Exception:
            pass