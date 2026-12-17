import os
import requests
import time
import threading
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="Gold Institutional Flow Terminal")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
OTL_COOKIE = os.getenv("OTL_COOKIE", "")
OTL_MIN_PREMIUM = os.getenv("OTL_MIN_PREMIUM", "90000")

class Signal(BaseModel):
    side: str
    entry: str
    sl: str
    tp1: str
    tp2: str = ""
    note: str = ""

def send_telegram_message(text: str):
    if not BOT_TOKEN or not CHANNEL_ID:
        return {"ok": False, "error": "TELEGRAM_BOT_TOKEN ba TELEGRAM_CHANNEL_ID set kora hoyni."}
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHANNEL_ID, "text": text, "parse_mode": "HTML"}
    r = requests.post(url, json=payload, timeout=10)
    return r.json()

@app.get("/api/gold-price")
def get_gold_price():
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", timeout=5)
        return {"price": float(r.json()["price"])}
    except Exception:
        try:
            r = requests.get("https://api.coinbase.com/v2/prices/PAXG-USD/spot", timeout=5)
            return {"price": float(r.json()["data"]["amount"])}
        except Exception as e:
            return {"error": str(e)}

@app.get("/api/cme-gold")
def get_cme_gold():
    url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1m&range=1d"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get(url, headers=headers, timeout=8)
        meta = r.json()["chart"]["result"][0]["meta"]
        price = float(meta["regularMarketPrice"])
        prev_close = float(meta.get("chartPreviousClose", price))
        return {"ok": True, "price": price, "prev_close": prev_close, "symbol": "GC=F"}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.get("/api/otl-bubbles")
def get_otl_bubbles():
    if not OTL_COOKIE:
        return {"ok": False, "error": "OTL_COOKIE Render Environment Variables-e set kora hoyni.", "trades": []}
    url = f"https://live.otldata.com/api/options/big-trades?min_premium={OTL_MIN_PREMIUM}&limit=200"
    headers = {
        "Cookie": OTL_COOKIE,
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Referer": "https://live.otldata.com/options/chart"
    }
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 401:
            return {"ok": False, "error": "OTL Cookie expired (401). Notun cookie update koro.", "trades": []}
        if r.status_code != 200:
            return {"ok": False, "error": f"OTL HTTP {r.status_code}", "trades": []}
        return {"ok": True, "trades": r.json()}
    except Exception as e:
        return {"ok": False, "error": str(e), "trades": []}

@app.post("/api/send-signal")
def send_signal(sig: Signal):
    emoji = "🟢" if sig.side.upper() == "BUY" else "🔴"
    msg = (
        f"{emoji} <b>GOLD {sig.side.upper()} ENTRY</b>\n"
        f"━━━━━━━━━━━━━━\n"
        f"📍 <b>Entry:</b> {sig.entry}\n"
        f"🛑 <b>SL:</b> {sig.sl}\n"
        f"🎯 <b>TP1:</b> {sig.tp1}\n"
    )
    if sig.tp2:
        msg += f"🎯 <b>TP2:</b> {sig.tp2}\n"
    if sig.note:
        msg += f"📝 <b>Note:</b> {sig.note}\n"
    msg += f"━━━━━━━━━━━━━━\n<i>Sent via Gold Opt Terminal (@GoldFXZbot)</i>"
    return send_telegram_message(msg)

@app.post("/webhook")
async def webhook(request: Request):
    if WEBHOOK_SECRET:
        token = request.headers.get("X-Webhook-Secret", "")
        if token != WEBHOOK_SECRET:
            raise HTTPException(status_code=403, detail="Invalid secret")
    data = await request.json()
    sig = Signal(
        side=data.get("side", "BUY").upper(),
        entry=str(data.get("entry", "Market")),
        sl=str(data.get("sl", "-")),
        tp1=str(data.get("tp1", "-")),
        note=data.get("note", "Auto Webhook Alert")
    )
    return send_signal(sig)

# ================= AUTO SIGNAL & BREAKEVEN ENGINE =================
AUTO_ENABLED = os.getenv("AUTO_SIGNAL_ENABLED", "true").lower() == "true"
CHECK_INTERVAL = int(os.getenv("AUTO_CHECK_INTERVAL", "30"))   # seconds
COOLDOWN_SECONDS = int(os.getenv("AUTO_COOLDOWN", "900"))      # 15 min after close
ZONE_TOLERANCE = 3.50   # Key level-er ±$3.50 moddhe zone detect korbe
SL_POINTS = 7.00        # Default SL distance ($)
TP1_POINTS = 10.00      # Default TP1 distance ($)
TP2_POINTS = 20.00      # Default TP2 distance ($)
BE_TRIGGER = 5.00       # +$5 profit-e gelei Breakeven update jabe

