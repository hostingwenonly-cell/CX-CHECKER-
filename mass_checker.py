#!/usr/bin/env python3
"""
mass_checker.py — Mass card checker for chira.py
Provides: run_mass(), cb_mass_stop(), MASS_SESSIONS

Compatible with chira.py:
    - Called from _do_mass: MASS.run_mass(update, ctx, gate_key, runner, title, cards, is_admin)
    - Stop callback: MASS.cb_mass_stop (pattern: ^massstop_)
"""
import asyncio
import os
import time
import random
import string
from datetime import datetime

# ── Lazy chira import — circular avoid ──
def _cx():
    import chira as cx
    return cx


MASS_SESSIONS = {}       # msg_id -> session dict
MASS_SEM_USER = 5         # concurrent for normal users
MASS_SEM_ADMIN = 10       # concurrent for admins
PROGRESS_EVERY = 3        # update progress every N cards


# ══════════════════════════════════════════════════════════════════════
# MAIN ENTRY — called from chira._do_mass
# ══════════════════════════════════════════════════════════════════════
async def run_mass(update, ctx, gate_key, runner, title, cards, is_admin=False):
    cx = _cx()
    uid = update.effective_user.id
    username = update.effective_user.username or ""
    chat_id = update.effective_chat.id
    total = len(cards)

    # initial progress message
    session = {
        "msg_id": None,
        "chat_id": chat_id,
        "gate_key": gate_key,
        "title": title,
        "cards": cards,
        "total": total,
        "uid": uid,
        "username": username,
        "is_admin": is_admin,
        "done": 0,
        "charged": [],
        "approved": [],
        "declined": 0,
        "errors": 0,
        "start_time": time.time(),
        "stop": False,
        "finished": False,
        "last_progress_edit": 0,
    }

    status_msg = await cx.safe_send(
        update.message,
        _progress_text(cx, session),
        parse_mode="HTML",
        reply_markup=_stop_kb(cx, session),
        disable_web_page_preview=True
    )
    if not status_msg:
        return
    session["msg_id"] = status_msg.message_id
    MASS_SESSIONS[status_msg.message_id] = session

    sem = asyncio.Semaphore(MASS_SEM_ADMIN if is_admin else MASS_SEM_USER)
    lock = asyncio.Lock()

    async def _one(card):
        if session["stop"]:
            return
        async with sem:
            if session["stop"]:
                return
            try:
                res = await runner(uid, card)
                if not isinstance(res, dict):
                    res = {"outcome": "error", "message": "invalid", "card": card}
                res.setdefault("card", card)
                # extra approved substrings check
                msg_low = str(res.get("message") or "").lower()
                for s in cx.APPROVED_SUBSTRINGS:
                    if s in msg_low:
                        res["outcome"] = "approved"
                        break
            except Exception as e:
                res = {"outcome": "error", "message": str(e)[:120], "card": card}

            # update counters
            async with lock:
                session["done"] += 1
                outcome = (res.get("outcome") or "").lower()
                if outcome == "charged":
                    session["charged"].append(res)
                elif outcome == "approved":
                    session["approved"].append(res)
                elif outcome == "declined":
                    session["declined"] += 1
                else:
                    session["errors"] += 1

                # progress update (throttled)
                now = time.time()
                if (session["done"] % PROGRESS_EVERY == 0 or
                        session["done"] == session["total"] or
                        now - session["last_progress_edit"] > 4):
                    session["last_progress_edit"] = now
                    try:
                        await cx.safe_edit(
                            status_msg,
                            _progress_text(cx, session),
                            parse_mode="HTML",
                            reply_markup=_stop_kb(cx, session),
                            disable_web_page_preview=True
                        )
                    except Exception:
                        pass

            # log hits immediately
            if outcome in ("charged", "approved"):
                try:
                    masked = cx.logs_system.mask_card(card)
                except Exception:
                    masked = card
                try:
                    cx.record_hit(uid, username, title, masked, outcome,
                                  res.get("message", ""), res.get("raw_response"))
                except Exception as e:
                    print(f"[MASS_REC_HIT_ERR] {e}")
                try:
                    await cx.log_hit(ctx, title, card, outcome,
                                     res.get("message", ""), uid, username,
                                     amount=res.get("amount") or res.get("amount_inr"))
                except Exception as e:
                    print(f"[MASS_LOG_HIT_ERR] {e}")
                try:
                    if hasattr(cx, "owner_hits") and cx.owner_hits:
                        await cx.owner_hits.send_single_hit_file(
                            ctx, title, card, outcome, res.get("message", ""),
                            res.get("amount"), uid
                        )
                except Exception as e:
                    print(f"[MASS_OWNER_HIT_ERR] {e}")

    tasks = [asyncio.create_task(_one(c)) for c in cards]
    await asyncio.gather(*tasks, return_exceptions=True)

    session["finished"] = True
    await _send_final(cx, ctx, session, status_msg)
    # cleanup after 10 min
    asyncio.create_task(_cleanup_later(session["msg_id"], 600))


