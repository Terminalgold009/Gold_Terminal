import os
import json
import requests
import time
import threading
from datetime import datetime, timezone, timedelta
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="Gold Institutional Flow Terminal")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
OTL_COOKIE = os.getenv("OTL_COOKIE", "")
OTL_EMAIL = os.getenv("OTL_EMAIL", "")
OTL_PASSWORD = os.getenv("OTL_PASSWORD", "")

otl_session = requests.Session()
otl_login_lock = threading.Lock()
otl_last_login_at = 0

def otl_auto_login(force: bool = False) -> bool:
    global otl_last_login_at
    if not OTL_EMAIL or not OTL_PASSWORD:
        return False
    with otl_login_lock:
        if not force and time.time() - otl_last_login_at < 30:
            return True
        try:
            r = otl_session.post(
                "https://my.otldata.com/signin",
                data={
                    "next": "https://live.otldata.com/",
                    "email": OTL_EMAIL,
                    "password": OTL_PASSWORD,
                },
                headers={
                    "User-Agent": "Mozilla/5.0",
                    "Referer": "https://my.otldata.com/signin?next=https%3A%2F%2Flive.otldata.com%2F",
                },
                timeout=15,
                allow_redirects=True,
            )
            if "otl_sso" in otl_session.cookies.get_dict():
                otl_last_login_at = time.time()
                print("OTL auto-login success!")
                return True
            print("OTL auto-login failed: status", r.status_code)
            return False
        except Exception as e:
            print("OTL auto-login error:", e)
            return False

def otl_get(url: str, timeout: int = 12):
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Referer": "https://live.otldata.com/options/chart",
    }
    if not otl_session.cookies.get("otl_sso"):
        if OTL_EMAIL and OTL_PASSWORD:
            otl_auto_login(force=True)
        elif OTL_COOKIE:
            headers["Cookie"] = OTL_COOKIE

    r = otl_session.get(url, headers=headers, timeout=timeout)
    if r.status_code == 401 and OTL_EMAIL and OTL_PASSWORD:
        if otl_auto_login(force=True):
            headers.pop("Cookie", None)
            r = otl_session.get(url, headers=headers, timeout=timeout)
    return r
OTL_MIN_PREMIUM = os.getenv("OTL_MIN_PREMIUM", "90000")
WHALE_ENABLED = os.getenv("WHALE_ALERT_ENABLED", "true").lower() == "true"
WHALE_MIN_PREMIUM = float(os.getenv("WHALE_MIN_PREMIUM", "200000"))
STATE_FILE = "auto_state.json"

BD_TZ = timezone(timedelta(hours=6))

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
    try:
        r = requests.post(url, json=payload, timeout=10)
        return r.json()
    except Exception as e:
        print("Telegram send error:", e)
        return {"ok": False, "error": str(e)}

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
def @app.get("/api/otl-bubbles") def get_otl_bubbles():     if not (OTL_EMAIL and OTL_PASSWORD) and not OTL_COOKIE:         return {"ok": False, "error": "OTL_EMAIL/OTL_PASSWORD ba OTL_COOKIE set kora hoyni.", "trades": []}     url = f"https://live.otldata.com/api/options/big-trades?min_premium={OTL_MIN_PREMIUM}&limit=200"     try:         r = otl_get(url, timeout=10)         if r.status_code == 401:             return {"ok": False, "error": "OTL login/cookie failed (401). Email/Password check korun.", "trades": []}         if r.status_code != 200:             return {"ok": False, "error": f"OTL HTTP {r.status_code}", "trades": []}         return {"ok": True, "trades": r.json()}     except Exception as e:         return {"ok": False, "error": str(e), "trades": []}:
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

# ================= AUTO SIGNAL, BREAKEVEN & WHALE ENGINE =================
AUTO_ENABLED = os.getenv("AUTO_SIGNAL_ENABLED", "true").lower() == "true"
CHECK_INTERVAL = int(os.getenv("AUTO_CHECK_INTERVAL", "3"))    # seconds
COOLDOWN_SECONDS = int(os.getenv("AUTO_COOLDOWN", "900"))       # 15 min after close
ZONE_TOLERANCE = 3.50   # Key level-er ±$3.50 moddhe zone detect korbe
SL_POINTS = 7.00        # Default SL distance ($)
TP1_POINTS = 10.00      # Default TP1 distance ($)
TP2_POINTS = 20.00      # Default TP2 distance ($)
BE_TRIGGER = 5.00       # +$5 profit-e gelei Breakeven update jabe