KEY_ZONES = [
    {"name": "Implied Bid Wall", "price": 3600.0, "type": "BUY"},
    {"name": "GEX Main",         "price": 3635.0, "type": "BUY"},
    {"name": "VAL (1DTE)",       "price": 3640.0, "type": "BUY"},
    {"name": "GEX Lower",        "price": 3650.0, "type": "BUY"},
    {"name": "Gamma Flip",       "price": 3679.5, "type": "BOTH"},
    {"name": "Max Pain / POC",   "price": 3700.0, "type": "BOTH"},
    {"name": "EM Max",           "price": 3740.0, "type": "SELL"},
    {"name": "VAH (1DTE)",       "price": 3760.0, "type": "SELL"},
    {"name": "Implied Ask Wall", "price": 3800.0, "type": "SELL"},
]

auto_state = {
    "enabled": AUTO_ENABLED,
    "active_trade": None,
    "last_price": None,
    "last_bias": "NEUTRAL",
    "last_check": "",
    "last_closed_at": 0,
    "last_signal_zone": ""
}
state_lock = threading.Lock()

def get_otl_bias():
    """OTL options flow theke live Bullish/Bearish bias ber kore"""
    try:
        res = get_otl_bubbles()
        if not res.get("ok") or not isinstance(res.get("trades"), list):
            return "NEUTRAL", 0.0, 0.0
        bull, bear = 0.0, 0.0
        for t in res["trades"]:
            prem = float(t.get("premium") or 0)
            is_call = str(t.get("instrument_class", "")).upper() == "C"
            is_long = str(t.get("side", "")).upper() == "LONG"
            # Bull: LC or SP | Bear: LP or SC
            if (is_long and is_call) or (not is_long and not is_call):
                bull += prem
            else:
                bear += prem
        if bull > bear * 1.15:
            return "BULL", bull, bear
        if bear > bull * 1.15:
            return "BEAR", bull, bear
        return "NEUTRAL", bull, bear
    except Exception:
        return "NEUTRAL", 0.0, 0.0

