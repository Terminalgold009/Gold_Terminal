import asyncio
import base64
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Gold Terminal Quant Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= আপনার কনফিগারেশন =================
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "9089094842:AAH8zDTRSA8nvxLxZLi92MRBX6asaJcpS3U")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHANNEL_ID", "@GoldFXZ1")
OTL_COOKIE = os.getenv("OTL_COOKIE", "").strip()

AUTO_ENTRY_ENABLED = True
AUTO_SIGNAL_COOLDOWN_SEC = 900  # একই ধরনের সিগন্যাল ১৫ মিনিটে একবার যাবে

# BE (Breakeven) সেটিংস
BE_TRIGGER_DOLLARS = 5.00  # +$5.00 লাভে গেলে BE ট্রিগার হবে
BE_LOCK_DOLLARS = 0.30     # SL সরিয়ে এন্ট্রি +$0.30 এ লক করবে
# ====================================================

BASE_DIR = Path(__file__).resolve().parent
LAST_SIGNAL_TIME = {"BUY": 0, "SELL": 0}
ACTIVE_TRADES = []  # চলমান ট্রেডগুলো ট্র্যাক করার লিস্ট
TRADE_COUNTER = 0

CACHE = {
    "otl_bubbles": {"ts": 0, "data": None},
    "otl_contracts": {"ts": 0, "data": None},
    "otl_snapshots": {"ts": 0, "data": None},
    "cme_gold": {"ts": 0, "data": None},
    "gold_price": {"ts": 0, "data": None},
}