# ══════════════════════════════════════════════════════════════════════
# PROGRESS / FINAL MESSAGES
# ══════════════════════════════════════════════════════════════════════
def _progress_text(cx, session):
    elapsed = time.time() - session["start_time"]
    m, s = int(elapsed // 60), int(elapsed % 60)
    elapsed_str = f"{m}m {s}s" if m > 0 else f"{s}s"
    total = session["total"]
    done = session["done"]
    pct = int((done / total) * 100) if total else 0

    if session["stop"]:
        status = f"{cx.E_('stop')} <b>STOPPING</b>"
    elif session["finished"]:
        status = f"{cx.E_('check')} <b>FINISHED</b>"
    else:
        status = f"{cx.E_('loading')} <b>RUNNING</b>"

    return (
        f"{cx.E_('chart')} <b><i>MASS — {cx.esc(session['title'])}</i></b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{status}\n"
        f"{cx.E_('bolt')} <b>Progress:</b> <i>{done}/{total}</i> ({pct}%)\n"
        f"{cx.E_('hourglass')} <b>Elapsed:</b> <i>{elapsed_str}</i>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"{cx.E_('fire')} <b>Charged:</b> <i>{len(session['charged'])}</i>\n"
        f"{cx.E_('check')} <b>Approved:</b> <i>{len(session['approved'])}</i>\n"
        f"{cx.E_('cross')} <b>Declined:</b> <i>{session['declined']}</i>\n"
        f"{cx.E_('warn')} <b>Errors:</b> <i>{session['errors']}</i>\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )


def _stop_kb(cx, session):
    if session["finished"] or session["stop"]:
        return None
    try:
        return cx.InlineKeyboardMarkup([
            [cx.InlineKeyboardButton(
                "🛑 Stop Mass",
                callback_data=f"massstop_{session['msg_id']}"
            )]
        ])
    except Exception:
        return None


async def _send_final(cx, ctx, session, status_msg):
    total = session["total"]
    hits = len(session["charged"]) + len(session["approved"])
    elapsed = time.time() - session["start_time"]
    m, s = int(elapsed // 60), int(elapsed % 60)
    elapsed_str = f"{m}m {s}s" if m > 0 else f"{s}s"

    lines = [
        f"{cx.E_('chart')} <b><i>MASS RESULT — {cx.esc(session['title'])}</i></b>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"{cx.E_('bolt')} <b>Checked:</b> <i>{session['done']}/{total}</i>",
        f"{cx.E_('hourglass')} <b>Time:</b> <i>{elapsed_str}</i>",
        "━━━━━━━━━━━━━━━━━━━━",
        f"{cx.E_('fire')} <b>Charged:</b> <i>{len(session['charged'])}</i>",
        f"{cx.E_('check')} <b>Approved:</b> <i>{len(session['approved'])}</i>",
        f"{cx.E_('cross')} <b>Declined:</b> <i>{session['declined']}</i>",
        f"{cx.E_('warn')} <b>Errors:</b> <i>{session['errors']}</i>",
        "━━━━━━━━━━━━━━━━━━━━",
    ]

    # top 10 charged
    if session["charged"]:
        lines.append(f"{cx.E_('fire')} <b>CHARGED:</b>")
        for r in session["charged"][:10]:
            lines.append(f"• <code>{cx.esc(r.get('card',''))}</code>")
        if len(session["charged"]) > 10:
            lines.append(f"• <i>... +{len(session['charged'])-10} more</i>")
        lines.append("━━━━━━━━━━━━━━━━━━━━")

    # top 10 approved
    if session["approved"]:
        lines.append(f"{cx.E_('check')} <b>APPROVED:</b>")
        for r in session["approved"][:10]:
            lines.append(f"• <code>{cx.esc(r.get('card',''))}</code>")
        if len(session["approved"]) > 10:
            lines.append(f"• <i>... +{len(session['approved'])-10} more</i>")
        lines.append("━━━━━━━━━━━━━━━━━━━━")

    final_text = "\n".join(lines)
    if len(final_text) > 4000:
        final_text = final_text[:3990] + "\n…"

    try:
        await cx.safe_edit(status_msg, final_text, parse_mode="HTML", disable_web_page_preview=True)
    except Exception:
        pass

    # write full results file
    if hits > 0:
        try:
            fname = f"mass_{session['gate_key']}_{int(time.time())}.txt"
            with open(fname, "w", encoding="utf-8") as f:
                f.write(f"Mass Result — {session['title']}\n")
                f.write(f"Checked: {session['done']}/{total}\n")
                f.write(f"Charged: {len(session['charged'])} | Approved: {len(session['approved'])}")
                f.write(f" | Declined: {session['declined']} | Errors: {session['errors']}\n")
                f.write("=" * 60 + "\n\n")
                if session["charged"]:
                    f.write("CHARGED:\n")
                    for r in session["charged"]:
                        f.write(f"{r.get('card','')} | {r.get('message','')}\n")
                    f.write("\n")
                if session["approved"]:
                    f.write("APPROVED:\n")
                    for r in session["approved"]:
                        f.write(f"{r.get('card','')} | {r.get('message','')}\n")
                    f.write("\n")
            with open(fname, "rb") as f:
                await ctx.bot.send_document(
                    session["chat_id"], document=f,
                    caption=(f"{cx.E_('chart')} <b>Mass {cx.esc(session['title'])}</b>\n"
                             f"{cx.E_('fire')} Hits: <b>{hits}</b> / {total}"),
                    parse_mode="HTML"
                )
            os.remove(fname)
        except Exception as e:
            print(f"[MASS_FILE_ERR] {e}")


# ══════════════════════════════════════════════════════════════════════
# STOP CALLBACK — registered in chira.main()
# ══════════════════════════════════════════════════════════════════════
async def cb_mass_stop(update, ctx):
    cx = _cx()
    q = update.callback_query
    try:
        await q.answer("Stopping...", show_alert=False)
    except Exception:
        pass

    try:
        data = q.data or ""
        if not data.startswith("massstop_"):
            return
        try:
            msg_id = int(data.replace("massstop_", ""))
        except ValueError:
            return

        session = MASS_SESSIONS.get(msg_id)
        if not session:
            try:
                await q.message.edit_text(
                    f"{cx.E_('warn')} <i>Session not found or already finished.</i>",
                    parse_mode="HTML"
                )
            except Exception:
                pass
            return

        # only owner can stop
        if q.from_user.id != session["uid"] and not cx.is_admin(q.from_user.id):
            try:
                await q.answer("Not your session.", show_alert=True)
            except Exception:
                pass
            return

        session["stop"] = True
        session["finished"] = True

        try:
            await q.message.edit_text(
                _progress_text(cx, session) + "\n\n"
                f"{cx.E_('stop')} <i>Stopped by user.</i>",
                parse_mode="HTML",
                disable_web_page_preview=True
            )
        except Exception:
            pass

        # trigger final summary
        try:
            await _send_final(cx, ctx, session, q.message)
        except Exception as e:
            print(f"[MASS_STOP_FINAL_ERR] {e}")

    except Exception as e:
        print(f"[MASS_STOP_ERR] {e}")


# ══════════════════════════════════════════════════════════════════════
# CLEANUP
# ══════════════════════════════════════════════════════════════════════
async def _cleanup_later(msg_id, seconds):
    await asyncio.sleep(seconds)
    MASS_SESSIONS.pop(msg_id, None)