KEY_ZONES = [
    {"name": "Implied Bid Wall", "price": 3600.0, "type": "BOTH"},
    {"name": "GEX Main",         "price": 3635.0, "type": "BOTH"},
    {"name": "VAL (1DTE)",       "price": 3640.0, "type": "BOTH"},
    {"name": "GEX Lower",        "price": 3650.0, "type": "BOTH"},
    {"name": "Gamma Flip",       "price": 3679.5, "type": "BOTH"},
    {"name": "Max Pain / POC",   "price": 3700.0, "type": "BOTH"},
    {"name": "EM Max",           "price": 3740.0, "type": "BOTH"},
    {"name": "VAH (1DTE)",       "price": 3760.0, "type": "BOTH"},
    {"name": "Implied Ask Wall", "price": 3800.0, "type": "BOTH"},
]

auto_state = {
    "enabled": AUTO_ENABLED,
    "whale_enabled": WHALE_ENABLED,
    "whale_min_premium": WHALE_MIN_PREMIUM,
    "whale_seeded": False,
    "sent_whale_ids": [],
    "last_whale_at": "",
    "active_trade": None,
    "last_price": None,
    "last_cme": None,
    "last_bias": "NEUTRAL",
    "last_check": "",
    "last_closed_at": 0,
    "last_signal_zone": "",
    "last_error": "",
    "last_tg": None
}
state_lock = threading.Lock()

def save_state():
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(auto_state, f)
    except Exception:
        pass

def load_state():
    try:
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            if isinstance(saved, dict):
                auto_state.update(saved)
    except Exception:
        pass

def make_trade_id(t: dict) -> str:
    if t.get("id") is not None:
        return str(t["id"])
    return f"{t.get('timestamp', '')}|{t.get('symbol', '')}|{t.get('strike', '')}|{t.get('premium', '')}|{t.get('size', '')}"

def calc_bias_from_trades(trades: list):
    bull, bear = 0.0, 0.0
    for t in trades:
        prem = float(t.get("premium") or 0)
        is_call = str(t.get("instrument_class", "")).upper() == "C"
        is_long = str(t.get("side", "")).upper() == "LONG"
        if (is_long and is_call) or (not is_long and not is_call):
            bull += prem
        else:
            bear += prem
    if bull > bear * 1.05:
        return "BULL", bull, bear
    if bear > bull * 1.05:
        return "BEAR", bull, bear
    return "NEUTRAL", bull, bear

