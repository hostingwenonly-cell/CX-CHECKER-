"""
vbv.py — VBV / 3DS lookup via api.voidapi.xyz
Public: check_one(card) -> dict
CLI:    python vbv.py [cc|mm|yy|cvv]
"""
import requests
import logging
import sys

VBV_API_URL = "https://api.voidapi.xyz/v2/vbv"
VBV_API_KEY = "VDX-SHA2X-NZ0RS-O7HAM"

APPROVED_STATUSES = {"authenticate_successful", "authenticate_attempt_successful"}
DECLINED_STATUSES = {
    "authenticate_frictionless_failed",
    "challenge_required",
    "authenticate_rejected",
}


def _split_card(card_line):
    parts = card_line.strip().split("|")
    if len(parts) != 4:
        return None
    cc, mm, yy, cvv = parts
    mm = f"0{mm}" if len(mm) == 1 else mm
    if len(yy) == 4:
        yy = yy[2:]
    return cc, mm, yy, cvv


def call_vbv_api(cc, mm, yy, cvv):
    """Returns {status: approved|declined|error, response: raw_status, raw: dict}."""
    card_param = f"{cc}|{mm}|{yy}|{cvv}"
    try:
        resp = requests.get(
            VBV_API_URL,
            params={"key": VBV_API_KEY, "card": card_param},
            timeout=30,
        )
        data = resp.json()
    except Exception as e:
        logging.error(f"[VBV] request failed: {e}")
        return {"status": "error", "response": str(e), "raw": {}}

    response_data = data.get("data") or {}
    status_raw = str(response_data.get("status") or "").lower()

    if status_raw in APPROVED_STATUSES:
        result = "approved"
    elif status_raw in DECLINED_STATUSES:
        result = "declined"
    elif status_raw:
        result = "declined"
    else:
        result = "error"

    return {"status": result, "response": status_raw or "unknown", "raw": data}


def check_one(card_line):
    """
    Bot-friendly wrapper.
    Returns {outcome, message, card, raw_response, bin_data}.
    """
    parsed = _split_card(card_line)
    if not parsed:
        return {"outcome": "error", "message": "Invalid format",
                "card": card_line, "raw_response": {"error": "invalid_format"}}
    cc, mm, yy, cvv = parsed
    formatted = f"{cc}|{mm}|{yy}|{cvv}"

    res = call_vbv_api(cc, mm, yy, cvv)
    status = res["status"]

    if status == "approved":
        outcome = "approved"
    elif status == "declined":
        outcome = "declined"
    else:
        outcome = "error"

    raw = res.get("raw") or {}
    bin_data = (raw.get("data") or {}) if isinstance(raw, dict) else {}

    return {
        "outcome": outcome,
        "message": res.get("response") or status,
        "card": formatted,
        "raw_response": raw if raw else {"status": res.get("response")},
        "bin_data": bin_data,
    }


def _cli():
    if len(sys.argv) > 1:
        card = sys.argv[1]
    else:
        card = input("cc|mm|yy|cvv: ").strip()
    r = check_one(card)
    print(f"outcome: {r['outcome']}")
    print(f"message: {r['message']}")
    print(f"raw:     {r['raw_response']}")


if __name__ == "__main__":
    _cli()