def otl_headers() -> dict:
    """OTL API-তে ব্রাউজারের মতো হেডার ও OTL_COOKIE পাঠাবে।"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://live.otldata.com/",
        "Origin": "https://live.otldata.com",
    }
    cookie = os.getenv("OTL_COOKIE", OTL_COOKIE).strip()
    if cookie:
        headers["Cookie"] = cookie
    return headers


def parse_price(val) -> float:
    """স্ট্রিং (যেমন '$3603.03 - $3606.03' বা '$3597.53') থেকে float প্রাইস বের করবে।"""
    if val is None:
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).replace(",", "")
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
    if not nums:
        return 0.0
    # যদি রেঞ্জ থাকে (যেমন 3603.03 - 3606.03) তবে মিড-পয়েন্ট নেবে
    return round(sum(nums[:2]) / len(nums[:2]), 2) if len(nums) >= 2 else nums[0]


def register_active_trade(side: str, entry: float, sl: float, tp1: float, tp2: float = 0.0, source: str = "AUTO"):
    """নতুন ট্রেড অ্যাক্টিভ ট্র্যাকারে যুক্ত করবে।"""
    global TRADE_COUNTER
    if side not in ("BUY", "SELL") or entry <= 1000 or sl <= 1000:
        return None
    TRADE_COUNTER += 1
    trade = {
        "id": TRADE_COUNTER,
        "side": side,
        "entry": round(entry, 2),
        "sl": round(sl, 2),
        "original_sl": round(sl, 2),
        "tp1": round(tp1, 2) if tp1 > 1000 else 0.0,
        "tp2": round(tp2, 2) if tp2 > 1000 else 0.0,
        "be_hit": False,
        "tp1_hit": False,
        "status": "OPEN",
        "source": source,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    ACTIVE_TRADES.append(trade)
    return trade


async def fetch_otl_json(url: str, timeout: float = 8.0):
    """নিরাপদভাবে OTL থেকে JSON আনবে; খালি বা HTML এলে পরিষ্কার এরর দেবে।"""
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
        r = await client.get(url, headers=otl_headers())
        text = (r.text or "").strip()
        if r.status_code != 200:
            raise RuntimeError(f"OTL HTTP {r.status_code}: {text[:120] or 'Empty response'}")
        if not text:
            raise RuntimeError("OTL থেকে খালি রেসপন্স এসেছে (Cookie মেয়াদ শেষ হতে পারে)")
        try:
            return r.json()
        except Exception:
            raise RuntimeError(f"OTL নন-JSON রেসপন্স দিয়েছে (HTTP {r.status_code}): {text[:120]}")


async def send_telegram_message(text: str):
    if "আপনার_BOT_TOKEN" in TELEGRAM_BOT_TOKEN or "আপনার_CHANNEL" in TELEGRAM_CHAT_ID:
        return {"ok": False, "error": "main.py ফাইলে TELEGRAM_BOT_TOKEN এবং TELEGRAM_CHAT_ID বসানো হয়নি!"}
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.post(url, json=payload)
            return r.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}


async def send_telegram_photo(image_bytes: bytes, caption: str):
    if "আপনার_BOT_TOKEN" in TELEGRAM_BOT_TOKEN or "আপনার_CHANNEL" in TELEGRAM_CHAT_ID:
        return {"ok": False, "error": "main.py ফাইলে TELEGRAM_BOT_TOKEN এবং TELEGRAM_CHAT_ID বসানো হয়নি!"}
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    safe_caption = caption[:1020] if len(caption) > 1020 else caption
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "caption": safe_caption,
    }
    files = {
        "photo": ("chart.png", image_bytes, "image/png"),
    }
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            r = await client.post(url, data=data, files=files)
            return r.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ===== 1. MAIN DASHBOARD (index.html) =====
@app.get("/")
async def serve_index():
    index_path = BASE_DIR / "index.html"
    if not index_path.exists():
        return JSONResponse({"ok": False, "error": "index.html ফাইলটি এই ফোল্ডারে পাওয়া যায়নি!"}, status_code=404)
    return FileResponse(index_path)


# ===== 2. LIVE SPOT GOLD PRICE =====
@app.get("/api/gold-price")
async def get_gold_price():
    now = time.time()
    if CACHE["gold_price"]["data"] and now - CACHE["gold_price"]["ts"] < 4:
        return CACHE["gold_price"]["data"]
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            r = await client.get("https://api.gold-api.com/price/XAU")
            d = r.json()
            CACHE["gold_price"] = {"ts": now, "data": d}
            return d
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ===== 3. CME FUTURES (GC=F) =====
@app.get("/api/cme-gold")
async def get_cme_gold():
    now = time.time()
    if CACHE["cme_gold"]["data"] and now - CACHE["cme_gold"]["ts"] < 30:
        return CACHE["cme_gold"]["data"]
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1m&range=1d"
        headers = {"User-Agent": "Mozilla/5.0"}
        async with httpx.AsyncClient(timeout=6.0) as client:
            r = await client.get(url, headers=headers)
            d = r.json()
            price = d["chart"]["result"][0]["meta"]["regularMarketPrice"]
            res = {"ok": True, "price": float(price)}
            CACHE["cme_gold"] = {"ts": now, "data": res}
            return res
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ===== 4. OTL OPTIONS FLOW (BUBBLES) =====
@app.get("/api/otl-bubbles")
async def get_otl_bubbles():
    now = time.time()
    if CACHE["otl_bubbles"]["data"] and now - CACHE["otl_bubbles"]["ts"] < 4:
        return CACHE["otl_bubbles"]["data"]
    try:
        data = await fetch_otl_json("https://live.otldata.com/api/bubbles", timeout=7.0)
        trades = data if isinstance(data, list) else data.get("trades", data.get("data", []))
        res = {"ok": True, "trades": trades}
        CACHE["otl_bubbles"] = {"ts": now, "data": res}
        return res
    except Exception as e:
        return {"ok": False, "error": str(e), "trades": []}


# ===== 5. OTL CONTRACTS =====
@app.get("/api/otl-contracts")
async def get_otl_contracts():
    now = time.time()
    if CACHE["otl_contracts"]["data"] and now - CACHE["otl_contracts"]["ts"] < 30:
        return CACHE["otl_contracts"]["data"]
    try:
        data = await fetch_otl_json("https://live.otldata.com/api/contracts", timeout=7.0)
        res = {"ok": True, "data": data}
        CACHE["otl_contracts"] = {"ts": now, "data": res}
        return res
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ===== 6. OTL PROFILE BY CONTRACT =====
@app.get("/api/otl-profile/{symbol}")
async def get_otl_profile(symbol: str):
    try:
        data = await fetch_otl_json(f"https://live.otldata.com/api/profile/{symbol}", timeout=8.0)
        return {"ok": True, "data": data}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ===== 7. OTL SNAPSHOTS (GEX, GAMMA FLIP, IV, MAX PAIN) =====
@app.get("/api/otl-snapshots")
async def get_otl_snapshots(hours: int = 1, limit: int = 1):
    now = time.time()
    if CACHE["otl_snapshots"]["data"] and now - CACHE["otl_snapshots"]["ts"] < 12:
        return CACHE["otl_snapshots"]["data"]
    try:
        data = await fetch_otl_json(
            f"https://live.otldata.com/api/snapshots?hours={hours}&limit={limit}", timeout=8.0
        )
        res = {"ok": True, "data": data}
        CACHE["otl_snapshots"] = {"ts": now, "data": res}
        return res
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ===== 8. QUANT EXTRA =====
@app.get("/api/quant-extra")
async def get_quant_extra():
    return {"ok": False, "error": "NO CSV"}


# ===== 8.5 ACTIVE TRADES STATUS (চেক করার জন্য) =====
@app.get("/api/active-trades")
async def get_active_trades():
    return {"ok": True, "trades": ACTIVE_TRADES}


# ===== 9. MANUAL SIGNAL & CHART SNAPSHOT ENDPOINT (@GoldFXZbot বাটন) =====
@app.post("/api/send-signal")
async def send_manual_signal(req: Request):
    body = await req.json()
    side = str(body.get("side", "BUY")).upper()
    entry = body.get("entry", "Market")
    sl = body.get("sl", "-")
    tp1 = body.get("tp1", "-")
    tp2 = body.get("tp2", "")
    note = body.get("note", "")
    caption = body.get("caption", "")
    chart_image = body.get("chart_image")

    # ম্যানুয়ালি Send BUY/SELL পাঠালেও সেটিকে Active Trade Tracker-এ যুক্ত করা
    if side in ("BUY", "SELL"):
        e_val = parse_price(entry)
        sl_val = parse_price(sl)
        tp1_val = parse_price(tp1)
        tp2_val = parse_price(tp2)
        if e_val > 1000 and sl_val > 1000:
            register_active_trade(side, e_val, sl_val, tp1_val, tp2_val, source="MANUAL")

    if chart_image and isinstance(chart_image, str):
        try:
            b64_data = chart_image.split(",", 1)[1] if "," in chart_image else chart_image
            img_bytes = base64.b64decode(b64_data)
            photo_caption = caption or note or f"XAUUSD {side} UPDATE\nEntry: {entry} | SL: {sl} | TP1: {tp1}"
            return await send_telegram_photo(img_bytes, photo_caption)
        except Exception as e:
            return {"ok": False, "error": f"Image decode error: {e}"}

    emoji = "🟢" if side == "BUY" else ("🔴" if side == "SELL" else "📊")
    msg = (
        f"{emoji} <b>XAUUSD {side} SETUP</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📍 <b>Entry:</b> <code>{entry}</code>\n"
        f"🛑 <b>SL:</b> <code>{sl}</code>\n"
        f"🎯 <b>TP1:</b> <code>{tp1}</code>\n"
    )
    if tp2:
        msg += f"🎯 <b>TP2:</b> <code>{tp2}</code>\n"
    if note:
        msg += f"📝 <b>Note:</b> {note}\n"
    msg += f"━━━━━━━━━━━━━━━━━━\n"
    msg += f"⏰ <i>Sent via Gold Terminal (@GoldFXZbot)</i>"

    return await send_telegram_message(msg)


# ===== 10. AUTO-ENTRY BACKGROUND WATCHER =====
async def auto_entry_watcher():
    await asyncio.sleep(10)
    while True:
        try:
            if AUTO_ENTRY_ENABLED:
                bubbles = await get_otl_bubbles()
                gold = await get_gold_price()
                spot = float(gold.get("price", 0)) if isinstance(gold, dict) and gold.get("price") else 0

                if bubbles.get("ok") and spot > 1000:
                    trades = bubbles.get("trades", [])
                    buy_prem = 0.0
                    sell_prem = 0.0

                    for t in trades:
                        prem = float(t.get("premium", 0) or 0)
                        ic = str(t.get("instrument_class", "")).upper()
                        side = str(t.get("side", "")).upper()
                        if side == "LONG" and ic == "C":
                            buy_prem += prem
                        elif side == "LONG" and ic == "P":
                            sell_prem += prem

                    now = time.time()
                    if buy_prem >= 500000 and buy_prem > sell_prem * 1.5 and (now - LAST_SIGNAL_TIME["BUY"] > AUTO_SIGNAL_COOLDOWN_SEC):
                        LAST_SIGNAL_TIME["BUY"] = now
                        sl = round(spot - 7.0, 2)
                        tp1 = round(spot + 10.0, 2)
                        tp2 = round(spot + 20.0, 2)
                        register_active_trade("BUY", spot, sl, tp1, tp2, source="AUTO")
                        msg = (
                            f"🟢 <b>AUTO XAUUSD BUY SETUP</b>\n"
                            f"━━━━━━━━━━━━━━━━━━\n"
                            f"📍 <b>Entry:</b> <code>{spot:.2f}</code>\n"
                            f"🛑 <b>SL:</b> <code>{sl:.2f}</code>\n"
                            f"🎯 <b>TP1:</b> <code>{tp1:.2f}</code>\n"
                            f"🎯 <b>TP2:</b> <code>{tp2:.2f}</code>\n"
                            f"🛡️ <b>BE Trigger:</b> +${BE_TRIGGER_DOLLARS:.2f} (locks +${BE_LOCK_DOLLARS:.2f})\n"
                            f"📊 <b>OTL Flow:</b> Call ${buy_prem/1e6:.2f}M vs Put ${sell_prem/1e6:.2f}M\n"
                            f"━━━━━━━━━━━━━━━━━━\n"
                            f"🤖 <i>@GoldFXZbot Auto Engine</i>"
                        )
                        await send_telegram_message(msg)

                    elif sell_prem >= 500000 and sell_prem > buy_prem * 1.5 and (now - LAST_SIGNAL_TIME["SELL"] > AUTO_SIGNAL_COOLDOWN_SEC):
                        LAST_SIGNAL_TIME["SELL"] = now
                        sl = round(spot + 7.0, 2)
                        tp1 = round(spot - 10.0, 2)
                        tp2 = round(spot - 20.0, 2)
                        register_active_trade("SELL", spot, sl, tp1, tp2, source="AUTO")
                        msg = (
                            f"🔴 <b>AUTO XAUUSD SELL SETUP</b>\n"
                            f"━━━━━━━━━━━━━━━━━━\n"
                            f"📍 <b>Entry:</b> <code>{spot:.2f}</code>\n"
                            f"🛑 <b>SL:</b> <code>{sl:.2f}</code>\n"
                            f"🎯 <b>TP1:</b> <code>{tp1:.2f}</code>\n"
                            f"🎯 <b>TP2:</b> <code>{tp2:.2f}</code>\n"
                            f"🛡️ <b>BE Trigger:</b> +${BE_TRIGGER_DOLLARS:.2f} (locks +${BE_LOCK_DOLLARS:.2f})\n"
                            f"📊 <b>OTL Flow:</b> Put ${sell_prem/1e6:.2f}M vs Call ${buy_prem/1e6:.2f}M\n"
                            f"━━━━━━━━━━━━━━━━━━\n"
                            f"🤖 <i>@GoldFXZbot Auto Engine</i>"
                        )
                        await send_telegram_message(msg)
        except Exception:
            pass
        await asyncio.sleep(30)


# ===== 11. ACTIVE TRADE TRACKER (BE / TP1 / TP2 / SL অটো-আপডেট) =====
async def track_active_trades():
    """প্রতি ৫ সেকেন্ডে লাইভ প্রাইস চেক করে BE, TP1, TP2 এবং SL হিট হলে Telegram-এ আপডেট পাঠাবে।"""
    await asyncio.sleep(5)
    while True:
        try:
            open_trades = [t for t in ACTIVE_TRADES if t["status"] == "OPEN"]
            if open_trades:
                gold = await get_gold_price()
                spot = float(gold.get("price", 0)) if isinstance(gold, dict) and gold.get("price") else 0
                if spot > 1000:
                    for t in open_trades:
                        side = t["side"]
                        entry = t["entry"]
                        sl = t["sl"]
                        tp1 = t["tp1"]
                        tp2 = t["tp2"]
                        pnl = (spot - entry) if side == "BUY" else (entry - spot)

                        # 1) Breakeven (BE) চেক (+$5.00 প্রফিট হলে SL সরিয়ে +$0.30 এ লক করবে)
                        if not t["be_hit"] and pnl >= BE_TRIGGER_DOLLARS:
                            t["be_hit"] = True
                            new_sl = round(entry + BE_LOCK_DOLLARS, 2) if side == "BUY" else round(entry - BE_LOCK_DOLLARS, 2)
                            t["sl"] = new_sl
                            sl = new_sl
                            msg = (
                                f"🛡️ <b>BREAKEVEN TRIGGERED — {side} #{t['id']}</b>\n"
                                f"━━━━━━━━━━━━━━━━━━\n"
                                f"📍 <b>Entry:</b> <code>${entry:.2f}</code>\n"
                                f"⚡ <b>Live Spot:</b> <code>${spot:.2f}</code> (+${pnl:.2f})\n"
                                f"🔒 <b>New SL (Locked):</b> <code>${new_sl:.2f}</code> (+${BE_LOCK_DOLLARS:.2f})\n"
                                f"━━━━━━━━━━━━━━━━━━\n"
                                f"🤖 <i>@GoldFXZbot Trade Tracker</i>"
                            )
                            await send_telegram_message(msg)

                        # 2) TP1 চেক
                        if not t["tp1_hit"] and tp1 > 1000:
                            hit_tp1 = (spot >= tp1) if side == "BUY" else (spot <= tp1)
                            if hit_tp1:
                                t["tp1_hit"] = True
                                msg = (
                                    f"🎯 <b>TP1 HIT — {side} #{t['id']}</b>\n"
                                    f"━━━━━━━━━━━━━━━━━━\n"
                                    f"📍 <b>Entry:</b> <code>${entry:.2f}</code>\n"
                                    f"✅ <b>TP1:</b> <code>${tp1:.2f}</code> (+${abs(tp1 - entry):.2f})\n"
                                    f"⚡ <b>Live Spot:</b> <code>${spot:.2f}</code>\n"
                                    f"━━━━━━━━━━━━━━━━━━\n"
                                    f"🤖 <i>@GoldFXZbot Trade Tracker</i>"
                                )
                                await send_telegram_message(msg)
                                if tp2 <= 1000:
                                    t["status"] = "CLOSED"
                                    continue

                        # 3) TP2 চেক
                        if tp2 > 1000:
                            hit_tp2 = (spot >= tp2) if side == "BUY" else (spot <= tp2)
                            if hit_tp2:
                                t["status"] = "CLOSED"
                                msg = (
                                    f"🏆 <b>TP2 HIT — TRADE CLOSED ({side} #{t['id']})</b>\n"
                                    f"━━━━━━━━━━━━━━━━━━\n"
                                    f"📍 <b>Entry:</b> <code>${entry:.2f}</code>\n"
                                    f"✅ <b>TP2:</b> <code>${tp2:.2f}</code> (+${abs(tp2 - entry):.2f})\n"
                                    f"⚡ <b>Live Spot:</b> <code>${spot:.2f}</code>\n"
                                    f"━━━━━━━━━━━━━━━━━━\n"
                                    f"🤖 <i>@GoldFXZbot Trade Tracker</i>"
                                )
                                await send_telegram_message(msg)
                                continue

                        # 4) SL / BE SL চেক
                        hit_sl = (spot <= sl) if side == "BUY" else (spot >= sl)
                        if hit_sl:
                            t["status"] = "CLOSED"
                            if t["be_hit"]:
                                header = f"⚪ <b>BREAKEVEN SL HIT — {side} #{t['id']}</b>"
                                detail = f"🔒 <b>Closed at BE:</b> <code>${sl:.2f}</code> (+${BE_LOCK_DOLLARS:.2f})"
                            else:
                                header = f"🛑 <b>SL HIT — {side} #{t['id']}</b>"
                                detail = f"🛑 <b>SL:</b> <code>${sl:.2f}</code> (-${abs(entry - sl):.2f})"
                            msg = (
                                f"{header}\n"
                                f"━━━━━━━━━━━━━━━━━━\n"
                                f"📍 <b>Entry:</b> <code>${entry:.2f}</code>\n"
                                f"{detail}\n"
                                f"⚡ <b>Live Spot:</b> <code>${spot:.2f}</code>\n"
                                f"━━━━━━━━━━━━━━━━━━\n"
                                f"🤖 <i>@GoldFXZbot Trade Tracker</i>"
                            )
                            await send_telegram_message(msg)
        except Exception:
            pass
        await asyncio.sleep(5)


@app.on_event("startup")
async def on_startup():
    asyncio.create_task(auto_entry_watcher())
    asyncio.create_task(track_active_trades())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