def process_whale_alerts(trades: list, spot_price: float, cme_price):
    if not WHALE_ENABLED or not trades:
        return

    with state_lock:
        seeded = auto_state.get("whale_seeded", False)
        sent_ids = list(auto_state.get("sent_whale_ids", []))

    # Prothom run-e purono order gulo spam na kore shudhu ID save kore rakhbe
    if not seeded:
        with state_lock:
            auto_state["sent_whale_ids"] = [make_trade_id(t) for t in trades][-200:]
            auto_state["whale_seeded"] = True
            save_state()
        return

    sent_set = set(sent_ids)
    new_whales = []
    for t in trades:
        tid = make_trade_id(t)
        if tid in sent_set:
            continue
        prem = float(t.get("premium") or 0)
        if prem >= WHALE_MIN_PREMIUM:
            new_whales.append((tid, t))

    for tid, t in reversed(new_whales):
        prem = float(t.get("premium") or 0)
        size = t.get("size", "-")
        strike = float(t.get("strike") or 0)
        symbol = t.get("symbol") or "GC"
        is_call = str(t.get("instrument_class", "")).upper() == "C"
        is_long = str(t.get("side", "")).upper() == "LONG"

        if is_long and is_call:
            action = "🟢 LONG CALL (LC) — <i>Bullish Call Sweep</i>"
            sentiment = "BULLISH"
        elif is_long and not is_call:
            action = "🔴 LONG PUT (LP) — <i>Bearish Put Sweep</i>"
            sentiment = "BEARISH"
        elif not is_long and not is_call:
            action = "🔵 SHORT PUT (SP) — <i>Bullish / Support Hedge</i>"
            sentiment = "BULLISH (HEDGE)"
        else:
            action = "🔵 SHORT CALL (SC) — <i>Bearish / Cap Hedge</i>"
            sentiment = "BEARISH (HEDGE)"

        gap_line = ""
        spot_equiv_line = ""
        if cme_price is not None and spot_price:
            cme_gap = cme_price - spot_price
            spot_equiv = strike - cme_gap if strike > 0 else 0
            spot_equiv_line = f"🎯 <b>Spot Equiv. Strike:</b> <b>${spot_equiv:.2f}</b>\n"
            gap_line = f"💱 <b>Gold Spot:</b> ${spot_price:.2f} | <b>CME:</b> ${cme_price:.2f} (Gap: {cme_gap:+.2f})\n"
        elif spot_price:
            gap_line = f"💱 <b>Gold Spot:</b> ${spot_price:.2f}\n"

        ts_raw = str(t.get("timestamp") or "")
        try:
            dt_utc = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
            bd_time = dt_utc.astimezone(BD_TZ).strftime("%I:%M:%S %p BD")
        except Exception:
            bd_time = datetime.now(BD_TZ).strftime("%I:%M:%S %p BD")

        prem_k = f"${prem/1e6:.2f}M" if prem >= 1e6 else f"${round(prem/1e3)}k"
        msg = (
            f"🐋 <b>GOLD WHALE ALERT — INSTITUTIONAL FLOW</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"💰 <b>Premium:</b> ${prem:,.0f} ({prem_k})\n"
            f"⚡ <b>Action:</b> {action}\n"
            f"📌 <b>Contract:</b> {symbol} | <b>Size:</b> {size} Lots\n"
            f"🏁 <b>Option Strike (CME):</b> ${strike:.2f}\n"
            f"{spot_equiv_line}"
            f"{gap_line}"
            f"📊 <b>Flow Sentiment:</b> <b>{sentiment}</b>\n"
            f"⏰ <b>Execution:</b> {bd_time}\n"
            f"━━━━━━━━━━━━━━\n<i>Whale Radar (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        with state_lock:
            auto_state["last_tg"] = res
            if res.get("ok"):
                sent_ids.append(tid)
                auto_state["sent_whale_ids"] = sent_ids[-200:]
                auto_state["last_whale_at"] = bd_time
                save_state()

def check_and_manage_trade(price: float):
    with state_lock:
        trade = dict(auto_state["active_trade"]) if auto_state["active_trade"] else None
    if not trade:
        return

    side = trade["side"]
    entry = float(trade["entry"])
    sl = float(trade["sl"])
    tp1 = float(trade["tp1"])
    tp2 = float(trade["tp2"])
    move = (price - entry) if side == "BUY" else (entry - price)

    # 1. Breakeven Trigger
    if not trade["be_sent"] and move >= BE_TRIGGER:
        msg = (
            f"🛡️ <b>BREAKEVEN UPDATE — GOLD {side}</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"📍 <b>Entry:</b> ${entry:.2f}\n"
            f"💰 <b>Current Price:</b> ${price:.2f} (+${move:.2f})\n"
            f"🔄 <b>Action:</b> Move SL to <b>BREAKEVEN (${entry:.2f})</b>\n"
            f"🎯 <b>Target TP1:</b> ${tp1:.2f} | <b>TP2:</b> ${tp2:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Risk Manager (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        with state_lock:
            auto_state["last_tg"] = res
            if res.get("ok") and auto_state["active_trade"]:
                auto_state["active_trade"]["be_sent"] = True
                auto_state["active_trade"]["sl"] = entry
                save_state()
        return

    # 2. TP1 Hit
    if not trade["tp1_hit"]:
        hit_tp1 = (price >= tp1) if side == "BUY" else (price <= tp1)
        if hit_tp1:
            msg = (
                f"✅ <b>TP1 HIT — GOLD {side}</b>\n"
                f"━━━━━━━━━━━━━━\n"
                f"🎯 <b>TP1 Reached:</b> ${price:.2f} (+${move:.2f})\n"
                f"💡 <b>Action:</b> Book partial profit &amp; hold remaining risk-free (SL @ BE ${entry:.2f})\n"
                f"🎯 <b>Next TP2:</b> ${tp2:.2f}\n"
                f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
            )
            res = send_telegram_message(msg)
            with state_lock:
                auto_state["last_tg"] = res
                if res.get("ok") and auto_state["active_trade"]:
                    auto_state["active_trade"]["tp1_hit"] = True
                    auto_state["active_trade"]["be_sent"] = True
                    auto_state["active_trade"]["sl"] = entry
                    save_state()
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
        res = send_telegram_message(msg)
        with state_lock:
            auto_state["last_tg"] = res
            if res.get("ok"):
                auto_state["active_trade"] = None
                auto_state["last_closed_at"] = time.time()
                save_state()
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
        res = send_telegram_message(msg)
        with state_lock:
            auto_state["last_tg"] = res
            if res.get("ok"):
                auto_state["active_trade"] = None
                auto_state["last_closed_at"] = time.time()
                save_state()

def try_open_signal(price: float, bias: str, bull: float, bear: float):
    with state_lock:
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
            res = send_telegram_message(msg)
            with state_lock:
                auto_state["last_tg"] = res
                if res.get("ok"):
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
                    save_state()
            return

def auto_signal_loop():
    last_otl_fetch = 0
    last_cme_fetch = 0
    cached_bias, cached_bull, cached_bear = "NEUTRAL", 0.0, 0.0
    cached_cme = None

    while True:
        try:
            with state_lock:
                enabled = auto_state["enabled"]
                has_trade = auto_state["active_trade"] is not None

            gp = get_gold_price()
            price = gp.get("price")
            if price:
                price = float(price)
                with state_lock:
                    auto_state["last_price"] = price
                    auto_state["last_check"] = time.strftime("%H:%M:%S UTC", time.gmtime())
                    auto_state["last_error"] = ""

                # Fast trade management (every 3s)
                if enabled and has_trade:
                    check_and_manage_trade(price)

                now = time.time()
                # Cache CME Futures price (every 60s)
                if now - last_cme_fetch >= 60:
                    cme_res = get_cme_gold()
                    if cme_res.get("ok"):
                        cached_cme = float(cme_res["price"])
                        with state_lock:
                            auto_state["last_cme"] = cached_cme
                    last_cme_fetch = now

                # Fetch OTL (every 25s) for Whale Alerts + Signal Bias
                if now - last_otl_fetch >= 25:
                    otl_res = get_otl_bubbles()
                    last_otl_fetch = now
                    if otl_res.get("ok") and isinstance(otl_res.get("trades"), list):
                        trades = otl_res["trades"]
                        cached_bias, cached_bull, cached_bear = calc_bias_from_trades(trades)
                        with state_lock:
                            auto_state["last_bias"] = cached_bias
                        process_whale_alerts(trades, price, cached_cme)

                # Open new auto signal only when no trade is active
                if enabled and not has_trade:
                    try_open_signal(price, cached_bias, cached_bull, cached_bear)
        except Exception as e:
            with state_lock:
                auto_state["last_error"] = str(e)
            print("Auto signal error:", e)
        time.sleep(CHECK_INTERVAL)

@app.on_event("startup")
def start_auto_engine():
    load_state()
    t = threading.Thread(target=auto_signal_loop, daemon=True)
    t.start()

@app.get("/api/auto-status")
def get_auto_status():
    with state_lock:
        return {
            **auto_state,
            "sent_whales_count": len(auto_state.get("sent_whale_ids", []))
        }

@app.post("/api/auto-toggle")
def toggle_auto_signal():
    with state_lock:
        auto_state["enabled"] = not auto_state["enabled"]
        save_state()
        return {"ok": True, "enabled": auto_state["enabled"]}

@app.get("/api/auto-reset")
def reset_auto_trade():
    with state_lock:
        auto_state["active_trade"] = None
        auto_state["last_closed_at"] = 0
        save_state()
        return {"ok": True, "message": "Active trade cleared."}
# ========================================================================
# ================= OPTION B: OTL QUANT & CONTRACT ENDPOINTS =================
def def _fetch_otl(path: str, timeout: int = 12):     if not (OTL_EMAIL and OTL_PASSWORD) and not OTL_COOKIE:         return {"ok": False, "error": "OTL credentials set kora hoyni."}     url = f"https://live.otldata.com/api/options/{path}"     try:         r = otl_get(url, timeout=timeout)         if r.status_code == 401:             return {"ok": False, "error": "OTL login/cookie failed (401)."}         if r.status_code != 200:             return {"ok": False, "error": f"OTL HTTP {r.status_code}"}         return {"ok": True, "data": r.json()}     except Exception as e:         return {"ok": False, "error": str(e)}(path: str, timeout: int = 12):
    if not OTL_COOKIE:
        return {"ok": False, "error": "OTL_COOKIE set kora hoyni."}
    url = f"https://live.otldata.com/api/options/{path}"
    headers = {
        "Cookie": OTL_COOKIE,
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Referer": "https://live.otldata.com/options/chart"
    }
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 401:
            return {"ok": False, "error": "OTL Cookie expired (401)."}
        if r.status_code != 200:
            return {"ok": False, "error": f"OTL HTTP {r.status_code}"}
        return {"ok": True, "data": r.json()}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.get("/api/otl-contracts")
def get_otl_contracts():
    return _fetch_otl("active-contracts")

@app.get("/api/otl-snapshots")
def get_otl_snapshots(hours: int = 1, limit: int = 1):
    return _fetch_otl(f"snapshots?hours={hours}&limit={limit}")

@app.get("/api/otl-chart-data/{contract}")
def get_otl_chart_data(contract: str, hours: int = 0, candles: int = 0):
    return _fetch_otl(f"chart-data/{contract}?hours={hours}&candles={candles}", timeout=20)

@app.get("/api/otl-profile/{contract}")
def get_otl_profile(contract: str, hours: int = 0):
    return _fetch_otl(f"profile/{contract}?hours={hours}")
# ============================================================================
@app.get("/")
def dashboard():
    return FileResponse("index.html")
    
