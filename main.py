import base64
import io
import os
import time
from typing import Optional

import requests
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="GOLD TERMINAL // Institutional Quant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= ENVIRONMENT VARIABLES (Render-এ সেট করবেন) =================
FXTP_BASE_URL = "https://dash.fxtpstream.uk/api"
FXTP_COOKIE = os.getenv("FXTP_COOKIE", "")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

OTL_BASE_URL = os.getenv("OTL_BASE_URL", "https://live.otldata.com")
OTL_COOKIE = os.getenv("OTL_COOKIE", "")


def _fxtp_headers():
    return {
        "Cookie": FXTP_COOKIE,
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json",
        "Referer": "https://dash.fxtpstream.uk/workspace",
    }


def _otl_headers():
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json",
    }
    if OTL_COOKIE:
        headers["Cookie"] = OTL_COOKIE
    return headers


# ================= FRONTEND ROUTE =================
@app.get("/", response_class=HTMLResponse)
def serve_index():
    if os.path.exists("index.html"):
        return FileResponse("index.html")
    return HTMLResponse("<h2>index.html not found in repository.</h2>", status_code=404)


@app.get("/health")
def health():
    return {
        "ok": True,
        "fxtp_cookie_set": bool(FXTP_COOKIE),
        "telegram_set": bool(TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID),
        "ts": int(time.time()),
    }


# ================= FXTP STREAM (XAUUSD CFD & GLD TICK) =================
@app.get("/api/fxtp-bars")
def get_fxtp_bars(tf: int = Query(5), bars: int = Query(200)):
    if not FXTP_COOKIE:
        return {"ok": False, "error": "FXTP_COOKIE missing in Render Environment"}

    from_ts = int(time.time()) - (bars * tf * 60)
    url = f"{FXTP_BASE_URL}/xbars?src=cfd&root=GC&tf={tf}&from={from_ts}"
    try:
        r = requests.get(url, headers=_fxtp_headers(), timeout=10)
        if r.status_code != 200:
            return {"ok": False, "status": r.status_code, "error": r.text[:250]}
        data = r.json()
        t_list = data.get("t", [])
        o_list = data.get("o", [])
        h_list = data.get("h", [])
        l_list = data.get("l", [])
        c_list = data.get("c", [])
        v_list = data.get("v", [])
        candles = []
        for i in range(len(t_list)):
            candles.append({
                "time": int(t_list[i]) * 1000,
                "open": float(o_list[i]),
                "high": float(h_list[i]),
                "low": float(l_list[i]),
                "close": float(c_list[i]),
                "vol": float(v_list[i]) if i < len(v_list) else 0.0,
            })
        return {
            "ok": True,
            "sym": data.get("sym", "XAUUSD"),
            "tf": data.get("tf", tf),
            "last": data.get("last"),
            "candles": candles,
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.get("/api/fxtp-tick")
def get_fxtp_tick(ticker: str = Query("GLD"), day: str = Query("")):
    if not FXTP_COOKIE:
        return {"ok": False, "error": "FXTP_COOKIE missing in Render Environment"}
    if not day:
        day = time.strftime("%Y%m%d", time.gmtime())
    url = f"{FXTP_BASE_URL}/tick?ticker={ticker}&day={day}"
    try:
        r = requests.get(url, headers=_fxtp_headers(), timeout=10)
        if r.status_code != 200:
            return {"ok": False, "status": r.status_code, "error": r.text[:250]}
        return {"ok": True, "data": r.json()}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ================= LIVE SPOT GOLD & CME =================
@app.get("/api/gold-price")
def get_gold_price():
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", timeout=5)
        if r.status_code == 200:
            d = r.json()
            if "price" in d:
                return {"ok": True, "price": float(d["price"]), "source": "gold-api"}
    except Exception:
        pass
    return {"ok": False, "error": "Spot gold price unavailable"}


@app.get("/api/cme-gold")
def get_cme_gold():
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1m&range=1d"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=6)
        if r.status_code == 200:
            meta = r.json().get("chart", {}).get("result", [{}])[0].get("meta", {})
            price = meta.get("regularMarketPrice")
            if price:
                return {"ok": True, "price": float(price)}
    except Exception as e:
        return {"ok": False, "error": str(e)}
    return {"ok": False, "error": "CME GC=F unavailable"}


# ================= OTL DATA PROXY ENDPOINTS =================
@app.get("/api/otl-bubbles")
def get_otl_bubbles():
    try:
        r = requests.get(f"{OTL_BASE_URL}/api/trades", headers=_otl_headers(), timeout=8)
        if r.status_code == 200:
            return {"ok": True, "trades": r.json()}
        return {"ok": False, "error": f"OTL status {r.status_code}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.get("/api/otl-contracts")
def get_otl_contracts():
    try:
        r = requests.get(f"{OTL_BASE_URL}/api/contracts", headers=_otl_headers(), timeout=8)
        if r.status_code == 200:
            return {"ok": True, "data": r.json()}
        return {"ok": False, "error": f"OTL status {r.status_code}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.get("/api/otl-profile/{symbol}")
def get_otl_profile(symbol: str):
    try:
        r = requests.get(f"{OTL_BASE_URL}/api/profile/{symbol}", headers=_otl_headers(), timeout=10)
        if r.status_code == 200:
            return {"ok": True, "data": r.json()}
        return {"ok": False, "error": f"OTL status {r.status_code}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.get("/api/otl-snapshots")
def get_otl_snapshots(hours: int = 1, limit: int = 1):
    try:
        r = requests.get(
            f"{OTL_BASE_URL}/api/snapshots?hours={hours}&limit={limit}",
            headers=_otl_headers(),
            timeout=9,
        )
        if r.status_code == 200:
            return {"ok": True, "data": r.json()}
        return {"ok": False, "error": f"OTL status {r.status_code}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.get("/api/quant-extra")
def get_quant_extra():
    return {
        "ok": True,
        "vanna_flip": None,
        "vanna_magnet": None,
        "charm_pin": None,
    }


# ================= TELEGRAM SIGNAL (@GoldFXZbot) =================
class SignalPayload(BaseModel):
    side: str
    entry: Optional[str] = ""
    sl: Optional[str] = ""
    tp1: Optional[str] = ""
    tp2: Optional[str] = ""
    note: Optional[str] = ""
    caption: Optional[str] = ""
    chart_image: Optional[str] = None
    timeframe: Optional[str] = "1m"
    contract: Optional[str] = ""


@app.post("/api/send-signal")
def send_signal(payload: SignalPayload):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return {
            "ok": False,
            "error": "TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID missing in Render Environment",
        }

    caption = payload.caption or payload.note or f"XAU/USD {payload.side} SIGNAL"

    try:
        if payload.chart_image and "," in payload.chart_image:
            b64_data = payload.chart_image.split(",", 1)[1]
            img_bytes = base64.b64decode(b64_data)
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
            files = {"photo": ("chart.png", io.BytesIO(img_bytes), "image/png")}
            data = {"chat_id": TELEGRAM_CHAT_ID, "caption": caption[:1024]}
            r = requests.post(url, data=data, files=files, timeout=15)
        else:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
            data = {"chat_id": TELEGRAM_CHAT_ID, "text": caption}
            r = requests.post(url, json=data, timeout=15)

        return r.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}
