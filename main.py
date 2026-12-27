import os
import re
import csv
import json
import html
import math
import time
import threading
import requests
from datetime import datetime, timezone, timedelta
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="Gold Institutional Flow Terminal")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://live.otldata.com", "*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= ENVIRONMENT VARIABLES (SAME NAMES) =================
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
OTL_COOKIE = os.getenv("OTL_COOKIE", "")
OTL_EMAIL = os.getenv("OTL_EMAIL", "")
OTL_PASSWORD = os.getenv("OTL_PASSWORD", "")

# Optional CSV feed for Vanna/Charm/Term Structure/Model Probabilities
QUANT_CSV_PATH = os.getenv("QUANT_CSV_PATH", "data file.csv")
REQUIRE_QUANT_PROB_FILTER = os.getenv("REQUIRE_QUANT_PROB_FILTER", "false").lower() == "true"
MIN_QUANT_PROB_PCT = float(os.getenv("MIN_QUANT_PROB_PCT", "38.0"))

OTL_MIN_PREMIUM = os.getenv("OTL_MIN_PREMIUM", "90000")
WHALE_ENABLED = os.getenv("WHALE_ALERT_ENABLED", "true").lower() == "true"
WHALE_MIN_PREMIUM = float(os.getenv("WHALE_MIN_PREMIUM", "200000"))

AUTO_ENABLED = os.getenv("AUTO_SIGNAL_ENABLED", "true").lower() == "true"
CHECK_INTERVAL = int(os.getenv("AUTO_CHECK_INTERVAL", "3"))            # seconds
COOLDOWN_SECONDS = int(os.getenv("AUTO_COOLDOWN", "900"))              # 15 min after TP2/BE
SL_COOLDOWN_SECONDS = int(os.getenv("AUTO_SL_COOLDOWN", "1800"))       # 30 min after SL
ZONE_COOLDOWN_SECONDS = int(os.getenv("AUTO_ZONE_COOLDOWN", "3600"))   # 60 min per zone/bucket

# Entry & Risk Config
AUTO_ENTRY_MODE = os.getenv("AUTO_ENTRY_MODE", "PULLBACK").upper()     # "PULLBACK" or "MARKET"
ENTRY_ZONE_WIDTH = float(os.getenv("ENTRY_ZONE_WIDTH", "3.00"))        # $3.00 wide zone
PULLBACK_OFFSET = float(os.getenv("PULLBACK_OFFSET", "1.00"))          # min pullback from live price
MAX_PENDING_DISTANCE = float(os.getenv("MAX_PENDING_DISTANCE", "6.00"))
PENDING_EXPIRY_SECONDS = int(os.getenv("PENDING_EXPIRY_SECONDS", "2700"))  # 45 min

ZONE_TOLERANCE = float(os.getenv("ZONE_TOLERANCE", "5.00"))            # tuned: ±$5.00 around live zone
SL_POINTS = float(os.getenv("SL_POINTS", "7.00"))                      # -$7.00 from midpoint
TP1_POINTS = float(os.getenv("TP1_POINTS", "10.00"))                   # +$10.00 from midpoint
TP2_POINTS = float(os.getenv("TP2_POINTS", "20.00"))                   # +$20.00 from midpoint
BE_TRIGGER = float(os.getenv("BE_TRIGGER", "5.00"))                    # +$5.00 moves SL to BE
BE_LOCK_OFFSET = float(os.getenv("BE_LOCK_OFFSET", "0.30"))            # +$0.30 spread cushion at BE

# Institutional Flow & Confluence Filter Config
FLOW_WINDOW_MINUTES = int(os.getenv("FLOW_WINDOW_MINUTES", "60"))      # recent OTL window
FLOW_RATIO_MIN = float(os.getenv("FLOW_RATIO_MIN", "1.45"))            # tuned: filters weak 1.1-1.2:1 without deadlock
MIN_FLOW_TRADES = int(os.getenv("MIN_FLOW_TRADES", "2"))               # tuned: min recent trades
MIN_SIDE_PREMIUM = float(os.getenv("MIN_SIDE_PREMIUM", "150000"))      # min dominant side $
NTM_RANGE = float(os.getenv("NTM_RANGE", "60.0"))                      # ±$60 around reference strike
NTM_CONFIRM_RATIO = float(os.getenv("NTM_CONFIRM_RATIO", "1.20"))      # prevent opposing NTM flow

ZONE_LOOKBACK_HOURS = int(os.getenv("ZONE_LOOKBACK_HOURS", "4"))       # splash cluster window
ZONE_BIN_SIZE = float(os.getenv("ZONE_BIN_SIZE", "2.5"))               # matches chart Zone: $2.5
SPLASH_ZONE_MIN_NET = float(os.getenv("SPLASH_ZONE_MIN_NET", "120000"))
OPP_ZONE_BLOCK_DIST = float(os.getenv("OPP_ZONE_BLOCK_DIST", "4.50"))  # block BUY below SELL ZONE

REQUIRE_TREND_FILTER = os.getenv("REQUIRE_TREND_FILTER", "true").lower() == "true"
MOM_BLOCK_15M = float(os.getenv("MOM_BLOCK_15M", "2.50"))              # block opposing 15m impulse
MOM_BLOCK_30M = float(os.getenv("MOM_BLOCK_30M", "4.00"))              # block opposing 30m impulse

# Price Feed & Anti-Spike Guards
MAX_CME_GAP_ABS = float(os.getenv("MAX_CME_GAP_ABS", "120.0"))
MAX_CME_STALE_SEC = int(os.getenv("MAX_CME_STALE_SEC", "2400"))        # 40 min GC=F delay tolerance
MAX_FALLBACK_DIFF = float(os.getenv("MAX_FALLBACK_DIFF", "3.0"))       # PAXG vs XAU guard
MAX_SINGLE_TICK_JUMP = float(os.getenv("MAX_SINGLE_TICK_JUMP", "12.0"))
CONFIRM_TICKS = int(os.getenv("CONFIRM_TICKS", "2"))                   # 2 consecutive ticks (~6s)

STATE_FILE = "auto_state.json"
MT4_HISTORY_FILE = "mt4_candles_history.json"
OTL_TRADES_HISTORY_FILE = "otl_trades_history.json"
MAX_CANDLES_PER_TF = 10000
MAX_OTL_TRADES_HISTORY = 10000
BD_TZ = timezone(timedelta(hours=6))

TF_MS = {
    "1m": 60_000,
    "5m": 300_000,
    "15m": 900_000,
    "30m": 1_800_000,
    "1h": 3_600_000,
}

# ================= OTL LOCAL BRIDGE & PERSISTENT BUBBLE HISTORY =================
otl_push_lock = threading.Lock()
LATEST_OTL_PUSH = {
    "trades": None,
    "trades_map": {},  # {trade_id: trade_dict} for permanent history
    "snapshots": None,
    "contracts": None,
    "profiles": {},
    "chart_data": {},
    "updated_at": 0,
}
OTL_PUSH_MAX_AGE_SEC = 180  # 3 minutes freshness window
_last_otl_disk_save = 0.0

def _otl_push_is_fresh() -> bool:
    with otl_push_lock:
        ts = LATEST_OTL_PUSH.get("updated_at", 0)
    return ts > 0 and (time.time() - ts) <= OTL_PUSH_MAX_AGE_SEC

def _save_otl_trades_history(force: bool = False):
    global _last_otl_disk_save
    now = time.time()
    if not force and (now - _last_otl_disk_save < 15.0):
        return
    _last_otl_disk_save = now
    tmp = f"{OTL_TRADES_HISTORY_FILE}.tmp"
    try:
        with otl_push_lock:
            trades_list = list(LATEST_OTL_PUSH["trades_map"].values())
        trades_list.sort(key=lambda t: _parse_ts_to_epoch(t.get("timestamp")) or 0.0)
        if len(trades_list) > MAX_OTL_TRADES_HISTORY:
            trades_list = trades_list[-MAX_OTL_TRADES_HISTORY:]
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(trades_list, f)
        os.replace(tmp, OTL_TRADES_HISTORY_FILE)
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass

def _load_otl_trades_history():
    if not os.path.exists(OTL_TRADES_HISTORY_FILE):
        return
    try:
        with open(OTL_TRADES_HISTORY_FILE, "r", encoding="utf-8") as f:
            items = json.load(f)
        if isinstance(items, list) and items:
            with otl_push_lock:
                for t in items:
                    if isinstance(t, dict):
                        tid = make_trade_id(t)
                        LATEST_OTL_PUSH["trades_map"][tid] = t
                merged = sorted(
                    LATEST_OTL_PUSH["trades_map"].values(),
                    key=lambda x: _parse_ts_to_epoch(x.get("timestamp")) or 0.0,
                    reverse=True,
                )
                LATEST_OTL_PUSH["trades"] = merged[:MAX_OTL_TRADES_HISTORY]
    except Exception:
        pass

def _merge_otl_trades(raw_trades) -> int:
    items = _extract_list(raw_trades)
    if not items:
        with otl_push_lock:
            return len(LATEST_OTL_PUSH["trades_map"])
    with otl_push_lock:
        tmap = LATEST_OTL_PUSH["trades_map"]
        for t in items:
            if isinstance(t, dict):
                tid = make_trade_id(t)
                tmap[tid] = t
        if len(tmap) > MAX_OTL_TRADES_HISTORY:
            sorted_items = sorted(
                tmap.items(),
                key=lambda kv: _parse_ts_to_epoch(kv[1].get("timestamp")) or 0.0,
            )
            tmap = dict(sorted_items[-MAX_OTL_TRADES_HISTORY:])
            LATEST_OTL_PUSH["trades_map"] = tmap
        merged = sorted(
            tmap.values(),
            key=lambda x: _parse_ts_to_epoch(x.get("timestamp")) or 0.0,
            reverse=True,
        )
        LATEST_OTL_PUSH["trades"] = merged
        count = len(merged)
    _save_otl_trades_history(force=False)
    return count

# ================= CLUSTERDELTA LIVE BRIDGE STATE =================
LATEST_CLUSTERDELTA = {
    "ok": False,
    "symbol": "XAUUSD",
    "tf": 1,
    "bid": 0.0,
    "ask": 0.0,
    "time": 0,
    "volbox0": 0.0,
    "volbox1": 0.0,
    "objects": [],
    "updated_at": 0,
}

# ================= MT4 LIVE CANDLES BRIDGE STATE (PER-TF HISTORY) =================
mt4_candles_lock = threading.Lock()
MT4_CANDLES_BY_TF = {tf: {} for tf in TF_MS}  # { "1m": {time_ms: candle_dict}, ... }
MT4_META = {
    "ok": False,
    "symbol": "XAUUSD",
    "updated_at": 0,
    "last_push_tf": "1m",
}
_last_mt4_disk_save = 0.0

def _normalize_tf(tf_raw) -> str:
    s = str(tf_raw or "").strip().lower()
    mapping = {
        "1": "1m", "m1": "1m", "1m": "1m", "1min": "1m",
        "5": "5m", "m5": "5m", "5m": "5m", "5min": "5m",
        "15": "15m", "m15": "15m", "15m": "15m", "15min": "15m",
        "30": "30m", "m30": "30m", "30m": "30m", "30min": "30m",
        "60": "1h", "h1": "1h", "1h": "1h", "60m": "1h",
    }
    return mapping.get(s, "1m")

def _normalize_candle(c: dict):
    if not isinstance(c, dict):
        return None
    try:
        t_raw = float(c.get("time", 0))
        if t_raw <= 0:
            return None
        t_ms = int(t_raw * 1000) if t_raw < 1e12 else int(t_raw)
        o = float(c.get("open", 0))
        h = float(c.get("high", o))
        l = float(c.get("low", o))
        cl = float(c.get("close", o))
        vol = float(c.get("vol", c.get("volume", 0)) or 0)
        bvol = float(c.get("buyVol", c.get("buy_vol", 0)) or 0)
        if not (math.isfinite(o) and math.isfinite(h) and math.isfinite(l) and math.isfinite(cl)):
            return None
        return {
            "time": t_ms,
            "open": o,
            "high": h,
            "low": l,
            "close": cl,
            "vol": max(0.0, vol),
            "buyVol": max(0.0, min(vol, bvol)) if vol > 0 else 0.0,
        }
    except Exception:
        return None