def check_and_manage_trade(price: float):
    trade = auto_state["active_trade"]
    if not trade:
        return

    side = trade["side"]
    entry = trade["entry"]
    sl = trade["sl"]
    tp1 = trade["tp1"]
    tp2 = trade["tp2"]
    move = (price - entry) if side == "BUY" else (entry - price)

    # 1. Breakeven Trigger
    if not trade["be_sent"] and move >= BE_TRIGGER:
        trade["be_sent"] = True
        trade["sl"] = entry
        msg = (
            f"🛡️ <b>BREAKEVEN UPDATE — GOLD {side}</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"📍 <b>Entry:</b> ${entry:.2f}\n"
            f"💰 <b>Current Price:</b> ${price:.2f} (+${move:.2f})\n"
            f"🔄 <b>Action:</b> Move SL to <b>BREAKEVEN (${entry:.2f})</b>\n"
            f"🎯 <b>Target TP1:</b> ${tp1:.2f} | <b>TP2:</b> ${tp2:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Risk Manager (@GoldFXZbot)</i>"
        )
        send_telegram_message(msg)
        return

    # 2. TP1 Hit
    if not trade["tp1_hit"]:
        hit_tp1 = (price >= tp1) if side == "BUY" else (price <= tp1)
        if hit_tp1:
            trade["tp1_hit"] = True
            trade["be_sent"] = True
            trade["sl"] = entry
            msg = (
                f"✅ <b>TP1 HIT — GOLD {side}</b>\n"
                f"━━━━━━━━━━━━━━\n"
                f"🎯 <b>TP1 Reached:</b> ${price:.2f} (+${move:.2f})\n"
                f"💡 <b>Action:</b> Book partial profit &amp; hold remaining risk-free (SL @ BE ${entry:.2f})\n"
                f"🎯 <b>Next TP2:</b> ${tp2:.2f}\n"
                f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
            )
            send_telegram_message(msg)
            return

    # 3. TP2 Hit (Trade Closed)
    hit_tp2 = (price >= tp2) if side == "BUY" else (price <= tp2)
    if hit_tp2:
        msg = (
            f"🏆 <b>TP2 FULL HIT — GOLD {side} CLOSED</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"🎯 <b>Exit:</b> ${price:.2f} (+${move:.2f})\n"
            f"📍 <b>Entry was:</b> ${entry:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        send_telegram_message(msg)
        auto_state["active_trade"] = None
        auto_state["last_closed_at"] = time.time()
        return

    # 4. SL or Breakeven Hit (Trade Closed)
    hit_sl = (price <= sl) if side == "BUY" else (price >= sl)
    if hit_sl:
        is_be = trade["be_sent"] and abs(sl - entry) < 0.01
        title = "⚪ <b>BREAKEVEN HIT — CLOSED RISK FREE</b>" if is_be else "🛑 <b>SL HIT — TRADE CLOSED</b>"
        msg = (
            f"{title}\n"
            f"━━━━━━━━━━━━━━\n"
            f"📌 <b>Side:</b> {side} | <b>Entry:</b> ${entry:.2f}\n"
            f"💥 <b>Exit Price:</b> ${price:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        send_telegram_message(msg)
        auto_state["active_trade"] = None
        auto_state["last_closed_at"] = time.time()

def try_open_signal(price: float, bias: str, bull: float, bear: float):
    if time.time() - auto_state["last_closed_at"] < COOLDOWN_SECONDS:
        return

    for z in KEY_ZONES:
        if abs(price - z["price"]) <= ZONE_TOLERANCE:
            side = None
            if z["type"] in ("BUY", "BOTH") and bias == "BULL":
                side = "BUY"
            elif z["type"] in ("SELL", "BOTH") and bias == "BEAR":
                side = "SELL"

            if not side:
                continue

            entry = round(price, 2)
            if side == "BUY":
                sl = round(entry - SL_POINTS, 2)
                tp1 = round(entry + TP1_POINTS, 2)
                tp2 = round(entry + TP2_POINTS, 2)
                emoji = "🟢"
            else:
                sl = round(entry + SL_POINTS, 2)
                tp1 = round(entry - TP1_POINTS, 2)
                tp2 = round(entry - TP2_POINTS, 2)
                emoji = "🔴"

            auto_state["active_trade"] = {
                "side": side,
                "zone": z["name"],
                "entry": entry,
                "sl": sl,
                "tp1": tp1,
                "tp2": tp2,
                "be_sent": False,
                "tp1_hit": False,
                "opened_at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
            }
            auto_state["last_signal_zone"] = z["name"]

            msg = (
                f"{emoji} <b>AUTO GOLD {side} SIGNAL</b>\n"
                f"━━━━━━━━━━━━━━\n"
                f"📍 <b>Zone:</b> {z['name']} (${z['price']:.2f})\n"
                f"📊 <b>OTL Flow:</b> {bias} (Bull ${bull/1e6:.2f}M vs Bear ${bear/1e6:.2f}M)\n"
                f"💵 <b>Entry:</b> ${entry:.2f}\n"
                f"🛑 <b>SL:</b> ${sl:.2f}\n"
                f"🎯 <b>TP1:</b> ${tp1:.2f}\n"
                f"🎯 <b>TP2:</b> ${tp2:.2f}\n"
                f"🛡️ <b>BE Trigger:</b> Auto alert at +${BE_TRIGGER:.2f}\n"
                f"━━━━━━━━━━━━━━\n<i>Auto Engine (@GoldFXZbot)</i>"
            )
            send_telegram_message(msg)
            return

def auto_signal_loop():
    while True:
        try:
            with state_lock:
                enabled = auto_state["enabled"]
            if enabled:
                gp = get_gold_price()
                price = gp.get("price")
                if price:
                    price = float(price)
                    bias, bull, bear = get_otl_bias()
                    with state_lock:
                        auto_state["last_price"] = price
                        auto_state["last_bias"] = bias
                        auto_state["last_check"] = time.strftime("%H:%M:%S UTC", time.gmtime())
                        if auto_state["active_trade"]:
                            check_and_manage_trade(price)
                        else:
                            try_open_signal(price, bias, bull, bear)
        except Exception as e:
            print("Auto signal error:", e)
        time.sleep(CHECK_INTERVAL)

@app.on_event("startup")
def start_auto_engine():
    t = threading.Thread(target=auto_signal_loop, daemon=True)
    t.start()

@app.get("/api/auto-status")
def get_auto_status():
    with state_lock:
        return auto_state

@app.post("/api/auto-toggle")
def toggle_auto_signal():
    with state_lock:
        auto_state["enabled"] = not auto_state["enabled"]
        return {"ok": True, "enabled": auto_state["enabled"]}

@app.post("/api/auto-reset")
def reset_auto_trade():
    with state_lock:
        auto_state["active_trade"] = None
        auto_state["last_closed_at"] = 0
        return {"ok": True, "message": "Active trade cleared."}
# ==================================================================
@app.get("/")
def dashboard():
    return FileResponse("index.html")