def _detect_tf_from_candles(candles: list, fallback_tf: str) -> str:
    if len(candles) >= 2:
        diffs = []
        for i in range(1, min(len(candles), 30)):
            d = abs(candles[i]["time"] - candles[i - 1]["time"])
            if d > 0:
                diffs.append(d)
        if diffs:
            diffs.sort()
            med = diffs[len(diffs) // 2]
            best_tf = min(TF_MS.keys(), key=lambda k: abs(TF_MS[k] - med))
            if abs(TF_MS[best_tf] - med) <= TF_MS[best_tf] * 0.35:
                return best_tf
    return fallback_tf

def _resample_candles(m1_list: list, target_tf: str) -> list:
    bar_ms = TF_MS.get(target_tf, 60_000)
    if bar_ms <= 60_000 or not m1_list:
        return list(m1_list)
    buckets = {}
    for c in m1_list:
        bt = (c["time"] // bar_ms) * bar_ms
        b = buckets.get(bt)
        if b is None:
            buckets[bt] = {
                "time": bt,
                "open": c["open"],
                "high": c["high"],
                "low": c["low"],
                "close": c["close"],
                "vol": c["vol"],
                "buyVol": c["buyVol"],
            }
        else:
            if c["high"] > b["high"]:
                b["high"] = c["high"]
            if c["low"] < b["low"]:
                b["low"] = c["low"]
            b["close"] = c["close"]
            b["vol"] += c["vol"]
            b["buyVol"] += c["buyVol"]
    return sorted(buckets.values(), key=lambda x: x["time"])

def _save_mt4_history(force: bool = False):
    global _last_mt4_disk_save
    now = time.time()
    if not force and (now - _last_mt4_disk_save < 15.0):
        return
    _last_mt4_disk_save = now
    tmp = f"{MT4_HISTORY_FILE}.tmp"
    try:
        payload = {
            "symbol": MT4_META["symbol"],
            "updated_at": MT4_META["updated_at"],
            "by_tf": {
                tf: sorted(cmap.values(), key=lambda x: x["time"])[-MAX_CANDLES_PER_TF:]
                for tf, cmap in MT4_CANDLES_BY_TF.items()
            },
        }
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f)
        os.replace(tmp, MT4_HISTORY_FILE)
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass

def _load_mt4_history():
    if not os.path.exists(MT4_HISTORY_FILE):
        return
    try:
        with open(MT4_HISTORY_FILE, "r", encoding="utf-8") as f:
            payload = json.load(f)
        by_tf = payload.get("by_tf", {})
        loaded_any = False
        with mt4_candles_lock:
            for tf in TF_MS:
                items = by_tf.get(tf, [])
                if isinstance(items, list):
                    for raw in items:
                        c = _normalize_candle(raw)
                        if c:
                            MT4_CANDLES_BY_TF[tf][c["time"]] = c
                            loaded_any = True
            if loaded_any:
                MT4_META["ok"] = True
                MT4_META["symbol"] = str(payload.get("symbol", "XAUUSD"))
                MT4_META["updated_at"] = int(payload.get("updated_at", int(time.time())))
    except Exception:
        pass

def _merge_candles_into_tf(tf: str, candles: list):
    cmap = MT4_CANDLES_BY_TF[tf]
    for c in candles:
        cmap[c["time"]] = c
    if len(cmap) > MAX_CANDLES_PER_TF:
        keys_to_drop = sorted(cmap.keys())[:-MAX_CANDLES_PER_TF]
        for k in keys_to_drop:
            del cmap[k]

def _get_tf_candles_list(tf: str, limit: int = 5000) -> list:
    tf = _normalize_tf(tf)
    with mt4_candles_lock:
        native = sorted(MT4_CANDLES_BY_TF[tf].values(), key=lambda x: x["time"])
        if tf == "1m":
            return native[-limit:] if limit > 0 else native
        m1_sorted = sorted(MT4_CANDLES_BY_TF["1m"].values(), key=lambda x: x["time"])

    resampled = _resample_candles(m1_sorted, tf) if m1_sorted else []
    if resampled and native:
        merged = {c["time"]: c for c in resampled}
        for c in native:
            merged[c["time"]] = c
        out = sorted(merged.values(), key=lambda x: x["time"])
    else:
        out = native if len(native) >= len(resampled) else resampled
    return out[-limit:] if limit > 0 else out

# ================= HELPERS =================
def _esc(val) -> str:
    return html.escape(str(val if val is not None else ""))

def _safe_float(val, default=None):
    try:
        if val is None or val == "":
            return default
        f = float(val)
        return f if math.isfinite(f) else default
    except Exception:
        return default

def parse_price_num(val, default=0.0):
    if val is None or val == "":
        return default
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).replace(",", "")
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
    if not nums:
        return default
    return round(sum(nums[:2]) / len(nums[:2]), 2) if len(nums) >= 2 else nums[0]

def _parse_ts_to_epoch(raw):
    if raw is None or raw == "":
        return None
    if isinstance(raw, (int, float)):
        v = float(raw)
        return v / 1000.0 if v > 1e12 else v
    s = str(raw).strip()
    try:
        v = float(s)
        return v / 1000.0 if v > 1e12 else v
    except Exception:
        pass
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except Exception:
        return None

def _extract_list(obj) -> list:
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for k in ("trades", "data", "results", "items", "snapshots", "contracts"):
            v = obj.get(k)
            if isinstance(v, list):
                return v
    return []

def _fmt_ratio(ratio: float) -> str:
    if ratio >= 99.0:
        return "ALL"
    return f"{ratio:.2f}:1"

def _fmt_pnl(move: float) -> str:
    return f"+${move:.2f}" if move >= 0 else f"-${abs(move):.2f}"

def _calc_ema(values: list, period: int):
    if len(values) < period:
        return None
    k = 2.0 / (period + 1.0)
    ema = sum(values[:period]) / period
    for v in values[period:]:
        ema = v * k + ema * (1.0 - k)
    return ema

def _gap_is_valid(spot_price, cme_price) -> bool:
    if spot_price is None or cme_price is None:
        return False
    return abs(cme_price - spot_price) <= MAX_CME_GAP_ABS

# ================= OTL LOCAL BRIDGE ENDPOINT =================
@app.post("/api/otl-push")
async def otl_push(request: Request):
    try:
        data = await request.json()
        t_count = 0
        if "trades" in data and data["trades"] is not None:
            t_count = _merge_otl_trades(data["trades"])
        with otl_push_lock:
            if "snapshots" in data and data["snapshots"] is not None:
                LATEST_OTL_PUSH["snapshots"] = data["snapshots"]
            if "contracts" in data and data["contracts"] is not None:
                LATEST_OTL_PUSH["contracts"] = data["contracts"]
            if "profiles" in data and isinstance(data["profiles"], dict):
                LATEST_OTL_PUSH["profiles"].update(data["profiles"])
            if "chart_data" in data and isinstance(data["chart_data"], dict):
                LATEST_OTL_PUSH["chart_data"].update(data["chart_data"])
            LATEST_OTL_PUSH["updated_at"] = int(time.time())
            if t_count == 0:
                t_count = len(LATEST_OTL_PUSH["trades_map"])
        return {"ok": True, "trades_count": t_count, "updated_at": LATEST_OTL_PUSH["updated_at"]}
    except Exception as e:
        return {"ok": False, "error": str(e)}

# ================= CLUSTERDELTA MT4 BRIDGE ENDPOINTS =================
@app.post("/api/clusterdelta-push")
async def clusterdelta_push(request: Request):
    global LATEST_CLUSTERDELTA
    try:
        data = await request.json()
        LATEST_CLUSTERDELTA = {
            "ok": True,
            "symbol": data.get("symbol", "XAUUSD"),
            "tf": data.get("tf", 1),
            "bid": data.get("bid", 0.0),
            "ask": data.get("ask", 0.0),
            "time": data.get("time", 0),
            "volbox0": data.get("volbox0", 0.0),
            "volbox1": data.get("volbox1", 0.0),
            "objects": data.get("objects", []),
            "updated_at": int(time.time()),
        }
        return {"ok": True, "received": len(LATEST_CLUSTERDELTA["objects"])}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.get("/api/clusterdelta-live")
def clusterdelta_live():
    return LATEST_CLUSTERDELTA

# ================= MT4 CANDLES BRIDGE ENDPOINTS =================
@app.post("/api/mt4-candles-push")
async def mt4_candles_push(request: Request):
    try:
        data = await request.json()
        raw_candles = data.get("candles", [])
        if not isinstance(raw_candles, list):
            return {"ok": False, "error": "candles must be a list"}

        parsed = []
        for rc in raw_candles:
            nc = _normalize_candle(rc)
            if nc is not None:
                parsed.append(nc)

        if not parsed:
            return {"ok": False, "error": "No valid candles in payload"}

        parsed.sort(key=lambda x: x["time"])
        req_tf = _normalize_tf(data.get("tf", "1m"))
        detected_tf = _detect_tf_from_candles(parsed, req_tf)

        with mt4_candles_lock:
            _merge_candles_into_tf(detected_tf, parsed)
            # If M1 candles arrive, auto-update all higher timeframes (5m, 15m, 30m, 1h)
            if detected_tf == "1m":
                m1_all = sorted(MT4_CANDLES_BY_TF["1m"].values(), key=lambda x: x["time"])
                for htf in ("5m", "15m", "30m", "1h"):
                    _merge_candles_into_tf(htf, _resample_candles(m1_all, htf))

            MT4_META["ok"] = True
            MT4_META["symbol"] = str(data.get("symbol", "XAUUSD"))
            MT4_META["updated_at"] = int(time.time())
            MT4_META["last_push_tf"] = detected_tf
            counts = {k: len(v) for k, v in MT4_CANDLES_BY_TF.items()}

        _save_mt4_history(force=False)
        return {
            "ok": True,
            "received": len(parsed),
            "stored_tf": detected_tf,
            "counts": counts,
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.get("/api/mt4-candles")
async def get_mt4_candles(
    tf: str = Query("5m"),
    limit: int = Query(5000, ge=1, le=MAX_CANDLES_PER_TF),
):
    norm_tf = _normalize_tf(tf)
    candles = _get_tf_candles_list(norm_tf, limit=limit)
    with mt4_candles_lock:
        counts = {k: len(v) for k, v in MT4_CANDLES_BY_TF.items()}
        symbol = MT4_META["symbol"]
        updated_at = MT4_META["updated_at"]
        ok = bool(MT4_META["ok"] or len(candles) > 0)
    return {
        "ok": ok,
        "symbol": symbol,
        "tf": norm_tf,
        "count": len(candles),
        "counts": counts,
        "candles": candles,
        "updated_at": updated_at,
    }

# ================= QUANT EXTRA CSV READER (VANNA / CHARM / TS / PROB) =================
_quant_csv_cache = {"mtime": 0.0, "data": None}
_quant_csv_lock = threading.Lock()

def read_quant_extra_csv(csv_path: str = QUANT_CSV_PATH):
    if not csv_path or not os.path.exists(csv_path):
        return {"ok": False, "error": f"CSV not found: {csv_path}"}
    try:
        mtime = os.path.getmtime(csv_path)
        with _quant_csv_lock:
            if _quant_csv_cache["data"] is not None and _quant_csv_cache["mtime"] == mtime:
                return _quant_csv_cache["data"]

        last_row = None
        with open(csv_path, "r", encoding="utf-8-sig", errors="replace") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row:
                    last_row = row

        if not last_row:
            return {"ok": False, "error": "CSV file is empty"}

        def gf(key, default=None):
            return _safe_float(last_row.get(key), default)

        def gs(key, default="--"):
            v = last_row.get(key)
            s = str(v).strip() if v is not None else ""
            return s if s else default

        prob_bull_raw = gf("prob_bullish")
        prob_bear_raw = gf("prob_bearish")
        prob_range_raw = gf("prob_range")

        def to_pct(v):
            if v is None:
                return None
            return round(v * 100.0, 1) if 0.0 <= v <= 1.0 else round(v, 1)

        payload = {
            "ok": True,
            "source": os.path.basename(csv_path),
            "timestamp": gs("timestamp", gs("datetime", datetime.now(BD_TZ).strftime("%H:%M:%S BDT"))),
            "vanna_magnet": gf("vanna_magnet_strike"),
            "vanna_flip": gf("vanna_flip"),
            "vanna_exp_m": gf("vanna_exposure_m"),
            "vanna_bias": gs("vanna_bias"),
            "charm_pin": gf("charm_pin_strike"),
            "charm_exp_m": gf("charm_exposure_m"),
            "ts_state": gs("ts_state"),
            "ts_ratio": gf("ts_ratio"),
            "iv_skew": gf("iv_skew"),
            "vrp_state": gs("vrp_state"),
            "prob_bull": to_pct(prob_bull_raw),
            "prob_bear": to_pct(prob_bear_raw),
            "prob_range": to_pct(prob_range_raw),
            "regime_transition": gs("regime_transition"),
            "urgency_score": gf("insider_urgency_score"),
            "surge_dir": gs("surge_dir"),
            "oi_matrix": gs("oi_matrix_regime"),
            "gamma_flip": gf("gamma_flip"),
            "dealer_regime": gs("dealer_regime"),
            "implied_bid_wall": gf("implied_bid_wall"),
            "implied_ask_wall": gf("implied_ask_wall"),
            "o_vwap": gf("o_vwap"),
        }
        with _quant_csv_lock:
            _quant_csv_cache["mtime"] = mtime
            _quant_csv_cache["data"] = payload
        return payload
    except Exception as e:
        return {"ok": False, "error": str(e)}

# ================= THREAD-SAFE OTL SESSION (COOKIE PRIORITY + BROWSER HEADERS) =================
otl_session = requests.Session()
otl_login_lock = threading.Lock()
otl_last_login_at = 0.0

OTL_BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Origin": "https://live.otldata.com",
    "Referer": "https://live.otldata.com/options/chart",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
}

def _clean_cookie_header(raw_cookie: str) -> str:
    c = (raw_cookie or "").strip().strip('"').strip("'")
    if c.lower().startswith("cookie:"):
        c = c[7:].strip()
    if c and "=" not in c:
        c = f"otl_sso={c}"
    return c

def otl_auto_login(force: bool = False) -> bool:
    global otl_last_login_at
    if not OTL_EMAIL or not OTL_PASSWORD:
        return False
    with otl_login_lock:
        has_cookie = "otl_sso" in otl_session.cookies.get_dict()
        if not force and has_cookie and (time.time() - otl_last_login_at < 30):
            return True
        if force and (time.time() - otl_last_login_at < 20):
            return has_cookie
        try:
            r = otl_session.post(
                "https://my.otldata.com/signin",
                data={
                    "next": "https://live.otldata.com/",
                    "email": OTL_EMAIL,
                    "password": OTL_PASSWORD,
                },
                headers={
                    "User-Agent": OTL_BROWSER_HEADERS["User-Agent"],
                    "Origin": "https://my.otldata.com",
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

def _is_otl_auth_failure(r: requests.Response) -> bool:
    if r.status_code in (401, 403):
        return True
    ctype = (r.headers.get("content-type") or "").lower()
    if "text/html" in ctype or "signin" in (r.url or "").lower():
        return True
    return False

def otl_get(url: str, timeout: int = 12):
    headers = dict(OTL_BROWSER_HEADERS)
    clean_env_cookie = _clean_cookie_header(OTL_COOKIE)

    # 1. Always prioritize OTL_COOKIE first (avoids 403 from Render auto-login)
    if clean_env_cookie:
        headers["Cookie"] = clean_env_cookie
        r = requests.get(url, headers=headers, timeout=timeout)
        if not _is_otl_auth_failure(r):
            return r
        # If env cookie expired/failed, fallback to auto-login if credentials exist
        if OTL_EMAIL and OTL_PASSWORD and otl_auto_login(force=True):
            headers.pop("Cookie", None)
            with otl_login_lock:
                cookies = dict(otl_session.cookies.get_dict())
            return requests.get(url, headers=headers, cookies=cookies, timeout=timeout)
        return r

    # 2. If no OTL_COOKIE is set, use session cookies / auto-login
    with otl_login_lock:
        cookies = dict(otl_session.cookies.get_dict())

    if "otl_sso" not in cookies and OTL_EMAIL and OTL_PASSWORD:
        if otl_auto_login(force=True):
            with otl_login_lock:
                cookies = dict(otl_session.cookies.get_dict())

    r = requests.get(url, headers=headers, cookies=cookies, timeout=timeout)
    if _is_otl_auth_failure(r) and OTL_EMAIL and OTL_PASSWORD:
        if otl_auto_login(force=True):
            with otl_login_lock:
                cookies = dict(otl_session.cookies.get_dict())
            r = requests.get(url, headers=headers, cookies=cookies, timeout=timeout)
    return r

# ================= TELEGRAM =================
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
        try:
            data = r.json()
            if not data.get("ok"):
                data["error"] = data.get("description") or f"Telegram HTTP {r.status_code}"
            return data
        except Exception:
            return {"ok": False, "error": f"Telegram HTTP {r.status_code}"}
    except Exception as e:
        print("Telegram send error:", e)
        return {"ok": False, "error": str(e)}

# ================= MARKET DATA ENDPOINTS (CACHED) =================
_gold_cache = {"price": None, "source": "", "ts": 0.0, "error": ""}
_gold_cache_lock = threading.Lock()
GOLD_CACHE_TTL = 2.0

@app.get("/api/quant-extra")
def get_quant_extra():
    return read_quant_extra_csv(QUANT_CSV_PATH)

@app.get("/api/gold-price")
def get_gold_price():
    now = time.time()
    with _gold_cache_lock:
        if _gold_cache["price"] is not None and (now - _gold_cache["ts"]) < GOLD_CACHE_TTL:
            return {"price": _gold_cache["price"], "source": _gold_cache["source"], "cached": True}

    err_msg = "No valid gold price returned"
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", timeout=4)
        p = _safe_float(r.json().get("price"))
        if p and p > 0:
            with _gold_cache_lock:
                _gold_cache.update({"price": p, "source": "gold-api", "ts": time.time(), "error": ""})
            return {"price": p, "source": "gold-api"}
    except Exception as e:
        err_msg = f"gold-api: {e}"

    try:
        r = requests.get("https://api.coinbase.com/v2/prices/PAXG-USD/spot", timeout=4)
        p = _safe_float(r.json().get("data", {}).get("amount"))
        if p and p > 0:
            with _gold_cache_lock:
                _gold_cache.update({"price": p, "source": "coinbase-paxg", "ts": time.time(), "error": ""})
            return {"price": p, "source": "coinbase-paxg"}
    except Exception as e:
        err_msg = f"{err_msg}; coinbase: {e}"

    with _gold_cache_lock:
        _gold_cache["error"] = err_msg
    return {"error": err_msg}

@app.get("/api/cme-gold")
def get_cme_gold():
    url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1m&range=1d"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get(url, headers=headers, timeout=8)
        if r.status_code != 200:
            return {"ok": False, "error": f"Yahoo HTTP {r.status_code}"}
        meta = r.json()["chart"]["result"][0]["meta"]
        price = float(meta["regularMarketPrice"])
        prev_close = float(meta.get("chartPreviousClose", price))
        return {"ok": True, "price": price, "prev_close": prev_close, "symbol": "GC=F"}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def _fetch_otl(path: str, timeout: int = 12):
    # Check local bridge push cache first
    if _otl_push_is_fresh():
        with otl_push_lock:
            if path.startswith("active-contracts") and LATEST_OTL_PUSH.get("contracts") is not None:
                return {"ok": True, "data": LATEST_OTL_PUSH["contracts"], "source": "local_bridge"}
            if path.startswith("snapshots") and LATEST_OTL_PUSH.get("snapshots") is not None:
                return {"ok": True, "data": LATEST_OTL_PUSH["snapshots"], "source": "local_bridge"}
            if path.startswith("profile/"):
                contract = path.split("profile/", 1)[1].split("?", 1)[0]
                if contract in LATEST_OTL_PUSH.get("profiles", {}):
                    return {"ok": True, "data": LATEST_OTL_PUSH["profiles"][contract], "source": "local_bridge"}
            if path.startswith("chart-data/"):
                contract = path.split("chart-data/", 1)[1].split("?", 1)[0]
                if contract in LATEST_OTL_PUSH.get("chart_data", {}):
                    return {"ok": True, "data": LATEST_OTL_PUSH["chart_data"][contract], "source": "local_bridge"}

    if not (OTL_EMAIL and OTL_PASSWORD) and not OTL_COOKIE:
        return {"ok": False, "error": "OTL credentials ba local bridge data set kora hoyni."}
    url = f"https://live.otldata.com/api/options/{path}"
    try:
        r = otl_get(url, timeout=timeout)
        if _is_otl_auth_failure(r):
            return {"ok": False, "error": f"OTL auth/login failed (HTTP {r.status_code}). Email/Password/Cookie check korun."}
        if r.status_code != 200:
            return {"ok": False, "error": f"OTL HTTP {r.status_code}"}
        return {"ok": True, "data": r.json()}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.get("/api/otl-bubbles")
def get_otl_bubbles():
    with otl_push_lock:
        has_history = len(LATEST_OTL_PUSH["trades_map"]) > 0
        history_trades = list(LATEST_OTL_PUSH["trades"] or [])
    if _otl_push_is_fresh() and has_history:
        return {"ok": True, "trades": history_trades, "count": len(history_trades), "source": "local_bridge_history"}

    if not (OTL_EMAIL and OTL_PASSWORD) and not OTL_COOKIE:
        if has_history:
            return {"ok": True, "trades": history_trades, "count": len(history_trades), "source": "saved_history"}
        return {"ok": False, "error": "OTL_EMAIL/OTL_PASSWORD, OTL_COOKIE ba local bridge set kora hoyni.", "trades": []}

    url = f"https://live.otldata.com/api/options/big-trades?min_premium={OTL_MIN_PREMIUM}&limit=2000"
    try:
        r = otl_get(url, timeout=10)
        if _is_otl_auth_failure(r):
            if has_history:
                return {"ok": True, "trades": history_trades, "count": len(history_trades), "source": "saved_history"}
            return {"ok": False, "error": f"OTL auth/login failed (HTTP {r.status_code}). Email/Password/Cookie check korun.", "trades": []}
        if r.status_code != 200:
            if has_history:
                return {"ok": True, "trades": history_trades, "count": len(history_trades), "source": "saved_history"}
            return {"ok": False, "error": f"OTL HTTP {r.status_code}", "trades": []}
        raw = r.json()
        _merge_otl_trades(raw)
        with otl_push_lock:
            merged_trades = list(LATEST_OTL_PUSH["trades"] or [])
        return {"ok": True, "trades": merged_trades, "count": len(merged_trades), "source": "otl_live_merged"}
    except Exception as e:
        if has_history:
            return {"ok": True, "trades": history_trades, "count": len(history_trades), "source": "saved_history"}
        return {"ok": False, "error": str(e), "trades": []}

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

@app.post("/api/send-signal")
def send_signal(sig: Signal):
    side_u = sig.side.upper()
    emoji = "🟢" if side_u == "BUY" else "🔴"
    msg = (
        f"{emoji} <b>GOLD {_esc(side_u)} ENTRY</b>\n"
        f"━━━━━━━━━━━━━━\n"
        f"📍 <b>Entry:</b> {_esc(sig.entry)}\n"
        f"🛑 <b>SL:</b> {_esc(sig.sl)}\n"
        f"🎯 <b>TP1:</b> {_esc(sig.tp1)}\n"
    )
    if sig.tp2:
        msg += f"🎯 <b>TP2:</b> {_esc(sig.tp2)}\n"
    if sig.note:
        msg += f"📝 <b>Note:</b> {_esc(sig.note)}\n"
    msg += f"━━━━━━━━━━━━━━\n<i>Sent via Gold Opt Terminal (@GoldFXZbot)</i>"
    res = send_telegram_message(msg)
    _record_tg_result(res)

    if res.get("ok") and side_u in ("BUY", "SELL"):
        e_val = parse_price_num(sig.entry, 0.0)
        sl_val = parse_price_num(sig.sl, 0.0)
        tp1_val = parse_price_num(sig.tp1, 0.0)
        tp2_val = parse_price_num(sig.tp2, 0.0)
        if e_val > 1000 and sl_val > 1000:
            if tp1_val <= 1000:
                tp1_val = round(e_val + TP1_POINTS, 2) if side_u == "BUY" else round(e_val - TP1_POINTS, 2)
            if tp2_val <= 1000:
                tp2_val = round(e_val + TP2_POINTS, 2) if side_u == "BUY" else round(e_val - TP2_POINTS, 2)
            _reset_confirms("active_sl", "active_tp1", "active_tp2", "active_be")
            with state_lock:
                auto_state["active_trade"] = {
                    "side": side_u,
                    "zone": "MANUAL",
                    "entry": e_val,
                    "sl": sl_val,
                    "tp1": tp1_val,
                    "tp2": tp2_val,
                    "be_sent": False,
                    "tp1_hit": False,
                    "opened_at": datetime.now(BD_TZ).strftime("%Y-%m-%d %H:%M:%S BDT"),
                }
                auto_state["gate_status"] = f"ACTIVE_{side_u}"
                auto_state["gate_reason"] = f"Tracking manual {side_u} at ${e_val:.2f}"
                save_state()
    return res

@app.post("/webhook")
async def webhook(request: Request):
    if WEBHOOK_SECRET:
        token = request.headers.get("X-Webhook-Secret", "")
        if token != WEBHOOK_SECRET:
            raise HTTPException(status_code=403, detail="Invalid secret")
    data = await request.json()
    sig = Signal(
        side=str(data.get("side", "BUY")).upper(),
        entry=str(data.get("entry", "Market")),
        sl=str(data.get("sl", "-")),
        tp1=str(data.get("tp1", "-")),
        tp2=str(data.get("tp2", "")),
        note=str(data.get("note", "Auto Webhook Alert")),
    )
    return send_signal(sig)

# ================= AUTO SIGNAL, CONFLUENCE, OCO & WHALE ENGINE =================
auto_state = {
    "enabled": AUTO_ENABLED,
    "entry_mode": AUTO_ENTRY_MODE,
    "whale_enabled": WHALE_ENABLED,
    "whale_min_premium": WHALE_MIN_PREMIUM,
    "whale_seeded": False,
    "sent_whale_ids": [],
    "last_whale_at": "",
    "active_trade": None,
    "pending_setup": None,
    "last_price": None,
    "last_price_source": "",
    "last_cme": None,
    "last_bias": "NEUTRAL",
    "last_check": "",
    "last_closed_at": 0.0,
    "last_close_reason": "",
    "last_signal_zone": "",
    "zone_cooldowns": {},
    "gate_status": "INIT",
    "gate_reason": "Starting engine...",
    "flow_metrics": {},
    "market_ctx": {},
    "quant_extra": {},
    "dynamic_zones": [],
    "splash_zones": [],
    "zone_debug": {},
    "last_error": "",
    "otl_error": "",
    "market_error": "",
    "zones_error": "",
    "tg_error": "",
    "last_tg": None,
}
state_lock = threading.Lock()

_price_guard = {"last_good": None, "last_good_ts": 0.0, "jump_price": None, "jump_count": 0}
_tick_confirms = {}

def _bump_confirm(key: str, active: bool) -> bool:
    if not active:
        _tick_confirms.pop(key, None)
        return False
    cnt = _tick_confirms.get(key, 0) + 1
    _tick_confirms[key] = cnt
    return cnt >= CONFIRM_TICKS

def _reset_confirms(*keys):
    for k in keys:
        _tick_confirms.pop(k, None)

def save_state():
    tmp_path = f"{STATE_FILE}.tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(auto_state, f)
        os.replace(tmp_path, STATE_FILE)
    except Exception:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass

def load_state():
    try:
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            if isinstance(saved, dict):
                auto_state.update(saved)
                if not isinstance(auto_state.get("sent_whale_ids"), list):
                    auto_state["sent_whale_ids"] = []
                if not isinstance(auto_state.get("zone_cooldowns"), dict):
                    auto_state["zone_cooldowns"] = {}
                auto_state["entry_mode"] = AUTO_ENTRY_MODE
                for err_k in ("last_error", "otl_error", "market_error", "zones_error", "tg_error"):
                    auto_state.setdefault(err_k, "")
    except Exception:
        pass

def _record_tg_result(res: dict):
    with state_lock:
        auto_state["last_tg"] = res
        auto_state["tg_error"] = "" if res.get("ok") else str(res.get("error") or res.get("description") or "Telegram send failed")

def sanitize_price(price: float, source: str):
    now = time.time()
    last_good = _price_guard["last_good"]
    last_ts = _price_guard["last_good_ts"]

    if source == "coinbase-paxg" and last_good is not None and (now - last_ts) < 300:
        if abs(price - last_good) > MAX_FALLBACK_DIFF:
            return None, f"PAXG fallback rejected (diff ${price - last_good:+.2f})"

    if last_good is not None and (now - last_ts) < 180 and abs(price - last_good) > MAX_SINGLE_TICK_JUMP:
        jp = _price_guard["jump_price"]
        if jp is not None and abs(price - jp) <= 3.0:
            _price_guard["jump_count"] += 1
        else:
            _price_guard["jump_price"] = price
            _price_guard["jump_count"] = 1
        if _price_guard["jump_count"] < 2:
            return None, f"Price spike guard waiting confirm (${last_good:.2f} -> ${price:.2f})"
        _price_guard["jump_price"] = None
        _price_guard["jump_count"] = 0

    _price_guard["jump_price"] = None
    _price_guard["jump_count"] = 0
    _price_guard["last_good"] = price
    _price_guard["last_good_ts"] = now
    return price, ""

def make_trade_id(t: dict) -> str:
    if t.get("id") is not None:
        return str(t["id"])
    return f"{t.get('timestamp', '')}|{t.get('symbol', '')}|{t.get('strike', '')}|{t.get('premium', '')}|{t.get('size', '')}"

def _normalize_otl_price(val, ref_atm, spot_price, cme_price):
    p = _safe_float(val)
    if p is None or p <= 0:
        return None
    if _gap_is_valid(spot_price, cme_price):
        cme_gap = cme_price - spot_price
        probe = ref_atm if (ref_atm is not None and ref_atm > 0) else p
        if abs(probe - spot_price) > 6.0 and abs(probe - cme_price) < abs(probe - spot_price):
            p = p - cme_gap
    if abs(p - spot_price) > 250.0:
        return None
    return round(p, 2)

def calc_flow_metrics(trades: list, spot_price: float, cme_price):
    now = time.time()
    gap_valid = _gap_is_valid(spot_price, cme_price)
    cme_gap = (cme_price - spot_price) if gap_valid else 0.0
    ref_strike = cme_price if gap_valid else spot_price

    recent_cutoff = now - (FLOW_WINDOW_MINUTES * 60)
    zone_cutoff = now - (ZONE_LOOKBACK_HOURS * 3600)

    total_bull, total_bear = 0.0, 0.0
    recent_bull, recent_bear, recent_count = 0.0, 0.0, 0
    ntm_bull, ntm_bear, ntm_count = 0.0, 0.0, 0
    latest_ts = 0.0
    bins = {}

    for t in trades:
        if not isinstance(t, dict):
            continue
        prem = _safe_float(t.get("premium"), 0.0)
        if not prem or prem <= 0:
            continue
        is_call = str(t.get("instrument_class", "")).upper() == "C"
        is_long = str(t.get("side", "")).upper() == "LONG"
        is_bull = (is_long and is_call) or (not is_long and not is_call)

        if is_bull:
            total_bull += prem
        else:
            total_bear += prem

        ts = _parse_ts_to_epoch(t.get("timestamp"))
        if ts is not None and ts > latest_ts:
            latest_ts = ts
        is_recent = (ts is not None and ts >= recent_cutoff)
        is_zone_recent = (ts is not None and ts >= zone_cutoff)

        if is_recent:
            recent_count += 1
            if is_bull:
                recent_bull += prem
            else:
                recent_bear += prem

        strike = _safe_float(t.get("strike"), 0.0)
        if is_recent and strike and strike > 0 and ref_strike is not None:
            if abs(strike - ref_strike) <= NTM_RANGE:
                ntm_count += 1
                if is_bull:
                    ntm_bull += prem
                else:
                    ntm_bear += prem

        u_raw = _safe_float(t.get("underlying_price"))
        spot_u = _normalize_otl_price(u_raw, u_raw, spot_price, cme_price) if (u_raw and u_raw > 0) else None
        if spot_u is None and strike and strike > 0 and gap_valid:
            cand = strike - cme_gap
            if abs(cand - spot_price) <= 100.0:
                spot_u = round(cand, 2)

        if is_zone_recent and spot_u is not None and abs(spot_u - spot_price) <= 150.0:
            b = round(math.floor(spot_u / ZONE_BIN_SIZE) * ZONE_BIN_SIZE, 2)
            entry = bins.setdefault(b, {"lc": 0.0, "lp": 0.0, "bull": 0.0, "bear": 0.0, "gross": 0.0, "count": 0})
            if is_long and is_call:
                entry["lc"] += prem
            elif is_long and not is_call:
                entry["lp"] += prem
            if is_bull:
                entry["bull"] += prem
            else:
                entry["bear"] += prem
            entry["gross"] += prem
            entry["count"] += 1

    splash_zones = []
    for b, d in bins.items():
        mid = round(b + ZONE_BIN_SIZE / 2.0, 2)
        net = d["lc"] - d["lp"]
        if net >= SPLASH_ZONE_MIN_NET:
            splash_zones.append({
                "name": f"BUY ZONE ${mid:.1f}",
                "price": mid,
                "type": "BUY",
                "source": "splash",
                "net": round(net, 0),
                "gross": round(d["gross"], 0),
                "count": d["count"],
            })
        elif net <= -SPLASH_ZONE_MIN_NET:
            splash_zones.append({
                "name": f"SELL ZONE ${mid:.1f}",
                "price": mid,
                "type": "SELL",
                "source": "splash",
                "net": round(net, 0),
                "gross": round(d["gross"], 0),
                "count": d["count"],
            })
    splash_zones.sort(key=lambda z: abs(z["net"]), reverse=True)

    bull_ratio = (recent_bull / recent_bear) if recent_bear > 0 else (99.0 if recent_bull > 0 else 0.0)
    bear_ratio = (recent_bear / recent_bull) if recent_bull > 0 else (99.0 if recent_bear > 0 else 0.0)

    ntm_ok_bull = (ntm_count < 2) or (ntm_bull >= ntm_bear * NTM_CONFIRM_RATIO)
    ntm_ok_bear = (ntm_count < 2) or (ntm_bear >= ntm_bull * NTM_CONFIRM_RATIO)

    bias = "NEUTRAL"
    ratio = max(bull_ratio, bear_ratio)
    reason = ""

    if recent_count < MIN_FLOW_TRADES:
        reason = f"Low recent flow ({recent_count} < {MIN_FLOW_TRADES} trades in {FLOW_WINDOW_MINUTES}m)"
    elif recent_bull >= MIN_SIDE_PREMIUM and bull_ratio >= FLOW_RATIO_MIN:
        if ntm_ok_bull:
            bias = "BULL"
            ratio = bull_ratio
            reason = "OK"
        else:
            ratio = bull_ratio
            reason = f"NTM conflict (Bull ${ntm_bull/1e6:.2f}M vs Bear ${ntm_bear/1e6:.2f}M)"
    elif recent_bear >= MIN_SIDE_PREMIUM and bear_ratio >= FLOW_RATIO_MIN:
        if ntm_ok_bear:
            bias = "BEAR"
            ratio = bear_ratio
            reason = "OK"
        else:
            ratio = bear_ratio
            reason = f"NTM conflict (Bear ${ntm_bear/1e6:.2f}M vs Bull ${ntm_bull/1e6:.2f}M)"
    else:
        reason = f"Weak flow ratio ({_fmt_ratio(ratio)} < {FLOW_RATIO_MIN:.2f}:1) or low prem"

    latest_age_min = round((now - latest_ts) / 60.0, 1) if latest_ts > 0 else None
    latest_bd = datetime.fromtimestamp(latest_ts, tz=BD_TZ).strftime("%H:%M:%S BDT") if latest_ts > 0 else ""

    return {
        "bias": bias,
        "reason": reason,
        "ratio": round(ratio, 2),
        "ratio_str": _fmt_ratio(ratio),
        "window_min": FLOW_WINDOW_MINUTES,
        "total_trades_loaded": len(trades),
        "recent_count": recent_count,
        "recent_bull": round(recent_bull, 0),
        "recent_bear": round(recent_bear, 0),
        "ntm_count": ntm_count,
        "ntm_bull": round(ntm_bull, 0),
        "ntm_bear": round(ntm_bear, 0),
        "total_bull": round(total_bull, 0),
        "total_bear": round(total_bear, 0),
        "latest_trade_at": latest_bd,
        "latest_trade_age_min": latest_age_min,
        "gap_valid": gap_valid,
        "cme_gap": round(cme_gap, 2),
    }, splash_zones

def _build_context_from_bars(bars: list, spot_price: float, source_name: str, max_gap: float):
    if len(bars) < 50:
        return {"ok": False, "source": source_name, "reason": f"Insufficient 5m bars ({len(bars)})"}

    last_ts = bars[-1]["ts"]
    age_sec = time.time() - last_ts
    if age_sec > MAX_CME_STALE_SEC:
        return {"ok": False, "source": source_name, "reason": f"{source_name} stale ({int(age_sec // 60)}m old)"}

    feed_close = bars[-1]["c"]
    gap = feed_close - spot_price
    if abs(gap) > max_gap:
        return {"ok": False, "source": source_name, "reason": f"{source_name}-Spot gap out of range ({gap:+.2f})"}

    closes = [b["c"] for b in bars]
    ema20 = _calc_ema(closes, 20)
    ema50 = _calc_ema(closes, 50)
    mom_15m = closes[-1] - closes[-4] if len(closes) >= 4 else 0.0
    mom_30m = closes[-1] - closes[-7] if len(closes) >= 7 else 0.0

    today_bd = datetime.now(BD_TZ).date()
    pv, vv, vwap_bars = 0.0, 0.0, 0
    for b in bars:
        b_date = datetime.fromtimestamp(b["ts"], tz=BD_TZ).date()
        if b_date == today_bd and b["v"] > 0:
            typical = (b["h"] + b["l"] + b["c"]) / 3.0
            pv += typical * b["v"]
            vv += b["v"]
            vwap_bars += 1
    dvwap_spot = ((pv / vv) - gap) if (vv > 0 and vwap_bars >= 3) else None

    trend = "MIXED"
    if ema20 is not None and ema50 is not None:
        above_vwap = (spot_price >= dvwap_spot - 0.50) if dvwap_spot is not None else True
        below_vwap = (spot_price <= dvwap_spot + 0.50) if dvwap_spot is not None else True
        if feed_close > ema20 > ema50 and above_vwap:
            trend = "BULL"
        elif feed_close < ema20 < ema50 and below_vwap:
            trend = "BEAR"

    return {
        "ok": True,
        "source": source_name,
        "trend": trend,
        "cme_close": round(feed_close, 2) if source_name == "yahoo-gc-5m" else None,
        "feed_close": round(feed_close, 2),
        "cme_gap": round(gap, 2),
        "ema20_spot": round(ema20 - gap, 2) if ema20 is not None else None,
        "ema50_spot": round(ema50 - gap, 2) if ema50 is not None else None,
        "dvwap_spot": round(dvwap_spot, 2) if dvwap_spot is not None else None,
        "mom_15m": round(mom_15m, 2),
        "mom_30m": round(mom_30m, 2),
        "bars_used": len(bars),
        "vwap_bars": vwap_bars,
        "feed_age_min": round(age_sec / 60.0, 1),
        "updated_at": datetime.now(BD_TZ).strftime("%H:%M:%S BDT"),
    }

def _fetch_binance_paxg_context(spot_price: float, reason_prefix: str = ""):
    url = "https://api.binance.com/api/v3/klines?symbol=PAXGUSDT&interval=5m&limit=100"
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=6)
        if r.status_code != 200:
            return {"ok": False, "source": "binance-paxg-5m", "reason": f"{reason_prefix}; Binance HTTP {r.status_code}".strip("; ")}
        data = r.json()
        if not isinstance(data, list) or len(data) < 50:
            return {"ok": False, "source": "binance-paxg-5m", "reason": f"{reason_prefix}; Insufficient PAXG 5m bars".strip("; ")}
        bars = [
            {
                "ts": float(k[0]) / 1000.0,
                "o": float(k[1]),
                "h": float(k[2]),
                "l": float(k[3]),
                "c": float(k[4]),
                "v": max(0.0, float(k[5])),
            }
            for k in data
        ]
        ctx = _build_context_from_bars(bars, spot_price, "binance-paxg-5m", max_gap=60.0)
        if ctx.get("ok") and reason_prefix:
            ctx["fallback_reason"] = reason_prefix
        return ctx
    except Exception as e:
        return {"ok": False, "source": "binance-paxg-5m", "reason": f"{reason_prefix}; PAXG error: {e}".strip("; ")}

def fetch_market_context(spot_price: float):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=5m&range=2d"
    headers = {"User-Agent": "Mozilla/5.0"}
    yahoo_reason = ""
    try:
        r = requests.get(url, headers=headers, timeout=8)
        if r.status_code != 200:
            yahoo_reason = f"Yahoo HTTP {r.status_code}"
        else:
            result = r.json()["chart"]["result"][0]
            timestamps = result.get("timestamp") or []
            quote = result["indicators"]["quote"][0]
            opens = quote.get("open") or []
            highs = quote.get("high") or []
            lows = quote.get("low") or []
            closes_raw = quote.get("close") or []
            vols = quote.get("volume") or []

            bars = []
            for i, ts in enumerate(timestamps):
                c = _safe_float(closes_raw[i] if i < len(closes_raw) else None)
                if c is None or c <= 0:
                    continue
                h = _safe_float(highs[i] if i < len(highs) else None, c)
                l = _safe_float(lows[i] if i < len(lows) else None, c)
                o = _safe_float(opens[i] if i < len(opens) else None, c)
                v = _safe_float(vols[i] if i < len(vols) else None, 0.0)
                bars.append({"ts": int(ts), "o": o, "h": h, "l": l, "c": c, "v": max(0.0, v or 0.0)})

            ctx = _build_context_from_bars(bars, spot_price, "yahoo-gc-5m", max_gap=MAX_CME_GAP_ABS)
            if ctx.get("ok"):
                return ctx
            yahoo_reason = ctx.get("reason", "GC=F 5m unavailable")
    except Exception as e:
        yahoo_reason = f"GC=F 5m error: {e}"

    return _fetch_binance_paxg_context(spot_price, yahoo_reason)

def fetch_structural_zones(spot_price: float, cme_price):
    zones = []
    debug = {
        "snapshot_keys": [],
        "profile_keys": [],
        "contract": "",
        "gamma_flip": None,
        "call_wall": None,
        "put_wall": None,
        "snapshot_error": "",
        "profile_error": "",
    }

    snap_res = _fetch_otl("snapshots?hours=1&limit=1", timeout=10)
    if snap_res.get("ok"):
        raw = snap_res.get("data")
        items = _extract_list(raw)
        s = items[0] if items and isinstance(items[0], dict) else (raw if isinstance(raw, dict) else {})
        debug["snapshot_keys"] = sorted(list(s.keys()))[:25]
        atm = _safe_float(s.get("atm_price"))
        seen = set()

        if isinstance(s.get("gex_data"), dict) and atm and atm > 0:
            entries = []
            for k, v in s["gex_data"].items():
                strike = _safe_float(k)
                gv = _safe_float(v)
                if strike is not None and gv is not None and 2500 < strike < 8000:
                    entries.append((strike, gv))
            entries.sort(key=lambda x: x[0])
            best_flip, best_dist = None, float("inf")
            for i in range(1, len(entries)):
                p1, g1 = entries[i - 1]
                p2, g2 = entries[i]
                if (g1 < 0 and g2 > 0) or (g1 > 0 and g2 < 0):
                    ratio = abs(g1) / (abs(g1) + abs(g2))
                    flip_p = p1 + (p2 - p1) * ratio
                    dist = abs(flip_p - atm)
                    if dist < best_dist:
                        best_dist = dist
                        best_flip = flip_p
            if best_flip is not None:
                p = _normalize_otl_price(best_flip, atm, spot_price, cme_price)
                if p is not None:
                    seen.add(("Gamma Flip", p))
                    zones.append({"name": "Gamma Flip", "price": p, "type": "BOTH", "source": "snapshot"})
                    debug["gamma_flip"] = p

        candidates = [
            (("gamma_flip", "zero_gamma", "flip_level", "flip_price"), "Gamma Flip"),
            (("poc", "max_pain"), "Max Pain / POC"),
            (("above_poc",), "Above POC"),
            (("under_poc",), "Under POC"),
            (("max_1d",), "1D EM Max"),
            (("min_1d",), "1D EM Min"),
            (("call_wall",), "Call Wall"),
            (("put_wall",), "Put Wall"),
        ]
        for keys, label in candidates:
            if label == "Gamma Flip" and debug["gamma_flip"] is not None:
                continue
            for k in keys:
                if k in s:
                    p = _normalize_otl_price(s.get(k), atm, spot_price, cme_price)
                    if p is not None and (label, p) not in seen:
                        seen.add((label, p))
                        zones.append({"name": label, "price": p, "type": "BOTH", "source": "snapshot"})
                    break
    else:
        debug["snapshot_error"] = str(snap_res.get("error") or "snapshot fetch failed")

    contract = ""
    c_res = _fetch_otl("active-contracts", timeout=10)
    if c_res.get("ok"):
        clist = _extract_list(c_res.get("data"))
        if clist:
            first = clist[0]
            if isinstance(first, str):
                contract = first
            elif isinstance(first, dict):
                contract = str(first.get("contract") or first.get("symbol") or first.get("code") or "")
            contract = "".join(ch for ch in contract if ch.isalnum() or ch in ("_", "-"))
    else:
        debug["profile_error"] = str(c_res.get("error") or "active-contracts fetch failed")

    if contract:
        debug["contract"] = contract
        p_res = _fetch_otl(f"profile/{contract}?hours=0", timeout=12)
        if p_res.get("ok") and isinstance(p_res.get("data"), dict):
            pd = p_res["data"]
            debug["profile_keys"] = sorted(list(pd.keys()))[:25]
            atm_p = _safe_float(pd.get("atm_price"))
            ref = atm_p if (atm_p and atm_p > 0) else (cme_price if _gap_is_valid(spot_price, cme_price) else spot_price)

            strikes = pd.get("strikes")
            calls = pd.get("call") or []
            puts = pd.get("put") or []
            if isinstance(strikes, list) and strikes:
                max_c, max_p = -1.0, -1.0
                cw_raw, pw_raw = None, None
                for i, sv in enumerate(strikes):
                    strike = _safe_float(sv)
                    if strike is None or strike >= 8000 or strike < ref - 1500:
                        continue
                    cv = _safe_float(calls[i] if i < len(calls) else 0, 0.0) or 0.0
                    pv = _safe_float(puts[i] if i < len(puts) else 0, 0.0) or 0.0
                    if cv > max_c:
                        max_c = cv
                        cw_raw = strike
                    if pv > max_p:
                        max_p = pv
                        pw_raw = strike
                for val, label, dkey in (
                    (cw_raw, f"Call Wall ({contract})", "call_wall"),
                    (pw_raw, f"Put Wall ({contract})", "put_wall"),
                ):
                    if val is not None:
                        p = _normalize_otl_price(val, ref, spot_price, cme_price)
                        if p is not None:
                            zones.append({"name": label, "price": p, "type": "BOTH", "source": "profile"})
                            debug[dkey] = p
            else:
                for key, label, dkey in (
                    ("call_wall", f"Call Wall ({contract})", "call_wall"),
                    ("put_wall", f"Put Wall ({contract})", "put_wall"),
                ):
                    val = pd.get(key)
                    if isinstance(val, dict):
                        val = val.get("strike") or val.get("price")
                    p = _normalize_otl_price(val, ref, spot_price, cme_price)
                    if p is not None:
                        zones.append({"name": label, "price": p, "type": "BOTH", "source": "profile"})
                        debug[dkey] = p
        else:
            debug["profile_error"] = str(p_res.get("error") or "profile fetch failed")

    dedup, used = [], set()
    for z in zones:
        sig = (z["name"], z["price"])
        if sig not in used:
            used.add(sig)
            dedup.append(z)
    debug["count"] = len(dedup)
    return dedup, debug

def process_whale_alerts(trades: list, spot_price: float, cme_price):
    with state_lock:
        whale_on = bool(auto_state.get("whale_enabled", WHALE_ENABLED))
        min_prem = float(auto_state.get("whale_min_premium", WHALE_MIN_PREMIUM))
        seeded = bool(auto_state.get("whale_seeded", False))
        sent_ids = list(auto_state.get("sent_whale_ids", []))

    if not whale_on or not trades:
        return

    if not seeded:
        with state_lock:
            seen_seed = list(dict.fromkeys([make_trade_id(t) for t in trades if isinstance(t, dict)]))
            auto_state["sent_whale_ids"] = seen_seed[-300:]
            auto_state["whale_seeded"] = True
            save_state()
        return

    sent_set = set(sent_ids)
    new_whales = []
    for t in trades:
        if not isinstance(t, dict):
            continue
        tid = make_trade_id(t)
        if tid in sent_set:
            continue
        prem = _safe_float(t.get("premium"), 0.0)
        if prem and prem >= min_prem:
            new_whales.append((tid, t))

    gap_valid = _gap_is_valid(spot_price, cme_price)
    for tid, t in reversed(new_whales):
        prem = _safe_float(t.get("premium"), 0.0)
        size = t.get("size", "-")
        strike = _safe_float(t.get("strike"), 0.0) or 0.0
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
        if gap_valid and spot_price:
            cme_gap = cme_price - spot_price
            spot_equiv = strike - cme_gap if strike > 0 else 0.0
            spot_equiv_line = f"🎯 <b>Spot Equiv. Strike:</b> <b>${spot_equiv:.2f}</b>\n"
            gap_line = f"💱 <b>Gold Spot:</b> ${spot_price:.2f} | <b>CME:</b> ${cme_price:.2f} (Gap: {cme_gap:+.2f})\n"
        elif spot_price:
            gap_line = f"💱 <b>Gold Spot:</b> ${spot_price:.2f}\n"

        ts_epoch = _parse_ts_to_epoch(t.get("timestamp"))
        if ts_epoch is not None:
            bd_time = datetime.fromtimestamp(ts_epoch, tz=BD_TZ).strftime("%I:%M:%S %p BD")
        else:
            bd_time = datetime.now(BD_TZ).strftime("%I:%M:%S %p BD")

        prem_k = f"${prem/1e6:.2f}M" if prem >= 1e6 else f"${round(prem/1e3)}k"
        msg = (
            f"🐋 <b>GOLD WHALE ALERT — INSTITUTIONAL FLOW</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"💰 <b>Premium:</b> ${prem:,.0f} ({prem_k})\n"
            f"⚡ <b>Action:</b> {action}\n"
            f"📌 <b>Contract:</b> {_esc(symbol)} | <b>Size:</b> {_esc(size)} Lots\n"
            f"🏁 <b>Option Strike (CME):</b> ${strike:.2f}\n"
            f"{spot_equiv_line}"
            f"{gap_line}"
            f"📊 <b>Flow Sentiment:</b> <b>{sentiment}</b>\n"
            f"⏰ <b>Execution:</b> {bd_time}\n"
            f"━━━━━━━━━━━━━━\n<i>Whale Radar (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        if res.get("ok"):
            with state_lock:
                if tid not in sent_set:
                    sent_ids.append(tid)
                    sent_set.add(tid)
                auto_state["sent_whale_ids"] = sent_ids[-300:]
                auto_state["last_whale_at"] = bd_time
                save_state()

def check_and_manage_trade(price: float):
    with state_lock:
        trade = dict(auto_state["active_trade"]) if auto_state.get("active_trade") else None
    if not trade:
        return

    side = trade["side"]
    entry = float(trade["entry"])
    sl = float(trade["sl"])
    tp1 = float(trade["tp1"])
    tp2 = float(trade["tp2"])
    be_sent = bool(trade.get("be_sent", False))
    tp1_hit = bool(trade.get("tp1_hit", False))
    move = (price - entry) if side == "BUY" else (entry - price)

    hit_sl_raw = (price <= sl) if side == "BUY" else (price >= sl)
    hit_tp2_raw = (price >= tp2) if side == "BUY" else (price <= tp2)
    hit_tp1_raw = (not tp1_hit) and ((price >= tp1) if side == "BUY" else (price <= tp1))
    hit_be_raw = (not be_sent) and (move >= BE_TRIGGER)

    if _bump_confirm("active_sl", hit_sl_raw):
        _reset_confirms("active_sl", "active_tp2", "active_tp1", "active_be")
        is_be_sl = be_sent and (
            (side == "BUY" and sl >= entry - 0.05) or (side == "SELL" and sl <= entry + 0.05)
        )
        if is_be_sl and move >= -0.30:
            title = "⚪ <b>BREAKEVEN HIT — CLOSED RISK FREE</b>"
            close_reason = "BE"
        elif is_be_sl and move < -0.30:
            title = "🟠 <b>BREAKEVEN SLIPPED — CLOSED IN LOSS</b>"
            close_reason = "BE_LOSS"
        else:
            title = "🛑 <b>SL HIT — TRADE CLOSED</b>"
            close_reason = "SL"
        msg = (
            f"{title}\n"
            f"━━━━━━━━━━━━━━\n"
            f"📌 <b>Side:</b> {side} | <b>Entry:</b> ${entry:.2f}\n"
            f"🎯 <b>SL Level:</b> ${sl:.2f} | <b>Exit:</b> ${price:.2f}\n"
            f"💵 <b>Net Move:</b> {_fmt_pnl(move)}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        if res.get("ok"):
            with state_lock:
                auto_state["active_trade"] = None
                auto_state["last_closed_at"] = time.time()
                auto_state["last_close_reason"] = close_reason
                save_state()
        return

    if _bump_confirm("active_tp2", hit_tp2_raw):
        _reset_confirms("active_sl", "active_tp2", "active_tp1", "active_be")
        msg = (
            f"🏆 <b>TP2 FULL HIT — GOLD {side} CLOSED</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"🎯 <b>Exit:</b> ${price:.2f} ({_fmt_pnl(move)})\n"
            f"📍 <b>Entry was:</b> ${entry:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        if res.get("ok"):
            with state_lock:
                auto_state["active_trade"] = None
                auto_state["last_closed_at"] = time.time()
                auto_state["last_close_reason"] = "TP2"
                save_state()
        return

    if _bump_confirm("active_tp1", hit_tp1_raw):
        _reset_confirms("active_tp1", "active_be")
        new_sl = round(entry + BE_LOCK_OFFSET, 2) if side == "BUY" else round(entry - BE_LOCK_OFFSET, 2)
        msg = (
            f"✅ <b>TP1 HIT — GOLD {side}</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"🎯 <b>TP1 Reached:</b> ${price:.2f} ({_fmt_pnl(move)})\n"
            f"💡 <b>Action:</b> Book partial profit &amp; set SL to <b>${new_sl:.2f}</b> (BE +${BE_LOCK_OFFSET:.2f})\n"
            f"🎯 <b>Next TP2:</b> ${tp2:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        if res.get("ok"):
            with state_lock:
                if auto_state.get("active_trade"):
                    auto_state["active_trade"]["tp1_hit"] = True
                    auto_state["active_trade"]["be_sent"] = True
                    auto_state["active_trade"]["sl"] = new_sl
                    save_state()
        return

    if _bump_confirm("active_be", hit_be_raw):
        _reset_confirms("active_be")
        new_sl = round(entry + BE_LOCK_OFFSET, 2) if side == "BUY" else round(entry - BE_LOCK_OFFSET, 2)
        msg = (
            f"🛡️ <b>BREAKEVEN UPDATE — GOLD {side}</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"📍 <b>Entry:</b> ${entry:.2f}\n"
            f"💰 <b>Current Price:</b> ${price:.2f} ({_fmt_pnl(move)})\n"
            f"🔄 <b>Action:</b> Move SL to <b>${new_sl:.2f}</b> (BE +${BE_LOCK_OFFSET:.2f} cushion)\n"
            f"🎯 <b>Target TP1:</b> ${tp1:.2f} | <b>TP2:</b> ${tp2:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Risk Manager (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        if res.get("ok"):
            with state_lock:
                if auto_state.get("active_trade"):
                    auto_state["active_trade"]["be_sent"] = True
                    auto_state["active_trade"]["sl"] = new_sl
                    save_state()

def check_pending_setup(price: float, flow_metrics: dict):
    with state_lock:
        setup = dict(auto_state["pending_setup"]) if auto_state.get("pending_setup") else None
    if not setup:
        return

    side = setup["side"]
    z_low = float(setup["zone_low"])
    z_high = float(setup["zone_high"])
    sl = float(setup["sl"])
    tp1 = float(setup["tp1"])
    tp2 = float(setup["tp2"])
    created_ts = float(setup["created_ts"])
    now = time.time()

    if now - created_ts >= PENDING_EXPIRY_SECONDS:
        _reset_confirms("pending_fill", "pending_inv", "pending_miss")
        msg = (
            f"⌛ <b>SETUP EXPIRED — UNFILLED (OCO)</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"📌 <b>Side:</b> {side} | <b>Zone:</b> ${z_low:.2f} – ${z_high:.2f}\n"
            f"💱 <b>Spot Now:</b> ${price:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        with state_lock:
            auto_state["pending_setup"] = None
            save_state()
        return

    inv_raw = (price <= sl) if side == "BUY" else (price >= sl)
    if _bump_confirm("pending_inv", inv_raw):
        _reset_confirms("pending_fill", "pending_inv", "pending_miss")
        msg = (
            f"❌ <b>SETUP CANCELLED — SL BREACHED BEFORE FILL</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"📌 <b>Side:</b> {side} | <b>Zone:</b> ${z_low:.2f} – ${z_high:.2f}\n"
            f"🛑 <b>SL:</b> ${sl:.2f} | <b>Spot:</b> ${price:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        with state_lock:
            auto_state["pending_setup"] = None
            save_state()
        return

    miss_raw = (price >= tp1) if side == "BUY" else (price <= tp1)
    if _bump_confirm("pending_miss", miss_raw):
        _reset_confirms("pending_fill", "pending_inv", "pending_miss")
        msg = (
            f"⌛ <b>SETUP CANCELLED — TP1 REACHED BEFORE FILL (OCO)</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"📌 <b>Side:</b> {side} | <b>Zone:</b> ${z_low:.2f} – ${z_high:.2f}\n"
            f"🎯 <b>TP1:</b> ${tp1:.2f} | <b>Spot:</b> ${price:.2f}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        with state_lock:
            auto_state["pending_setup"] = None
            save_state()
        return

    opp_bias = "BEAR" if side == "BUY" else "BULL"
    if flow_metrics.get("bias") == opp_bias:
        _reset_confirms("pending_fill", "pending_inv", "pending_miss")
        msg = (
            f"⚠️ <b>SETUP CANCELLED — OTL FLOW FLIPPED ({opp_bias})</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"📌 <b>Side:</b> {side} | <b>Zone:</b> ${z_low:.2f} – ${z_high:.2f}\n"
            f"📊 <b>New Flow Ratio:</b> {flow_metrics.get('ratio_str', '--')}\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        with state_lock:
            auto_state["pending_setup"] = None
            save_state()
        return

    in_zone = (z_low <= price <= z_high)
    if _bump_confirm("pending_fill", in_zone):
        _reset_confirms("pending_fill", "pending_inv", "pending_miss", "active_sl", "active_tp1", "active_tp2", "active_be")
        fill_entry = round(price, 2)
        emoji = "🟢" if side == "BUY" else "🔴"
        msg = (
            f"⚡ <b>ENTRY ZONE FILLED — {emoji} GOLD {side} ACTIVE</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"📍 <b>Filled Entry:</b> ${fill_entry:.2f} (Zone ${z_low:.2f}–${z_high:.2f})\n"
            f"🛑 <b>Hard SL:</b> ${sl:.2f}\n"
            f"🎯 <b>TP1:</b> ${tp1:.2f} | <b>TP2:</b> ${tp2:.2f}\n"
            f"🛡️ <b>BE Trigger:</b> +${BE_TRIGGER:.2f} (locks +${BE_LOCK_OFFSET:.2f})\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Signal Engine (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        if res.get("ok"):
            with state_lock:
                auto_state["pending_setup"] = None
                auto_state["active_trade"] = {
                    "side": side,
                    "zone": setup["zone"],
                    "entry": fill_entry,
                    "sl": sl,
                    "tp1": tp1,
                    "tp2": tp2,
                    "be_sent": False,
                    "tp1_hit": False,
                    "opened_at": datetime.now(BD_TZ).strftime("%Y-%m-%d %H:%M:%S BDT"),
                }
                save_state()

def _set_gate(status: str, reason: str):
    with state_lock:
        auto_state["gate_status"] = status
        auto_state["gate_reason"] = reason

def evaluate_and_open_signal(price: float, flow_metrics: dict, market_ctx: dict, struct_zones: list, splash_zones: list, enabled: bool, quant_extra: dict = None):
    now = time.time()
    with state_lock:
        if auto_state.get("active_trade") is not None:
            auto_state["gate_status"] = "ACTIVE_TRADE"
            auto_state["gate_reason"] = "Managing open trade"
            return
        if auto_state.get("pending_setup") is not None:
            auto_state["gate_status"] = "PENDING_SETUP"
            auto_state["gate_reason"] = "Waiting for Entry Zone fill"
            return
        last_closed = float(auto_state.get("last_closed_at") or 0.0)
        last_reason = str(auto_state.get("last_close_reason") or "")
        cooldowns = {k: float(v) for k, v in auto_state.get("zone_cooldowns", {}).items() if now - float(v) < 86400}
        auto_state["zone_cooldowns"] = cooldowns

    req_cd = SL_COOLDOWN_SECONDS if last_reason in ("SL", "BE_LOSS") else COOLDOWN_SECONDS
    if last_closed > 0 and (now - last_closed) < req_cd:
        rem = int(req_cd - (now - last_closed))
        _set_gate("COOLDOWN", f"Post-{last_reason or 'close'} cooldown ({rem}s left)")
        return

    bias = flow_metrics.get("bias", "NEUTRAL")
    if bias == "NEUTRAL":
        _set_gate("BLOCKED_FLOW", flow_metrics.get("reason", "Neutral flow"))
        return

    side = "BUY" if bias == "BULL" else "SELL"

    if REQUIRE_QUANT_PROB_FILTER and quant_extra and quant_extra.get("ok"):
        p_val = quant_extra.get("prob_bull") if side == "BUY" else quant_extra.get("prob_bear")
        if p_val is not None and p_val < MIN_QUANT_PROB_PCT:
            _set_gate("BLOCKED_QUANT_PROB", f"CSV {side} prob {p_val}% < {MIN_QUANT_PROB_PCT}%")
            return

    if side == "BUY":
        for sz in splash_zones:
            if sz["type"] == "SELL" and (price - 1.50 <= sz["price"] <= price + OPP_ZONE_BLOCK_DIST):
                _set_gate("BLOCKED_SELL_ZONE", f"Overhead {sz['name']} (net ${sz['net']:,.0f}) blocks BUY")
                return
    else:
        for sz in splash_zones:
            if sz["type"] == "BUY" and (price - OPP_ZONE_BLOCK_DIST <= sz["price"] <= price + 1.50):
                _set_gate("BLOCKED_BUY_ZONE", f"Support {sz['name']} (net ${sz['net']:,.0f}) blocks SELL")
                return

    if REQUIRE_TREND_FILTER:
        if not market_ctx.get("ok"):
            _set_gate("BLOCKED_MARKET_FEED", market_ctx.get("reason", "5m trend feed unavailable"))
            return
        if market_ctx.get("trend") != side:
            _set_gate("BLOCKED_TREND", f"5m trend ({market_ctx.get('source', '')}) is {market_ctx.get('trend')} (need {side})")
            return
        m15 = float(market_ctx.get("mom_15m") or 0.0)
        m30 = float(market_ctx.get("mom_30m") or 0.0)
        if side == "BUY" and (m15 <= -MOM_BLOCK_15M or m30 <= -MOM_BLOCK_30M):
            _set_gate("BLOCKED_MOMENTUM", f"Opposing drop mom15={m15:+.2f}, mom30={m30:+.2f}")
            return
        if side == "SELL" and (m15 >= MOM_BLOCK_15M or m30 >= MOM_BLOCK_30M):
            _set_gate("BLOCKED_MOMENTUM", f"Opposing rally mom15={m15:+.2f}, mom30={m30:+.2f}")
            return

    all_zones = list(splash_zones) + list(struct_zones)
    if not all_zones:
        _set_gate("WAITING_DYNAMIC_ZONES", "No live OTL structural or splash zones loaded yet")
        return

    matches = [
        z for z in all_zones
        if z.get("type") in (side, "BOTH") and abs(price - float(z["price"])) <= ZONE_TOLERANCE
    ]
    if not matches:
        nearest = min(all_zones, key=lambda z: abs(price - float(z["price"])))
        _set_gate(
            "WAITING_ZONE",
            f"{side} aligned, spot ${price:.2f} > ±${ZONE_TOLERANCE:.2f} from nearest zone ({nearest['name']} ${nearest['price']:.2f})",
        )
        return

    matches.sort(key=lambda z: (0 if z.get("source") == "splash" else 1, abs(price - float(z["price"]))))

    bucket = int(round(price / 5.0) * 5)
    b_key = f"{side}:B{bucket}"
    selected = None
    for z in matches:
        z_key = f"{side}:{z['name']}"
        if (now - cooldowns.get(z_key, 0.0) >= ZONE_COOLDOWN_SECONDS) and (now - cooldowns.get(b_key, 0.0) >= ZONE_COOLDOWN_SECONDS):
            selected = (z, z_key)
            break

    if not selected:
        _set_gate("BLOCKED_ZONE_COOLDOWN", f"Zone/bucket {b_key} on {ZONE_COOLDOWN_SECONDS // 60}m cooldown")
        return

    z, z_key = selected
    if not enabled:
        _set_gate(f"READY_PAUSED_{side}", f"Signal ready at {z['name']} (${z['price']:.2f}) but auto engine paused")
        return

    ratio_str = flow_metrics.get("ratio_str", "--")
    r_bull = flow_metrics.get("recent_bull", 0.0) / 1e6
    r_bear = flow_metrics.get("recent_bear", 0.0) / 1e6
    vwap_val = market_ctx.get("dvwap_spot")
    vwap_txt = f"D-VWAP ${vwap_val:.2f}" if vwap_val is not None else "EMA20/50"
    conf_line = f"{_esc(z['name'])} (${z['price']:.2f}) + {ratio_str} {bias} Flow + {vwap_txt}"

    quant_line = ""
    if quant_extra and quant_extra.get("ok"):
        vf = quant_extra.get("vanna_flip")
        ts_st = quant_extra.get("ts_state", "--")
        pb = quant_extra.get("prob_bull")
        pr = quant_extra.get("prob_bear")
        vf_txt = f"${vf:.1f}" if vf is not None else "--"
        quant_line = f"🧠 <b>Quant:</b> {ts_st} | Vanna Flip {vf_txt} | Bear {pr}% / Bull {pb}%\n"

    emoji = "🟢" if side == "BUY" else "🔴"

    if AUTO_ENTRY_MODE == "PULLBACK":
        if side == "BUY":
            anchor_high = min(price - PULLBACK_OFFSET, float(z["price"]) + 1.00)
            zone_high = round(max(price - MAX_PENDING_DISTANCE, min(price - 0.50, anchor_high)), 2)
            zone_low = round(zone_high - ENTRY_ZONE_WIDTH, 2)
            entry_mid = round((zone_low + zone_high) / 2.0, 2)
            sl = round(entry_mid - SL_POINTS, 2)
            tp1 = round(entry_mid + TP1_POINTS, 2)
            tp2 = round(entry_mid + TP2_POINTS, 2)
        else:
            anchor_low = max(price + PULLBACK_OFFSET, float(z["price"]) - 1.00)
            zone_low = round(min(price + MAX_PENDING_DISTANCE, max(price + 0.50, anchor_low)), 2)
            zone_high = round(zone_low + ENTRY_ZONE_WIDTH, 2)
            entry_mid = round((zone_low + zone_high) / 2.0, 2)
            sl = round(entry_mid + SL_POINTS, 2)
            tp1 = round(entry_mid - TP1_POINTS, 2)
            tp2 = round(entry_mid - TP2_POINTS, 2)

        rr1 = TP1_POINTS / SL_POINTS
        rr2 = TP2_POINTS / SL_POINTS
        msg = (
            f"{emoji} <b>AUTO GOLD {side} SETUP — PULLBACK ZONE</b>\n"
            f"━━━━━━━━━━━━━━\n"
            f"📍 <b>Entry Zone:</b> ${zone_low:.2f} – ${zone_high:.2f} (${ENTRY_ZONE_WIDTH:.2f})\n"
            f"🛑 <b>Hard SL (mid):</b> ${sl:.2f} (-${SL_POINTS:.2f})\n"
            f"🎯 <b>TP1 (mid):</b> ${tp1:.2f} (+${TP1_POINTS:.2f} | {rr1:.2f}:1)\n"
            f"🎯 <b>TP2 (mid):</b> ${tp2:.2f} (+${TP2_POINTS:.2f} | {rr2:.2f}:1)\n"
            f"🧩 <b>Confluence:</b> {conf_line}\n"
            f"📊 <b>OTL {FLOW_WINDOW_MINUTES}m Flow:</b> Bull ${r_bull:.2f}M vs Bear ${r_bear:.2f}M ({ratio_str})\n"
            f"{quant_line}"
            f"⚡ <b>Live Spot:</b> ${price:.2f} | OCO • BE @ +${BE_TRIGGER:.2f} • Exp {PENDING_EXPIRY_SECONDS // 60}m\n"
            f"━━━━━━━━━━━━━━\n<i>Auto Engine (@GoldFXZbot)</i>"
        )
        res = send_telegram_message(msg)
        _record_tg_result(res)
        if res.get("ok"):
            with state_lock:
                auto_state["pending_setup"] = {
                    "side": side,
                    "zone": z["name"],
                    "zone_low": zone_low,
                    "zone_high": zone_high,
                    "entry_mid": entry_mid,
                    "sl": sl,
                    "tp1": tp1,
                    "tp2": tp2,
                    "created_ts": now,
                    "created_at": datetime.now(BD_TZ).strftime("%Y-%m-%d %H:%M:%S BDT"),
                }
                auto_state["zone_cooldowns"][z_key] = now
                auto_state["zone_cooldowns"][b_key] = now
                auto_state["last_signal_zone"] = z["name"]
                auto_state["gate_status"] = f"PENDING_{side}"
                auto_state["gate_reason"] = f"Sent pullback zone ${zone_low:.2f}-${zone_high:.2f}"
                save_state()
        return

    entry = round(price, 2)
    if side == "BUY":
        sl = round(entry - SL_POINTS, 2)
        tp1 = round(entry + TP1_POINTS, 2)
        tp2 = round(entry + TP2_POINTS, 2)
    else:
        sl = round(entry + SL_POINTS, 2)
        tp1 = round(entry - TP1_POINTS, 2)
        tp2 = round(entry - TP2_POINTS, 2)

    msg = (
        f"{emoji} <b>AUTO GOLD {side} SIGNAL</b>\n"
        f"━━━━━━━━━━━━━━\n"
        f"🧩 <b>Confluence:</b> {conf_line}\n"
        f"📊 <b>OTL {FLOW_WINDOW_MINUTES}m Flow:</b> Bull ${r_bull:.2f}M vs Bear ${r_bear:.2f}M ({ratio_str})\n"
        f"{quant_line}"
        f"💵 <b>Entry:</b> ${entry:.2f}\n"
        f"🛑 <b>SL:</b> ${sl:.2f}\n"
        f"🎯 <b>TP1:</b> ${tp1:.2f} | <b>TP2:</b> ${tp2:.2f}\n"
        f"🛡️ <b>BE Trigger:</b> +${BE_TRIGGER:.2f} (locks +${BE_LOCK_OFFSET:.2f})\n"
        f"━━━━━━━━━━━━━━\n<i>Auto Engine (@GoldFXZbot)</i>"
    )
    res = send_telegram_message(msg)
    _record_tg_result(res)
    if res.get("ok"):
        _reset_confirms("active_sl", "active_tp1", "active_tp2", "active_be")
        with state_lock:
            auto_state["active_trade"] = {
                "side": side,
                "zone": z["name"],
                "entry": entry,
                "sl": sl,
                "tp1": tp1,
                "tp2": tp2,
                "be_sent": False,
                "tp1_hit": False,
                "opened_at": datetime.now(BD_TZ).strftime("%Y-%m-%d %H:%M:%S BDT"),
            }
            auto_state["zone_cooldowns"][z_key] = now
            auto_state["zone_cooldowns"][b_key] = now
            auto_state["last_signal_zone"] = z["name"]
            auto_state["gate_status"] = f"ACTIVE_{side}"
            auto_state["gate_reason"] = f"Opened market {side} at ${entry:.2f}"
            save_state()

def auto_signal_loop():
    last_otl_fetch = 0.0
    last_cme_fetch = 0.0
    last_zones_fetch = 0.0
    last_csv_fetch = 0.0

    cached_cme = None
    cached_flow = {"bias": "NEUTRAL", "reason": "Waiting for OTL data"}
    cached_splash_zones = []
    cached_struct_zones = []
    cached_market_ctx = {"ok": False, "reason": "Waiting for 5m trend data"}
    cached_quant_extra = {"ok": False}

    while True:
        try:
            with state_lock:
                enabled = bool(auto_state.get("enabled", AUTO_ENABLED))

            gp = get_gold_price()
            raw_price = _safe_float(gp.get("price"))
            source = str(gp.get("source") or "")

            if raw_price and raw_price > 0:
                price, guard_err = sanitize_price(raw_price, source)
                if price is None:
                    with state_lock:
                        auto_state["last_error"] = guard_err
                        auto_state["last_check"] = datetime.now(BD_TZ).strftime("%H:%M:%S BDT")
                    time.sleep(CHECK_INTERVAL)
                    continue

                with state_lock:
                    auto_state["last_price"] = price
                    auto_state["last_price_source"] = source
                    auto_state["last_check"] = datetime.now(BD_TZ).strftime("%H:%M:%S BDT")
                    auto_state["last_error"] = ""

                now = time.time()

                if now - last_csv_fetch >= 10:
                    last_csv_fetch = now
                    cached_quant_extra = read_quant_extra_csv(QUANT_CSV_PATH)
                    with state_lock:
                        auto_state["quant_extra"] = cached_quant_extra

                if now - last_cme_fetch >= 60:
                    cached_market_ctx = fetch_market_context(price)
                    if cached_market_ctx.get("ok"):
                        last_cme_fetch = now
                        if cached_market_ctx.get("cme_close") is not None:
                            cached_cme = float(cached_market_ctx["cme_close"])
                            with state_lock:
                                auto_state["last_cme"] = cached_cme
                        with state_lock:
                            auto_state["market_ctx"] = cached_market_ctx
                            auto_state["market_error"] = ""
                    else:
                        last_cme_fetch = now - 45
                        with state_lock:
                            auto_state["market_ctx"] = cached_market_ctx
                            auto_state["market_error"] = str(cached_market_ctx.get("reason") or "5m market feed error")

                if now - last_otl_fetch >= 25:
                    otl_res = get_otl_bubbles()
                    if otl_res.get("ok"):
                        last_otl_fetch = now
                        trades = _extract_list(otl_res.get("trades"))
                        cached_flow, cached_splash_zones = calc_flow_metrics(trades, price, cached_cme)
                        with state_lock:
                            auto_state["last_bias"] = cached_flow["bias"]
                            auto_state["flow_metrics"] = cached_flow
                            auto_state["splash_zones"] = cached_splash_zones[:20]
                            auto_state["otl_error"] = ""
                        process_whale_alerts(trades, price, cached_cme)
                    else:
                        last_otl_fetch = now - 15
                        with state_lock:
                            auto_state["otl_error"] = str(otl_res.get("error") or "OTL fetch error")

                if now - last_zones_fetch >= 60:
                    cached_struct_zones, z_debug = fetch_structural_zones(price, cached_cme)
                    err_parts = [x for x in (z_debug.get("snapshot_error"), z_debug.get("profile_error")) if x]
                    if cached_struct_zones:
                        last_zones_fetch = now
                    else:
                        last_zones_fetch = now - 40
                    with state_lock:
                        auto_state["dynamic_zones"] = cached_struct_zones
                        auto_state["zone_debug"] = z_debug
                        auto_state["zones_error"] = " | ".join(err_parts)

                with state_lock:
                    has_active = auto_state.get("active_trade") is not None
                    has_pending = auto_state.get("pending_setup") is not None

                if has_active:
                    check_and_manage_trade(price)
                elif has_pending:
                    check_pending_setup(price, cached_flow)
                else:
                    evaluate_and_open_signal(
                        price,
                        cached_flow,
                        cached_market_ctx,
                        cached_struct_zones,
                        cached_splash_zones,
                        enabled,
                        cached_quant_extra,
                    )
            else:
                with state_lock:
                    auto_state["last_error"] = str(gp.get("error") or "Gold price fetch failed")
        except Exception as e:
            with state_lock:
                auto_state["last_error"] = str(e)
            print("Auto signal error:", e)
        time.sleep(CHECK_INTERVAL)

@app.on_event("startup")
def start_auto_engine():
    load_state()
    _load_mt4_history()
    _load_otl_trades_history()
    t = threading.Thread(target=auto_signal_loop, daemon=True)
    t.start()

# ================= STATUS & CONTROL ENDPOINTS =================
@app.get("/health")
def health():
    with mt4_candles_lock:
        counts = {k: len(v) for k, v in MT4_CANDLES_BY_TF.items()}
        mt4_ok = bool(MT4_META.get("ok"))
    with otl_push_lock:
        otl_history_count = len(LATEST_OTL_PUSH["trades_map"])
    with state_lock:
        return {
            "ok": True,
            "price": auto_state.get("last_price"),
            "gate_status": auto_state.get("gate_status"),
            "clusterdelta_ok": bool(LATEST_CLUSTERDELTA.get("ok")),
            "otl_bridge_fresh": _otl_push_is_fresh(),
            "otl_trades_history": otl_history_count,
            "mt4_candles_ok": mt4_ok,
            "mt4_candles_counts": counts,
            "last_check": auto_state.get("last_check"),
        }

@app.get("/api/auto-status")
def get_auto_status():
    with state_lock:
        return {
            **auto_state,
            "sent_whales_count": len(auto_state.get("sent_whale_ids", [])),
        }

@app.get("/api/auto-gate")
def get_auto_gate():
    with mt4_candles_lock:
        counts = {k: len(v) for k, v in MT4_CANDLES_BY_TF.items()}
        mt4_ok = bool(MT4_META.get("ok"))
    with otl_push_lock:
        otl_history_count = len(LATEST_OTL_PUSH["trades_map"])
    with state_lock:
        return {
            "enabled": auto_state.get("enabled"),
            "entry_mode": auto_state.get("entry_mode"),
            "tg_configured": bool(BOT_TOKEN and CHANNEL_ID),
            "otl_configured": bool((OTL_EMAIL and OTL_PASSWORD) or OTL_COOKIE or _otl_push_is_fresh() or otl_history_count > 0),
            "otl_bridge_fresh": _otl_push_is_fresh(),
            "otl_trades_history": otl_history_count,
            "clusterdelta_ok": bool(LATEST_CLUSTERDELTA.get("ok")),
            "mt4_candles_ok": mt4_ok,
            "mt4_candles_counts": counts,
            "config": {
                "flow_window_min": FLOW_WINDOW_MINUTES,
                "flow_ratio_min": FLOW_RATIO_MIN,
                "min_flow_trades": MIN_FLOW_TRADES,
                "min_side_premium": MIN_SIDE_PREMIUM,
                "zone_tolerance": ZONE_TOLERANCE,
                "splash_zone_min_net": SPLASH_ZONE_MIN_NET,
                "require_trend_filter": REQUIRE_TREND_FILTER,
                "require_quant_prob_filter": REQUIRE_QUANT_PROB_FILTER,
            },
            "price": auto_state.get("last_price"),
            "price_source": auto_state.get("last_price_source"),
            "cme": auto_state.get("last_cme"),
            "gate_status": auto_state.get("gate_status"),
            "gate_reason": auto_state.get("gate_reason"),
            "flow": auto_state.get("flow_metrics"),
            "market": auto_state.get("market_ctx"),
            "quant_extra": auto_state.get("quant_extra"),
            "splash_zones": auto_state.get("splash_zones", [])[:8],
            "dynamic_zones": auto_state.get("dynamic_zones", []),
            "zone_debug": auto_state.get("zone_debug", {}),
            "active_trade": auto_state.get("active_trade"),
            "pending_setup": auto_state.get("pending_setup"),
            "errors": {
                "last_error": auto_state.get("last_error"),
                "otl_error": auto_state.get("otl_error"),
                "market_error": auto_state.get("market_error"),
                "zones_error": auto_state.get("zones_error"),
                "tg_error": auto_state.get("tg_error"),
            },
            "last_check": auto_state.get("last_check"),
        }

@app.post("/api/auto-toggle")
def toggle_auto_signal():
    with state_lock:
        auto_state["enabled"] = not auto_state.get("enabled", True)
        save_state()
        return {"ok": True, "enabled": auto_state["enabled"]}

@app.get("/api/auto-reset")
def reset_auto_trade(clear_cooldowns: bool = False):
    with state_lock:
        auto_state["active_trade"] = None
        auto_state["pending_setup"] = None
        auto_state["last_closed_at"] = 0.0
        auto_state["last_close_reason"] = ""
        if clear_cooldowns:
            auto_state["zone_cooldowns"] = {}
        _reset_confirms("active_sl", "active_tp1", "active_tp2", "active_be", "pending_fill", "pending_inv", "pending_miss")
        save_state()
        return {"ok": True, "message": "Active trade & pending setup cleared."}

@app.get("/")
def dashboard():
    return FileResponse("index.html")
