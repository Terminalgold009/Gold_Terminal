import os
import requests
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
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

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GC (XAU/USD) Institutional Options Flow</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Consolas', 'Courier New', monospace; }
  html, body { width: 100%; height: 100%; background: #000000; color: #e2e8f0; overflow: hidden; }
  .topbar {
    height: 36px; background: #05080d; border-bottom: 1px solid #1c2636;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 10px; gap: 8px; font-size: 11px;
  }
  .tb-left, .tb-right { display: flex; align-items: center; gap: 8px; flex-wrap: nowrap; }
  .sym { color: #facc15; font-weight: 700; font-size: 12px; letter-spacing: 0.4px; }
  .spot { color: #00ff99; font-weight: 700; font-size: 12px; background: #071915; padding: 2px 8px; border: 1px solid #0e4a38; border-radius: 3px; }
  .pill { color: #94a3b8; font-size: 10px; }
  .topbar select, .topbar input {
    background: #0b1018; border: 1px solid #263348; color: #e2e8f0;
    padding: 2px 5px; font-size: 10px; border-radius: 3px;
  }
  .bot-toggle {
    background: #14532d; color: #86efac; border: 1px solid #22c55e;
    padding: 3px 9px; font-size: 10px; font-weight: 700; border-radius: 3px; cursor: pointer;
  }
  .wrap { position: relative; width: 100%; height: calc(100vh - 36px); background: #000000; }
  canvas { width: 100%; height: 100%; display: block; cursor: crosshair; }

  /* Floating Tooltip */
  .tooltip {
    position: fixed; pointer-events: none; background: rgba(0, 0, 0, 0.94);
    border: 1px solid #38bdf8; padding: 7px 9px; border-radius: 4px;
    font-size: 11px; color: #f8fafc; display: none; z-index: 999; line-height: 1.45;
  }

  /* Floating Telegram Drawer */
  .drawer {
    position: fixed; top: 44px; right: 12px; width: 290px;
    background: rgba(6, 10, 18, 0.97); border: 1px solid #2b3e5a;
    border-radius: 6px; padding: 12px; display: none; z-index: 900;
    box-shadow: 0 10px 30px rgba(0,0,0,0.85);
  }
  .drawer h4 { color: #facc15; font-size: 12px; margin-bottom: 8px; display: flex; justify-content: space-between; }
  .drawer label { display: block; font-size: 10px; color: #94a3b8; margin-top: 7px; margin-bottom: 2px; }
  .drawer input { width: 100%; padding: 6px 8px; background: #000; border: 1px solid #2b3e5a; color: #fff; font-size: 11px; border-radius: 3px; }
  .btn-row { display: flex; gap: 6px; margin-top: 10px; }
  .btn-buy, .btn-sell { flex: 1; padding: 8px; border: none; border-radius: 3px; font-weight: 700; cursor: pointer; font-size: 11px; color: #fff; }
  .btn-buy { background: #16a34a; }
  .btn-sell { background: #dc2626; }
  #status { margin-top: 6px; font-size: 10px; color: #cbd5e1; }
  .close-x { cursor: pointer; color: #94a3b8; }
</style>
</head>
<body>
  <div class="topbar">
    <div class="tb-left">
      <span class="sym">GC (XAU/USD) · OTL FLOW</span>
      <span class="spot">SPOT: <span id="livePrice">---</span></span>
      <span class="pill" id="syncInfo">SYNCING...</span>
      <span class="pill" style="color:#38bdf8">● LC</span>
      <span class="pill" style="color:#00e676">● SP</span>
      <span class="pill" style="color:#ff9100">● LP</span>
      <span class="pill" style="color:#ff3d57">● SC</span>
    </div>
    <div class="tb-right">
      <select id="rangeFilter" onchange="draw()">
        <option value="AUTO" selected>AUTO ZOOM</option>
        <option value="40">±40</option>
        <option value="80">±80</option>
        <option value="140">±140</option>
        <option value="ALL">ALL</option>
      </select>
      <select id="contractFilter" onchange="draw()">
        <option value="ALL">ALL EXP</option>
        <option value="monthly">MONTHLY</option>
        <option value="weekly">WEEKLY</option>
        <option value="0dte">0DTE</option>
        <option value="1dte">1DTE</option>
      </select>
      <select id="typeFilter" onchange="draw()">
        <option value="ALL">ALL FLOW</option>
        <option value="LC">LC</option>
        <option value="SP">SP</option>
        <option value="LP">LP</option>
        <option value="SC">SC</option>
      </select>
      <input type="number" id="minPrem" value="90000" step="50000" style="width:70px" onchange="draw()" title="Min Premium $">
      <span class="pill" id="clock">--:--:--</span>
      <button class="bot-toggle" onclick="toggleBot()">@GoldFXZbot</button>
    </div>
  </div>

  <div class="wrap">
    <canvas id="c"></canvas>
  </div>

  <div class="tooltip" id="tt"></div>

  <div class="drawer" id="botDrawer">
    <h4><span>SEND TO @GoldFXZbot</span><span class="close-x" onclick="toggleBot()">✕</span></h4>
    <label>Entry Price</label><input id="entry" placeholder="3680 - 3685">
    <label>Stop Loss (SL)</label><input id="sl" placeholder="3670">
    <label>TP1</label><input id="tp1" placeholder="3700">
    <label>TP2 (Optional)</label><input id="tp2" placeholder="3720">
    <label>Note (Optional)</label><input id="note" placeholder="Buy wall fade">
    <div class="btn-row">
      <button class="btn-buy" onclick="sendSig('BUY')">BUY</button>
      <button class="btn-sell" onclick="sendSig('SELL')">SELL</button>
    </div>
    <div id="status"></div>
  </div>

<script>
  let rawTrades = [];
  let plottedBubbles = [];
  let liveSpot = null;

  function toggleBot() {
    const d = document.getElementById('botDrawer');
    d.style.display = d.style.display === 'block' ? 'none' : 'block';
  }

  function classify(t) {
    const isCall = (t.instrument_class || '').toUpperCase() === 'C';
    const isLong = (t.side || '').toUpperCase() === 'LONG';
    if (isLong && isCall) return { code: 'LC', col: '#38bdf8', fill: 'rgba(56,189,248,0.28)', bull: true, isCall: true };
    if (!isLong && !isCall) return { code: 'SP', col: '#00e676', fill: 'rgba(0,230,118,0.28)', bull: true, isCall: false };
    if (isLong && !isCall) return { code: 'LP', col: '#ff9100', fill: 'rgba(255,145,0,0.28)', bull: false, isCall: false };
    return { code: 'SC', col: '#ff3d57', fill: 'rgba(255,61,87,0.28)', bull: false, isCall: true };
  }

  function fmtP(v) {
    if (v >= 1e6) return '$' + (v / 1e6).toFixed(2) + 'M';
    if (v >= 1e3) return '$' + Math.round(v / 1e3) + 'k';
    return '$' + Math.round(v);
  }

  function median(arr) {
    if (!arr.length) return 0;
    const s = [...arr].sort((a, b) => a - b);
    const m = Math.floor(s.length / 2);
    return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
  }

  async function updateSpot() {
    try {
      const r = await fetch('/api/gold-price');
      const d = await r.json();
      if (d.price) {
        liveSpot = d.price;
        document.getElementById('livePrice').textContent = d.price.toFixed(2);
      }
    } catch (e) {}
  }

  function tickClock() {
    const now = new Date();
    document.getElementById('clock').textContent = now.toISOString().substr(11, 8) + 'Z';
  }

  async function loadOTL() {
    const el = document.getElementById('syncInfo');
    try {
      const r = await fetch('/api/otl-bubbles');
      const d = await r.json();
      if (!d.ok) { el.textContent = d.error || 'OTL ERR'; el.style.color = '#ef4444'; return; }
      rawTrades = Array.isArray(d.trades) ? d.trades : [];
      el.textContent = `LIVE ${rawTrades.length} TRADES`;
      el.style.color = '#22c55e';
      draw();
    } catch (e) {
      el.textContent = 'ERR';
      el.style.color = '#ef4444';
    }
  }

  function draw() {
    const cv = document.getElementById('c');
    const dpr = window.devicePixelRatio || 1;
    const rect = cv.getBoundingClientRect();
    cv.width = rect.width * dpr;
    cv.height = rect.height * dpr;
    const ctx = cv.getContext('2d');
    ctx.scale(dpr, dpr);
    const W = rect.width, H = rect.height;

    ctx.fillStyle = '#000000';
    ctx.fillRect(0, 0, W, H);
    plottedBubbles = [];

    const tf = document.getElementById('typeFilter').value;
    const cf = document.getElementById('contractFilter').value;
    const minPrem = Number(document.getElementById('minPrem').value) || 0;

    const filtered = rawTrades.filter(t => {
      const c = classify(t).code;
      const ct = (t.contract_type || '').toLowerCase();
      return (tf === 'ALL' || c === tf) && (cf === 'ALL' || ct.includes(cf)) && (Number(t.premium) || 0) >= minPrem;
    });

    if (!filtered.length) {
      ctx.fillStyle = '#64748b';
      ctx.font = '13px Consolas, monospace';
      ctx.fillText('WAITING FOR OTL OPTIONS FLOW DATA...', 24, H / 2);
      return;
    }

    const sorted = [...filtered].sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
    const allPrices = sorted.map(t => parseFloat(t.underlying_price) || parseFloat(t.strike)).filter(n => !isNaN(n) && n > 0);
    const medP = median(allPrices);

    const rm = document.getElementById('rangeFilter').value;
    let minP, maxP, trades = sorted;
    if (rm === 'AUTO') {
      const clean = allPrices.filter(p => Math.abs(p - medP) <= 130);
      const base = clean.length ? clean : allPrices;
      minP = Math.floor((Math.min(...base) - 8) / 5) * 5;
      maxP = Math.ceil((Math.max(...base) + 8) / 5) * 5;
      trades = sorted.filter(t => {
        const p = parseFloat(t.underlying_price) || parseFloat(t.strike);
        return p >= minP && p <= maxP;
      });
    } else if (rm === 'ALL') {
      minP = Math.min(...allPrices) - 10;
      maxP = Math.max(...allPrices) + 10;
    } else {
      const half = Number(rm);
      const center = liveSpot && Math.abs(liveSpot - medP) < 250 ? liveSpot : medP;
      minP = Math.floor((center - half) / 5) * 5;
      maxP = Math.ceil((center + half) / 5) * 5;
      trades = sorted.filter(t => {
        const p = parseFloat(t.underlying_price) || parseFloat(t.strike);
        return p >= minP && p <= maxP;
      });
    }
    if (maxP <= minP) maxP = minP + 40;

    // Split Geometry: [ Left Bubbles Chart ] | [ Center DOM Price Ladder ] | [ Right Cyan/Red Bars + HUD ]
    const padT = 18, padB = 22;
    const plotH = H - padT - padB;
    const rightAxisW = 54;
    const ladderW = Math.min(138, Math.max(106, W * 0.11));
    const leftW = Math.floor((W - ladderW - rightAxisW) * 0.50);
    const ladderX = leftW;
    const rightX = ladderX + ladderW;
    const rightW = W - rightX - rightAxisW;

    const times = trades.map(t => new Date(t.timestamp).getTime()).filter(n => !isNaN(n));
    const minT = Math.min(...times), maxT = Math.max(...times) || (minT + 1);
    const toX = ts => 8 + ((ts - minT) / Math.max(maxT - minT, 1)) * (leftW - 22);
    const toY = pr => padT + ((maxP - pr) / (maxP - minP)) * plotH;

    // Compute exact ladder bins (26-34 rows depending on height)
    const numBins = Math.min(36, Math.max(20, Math.floor(plotH / 18)));
    const step = (maxP - minP) / numBins;
    const bins = Array.from({ length: numBins }, (_, i) => ({
      hi: maxP - i * step,
      lo: maxP - (i + 1) * step,
      mid: maxP - (i + 0.5) * step,
      bull: 0, bear: 0, bullLots: 0, bearLots: 0, call: 0, put: 0
    }));

    let bullSum = 0, bearSum = 0, callSum = 0, putSum = 0, bullLots = 0, bearLots = 0;
    let lcSum = 0, spSum = 0, lpSum = 0, scSum = 0;
    let lcCnt = 0, spCnt = 0, lpCnt = 0, scCnt = 0;
    let whale = null;

    trades.forEach(t => {
      const c = classify(t);
      const p = Number(t.premium) || 0;
      const lots = Number(t.size) || 0;
      const pr = parseFloat(t.underlying_price) || parseFloat(t.strike);
      if (c.bull) { bullSum += p; bullLots += lots; } else { bearSum += p; bearLots += lots; }
      if (c.isCall) callSum += p; else putSum += p;
      if (c.code === 'LC') { lcSum += p; lcCnt++; }
      else if (c.code === 'SP') { spSum += p; spCnt++; }
      else if (c.code === 'LP') { lpSum += p; lpCnt++; }
      else { scSum += p; scCnt++; }
      if (!whale || p > (Number(whale.premium) || 0)) whale = t;

      let idx = Math.floor((maxP - pr) / step);
      idx = Math.max(0, Math.min(numBins - 1, idx));
      if (c.bull) { bins[idx].bull += p; bins[idx].bullLots += lots; }
      else { bins[idx].bear += p; bins[idx].bearLots += lots; }
      if (c.isCall) bins[idx].call += p; else bins[idx].put += p;
    });

    const maxBinTotal = Math.max(...bins.map(b => b.bull + b.bear), 1);
    const maxBinSide = Math.max(...bins.map(b => Math.max(b.bull, b.bear)), 1);
    const pocBin = bins.reduce((a, b) => (b.bull + b.bear > a.bull + a.bear ? b : a), bins[0]);
    const buyWallBin = bins.reduce((a, b) => (b.bull > a.bull ? b : a), bins[0]);
    const sellWallBin = bins.reduce((a, b) => (b.bear > a.bear ? b : a), bins[0]);

    // Subtle full-width grid lines
    ctx.lineWidth = 1;
    ctx.font = '10px Consolas, monospace';
    for (let i = 0; i <= numBins; i++) {
      const y = padT + (i / numBins) * plotH;
      ctx.strokeStyle = 'rgba(255,255,255,0.045)';
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W - rightAxisW, y); ctx.stroke();
      if (i % 3 === 0) {
        const val = maxP - i * step;
        ctx.fillStyle = '#64748b';
        ctx.fillText(val.toFixed(1), W - rightAxisW + 6, y + 3);
      }
    }

    // Center DOM Price Ladder Heatmap (like screenshot)
    const rowH = plotH / numBins;
    const colBullW = 36, colPriceW = ladderW - 72, colBearW = 36;
    bins.forEach((b, i) => {
      const y = padT + i * rowH;

      // Left cell: Bull $ volume heatmap (cyan/teal)
      const bullAlpha = Math.min(0.85, (b.bull / maxBinSide) * 0.85);
      ctx.fillStyle = b.bull > 0 ? `rgba(0, 175, 220, ${Math.max(0.10, bullAlpha)})` : '#070a10';
      ctx.fillRect(ladderX, y, colBullW, rowH - 1);

      // Middle cell: Price
      const isSpotRow = liveSpot && liveSpot <= b.hi && liveSpot > b.lo;
      ctx.fillStyle = isSpotRow ? '#facc15' : '#0f1624';
      ctx.fillRect(ladderX + colBullW, y, colPriceW, rowH - 1);

      // Right cell: Bear $ volume heatmap (orange/red)
      const bearAlpha = Math.min(0.85, (b.bear / maxBinSide) * 0.85);
      ctx.fillStyle = b.bear > 0 ? `rgba(235, 80, 45, ${Math.max(0.10, bearAlpha)})` : '#070a10';
      ctx.fillRect(ladderX + colBullW + colPriceW, y, colBearW, rowH - 1);

      // Text inside ladder cells
      ctx.font = '9px Consolas, monospace';
      ctx.textAlign = 'center';
      if (b.bull > 0) {
        ctx.fillStyle = '#e0f7ff';
        ctx.fillText(Math.round(b.bull / 1000) + 'k', ladderX + colBullW / 2, y + rowH / 2 + 3);
      }
      ctx.fillStyle = isSpotRow ? '#000000' : '#cbd5e1';
      ctx.font = isSpotRow ? 'bold 9px Consolas, monospace' : '9px Consolas, monospace';
      ctx.fillText(b.mid.toFixed(0), ladderX + colBullW + colPriceW / 2, y + rowH / 2 + 3);
      if (b.bear > 0) {
        ctx.fillStyle = '#ffe5e0';
        ctx.fillText(Math.round(b.bear / 1000) + 'k', ladderX + colBullW + colPriceW + colBearW / 2, y + rowH / 2 + 3);
      }

      // RIGHT SIDE: Horizontal Cyan/Green (Bull) & Red/Orange (Bear) Volume Profile Bars shooting right
      const barMaxW = rightW * 0.62;
      const bullW = (b.bull / maxBinTotal) * barMaxW;
      const bearW = (b.bear / maxBinTotal) * barMaxW;
      if (bullW > 0) {
        ctx.fillStyle = b === buyWallBin ? 'rgba(0, 235, 210, 0.88)' : 'rgba(0, 190, 210, 0.58)';
        ctx.fillRect(rightX + 2, y + 1, bullW, Math.max(2, rowH - 3));
      }
      if (bearW > 0) {
        ctx.fillStyle = b === sellWallBin ? 'rgba(255, 65, 85, 0.88)' : 'rgba(235, 85, 55, 0.58)';
        ctx.fillRect(rightX + 2 + bullW, y + 1, bearW, Math.max(2, rowH - 3));
      }
    });
    ctx.textAlign = 'left';

    // Ladder vertical borders
    ctx.strokeStyle = '#334155';
    ctx.strokeRect(ladderX, padT, ladderW, plotH);

    // Horizontal dashed institutional key level lines across full width
    function hLine(price, color, label) {
      if (price < minP || price > maxP) return;
      const y = toY(price);
      ctx.setLineDash([5, 4]);
      ctx.strokeStyle = color;
      ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W - rightAxisW, y); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = color;
      ctx.font = 'bold 9px Consolas, monospace';
      ctx.fillText(label, rightX + 6, y - 3);
    }
    hLine(pocBin.mid, '#facc15', `POC ${pocBin.mid.toFixed(0)} (${fmtP(pocBin.bull + pocBin.bear)})`);
    hLine(buyWallBin.mid, '#00e676', `BUY WALL ${buyWallBin.mid.toFixed(0)} (${fmtP(buyWallBin.bull)})`);
    hLine(sellWallBin.mid, '#ff3d57', `SELL WALL ${sellWallBin.mid.toFixed(0)} (${fmtP(sellWallBin.bear)})`);

    // LEFT SIDE: Crisp price line trajectory behind bubbles
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(255,255,255,0.72)';
    ctx.lineWidth = 1.4;
    let started = false;
    trades.forEach(t => {
      const ts = new Date(t.timestamp).getTime();
      const pr = parseFloat(t.underlying_price);
      if (isNaN(ts) || isNaN(pr)) return;
      const x = toX(ts), y = toY(pr);
      if (!started) { ctx.moveTo(x, y); started = true; } else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // LEFT SIDE: Institutional Volume Bubbles (largest first so smaller stay clear)
    const maxPrem = Math.max(...trades.map(t => Number(t.premium) || 1), 150000);
    const bubbleOrder = [...trades].sort((a, b) => (Number(b.premium) || 0) - (Number(a.premium) || 0));
    bubbleOrder.forEach(t => {
      const ts = new Date(t.timestamp).getTime();
      const pr = parseFloat(t.underlying_price) || parseFloat(t.strike);
      if (isNaN(ts) || isNaN(pr)) return;
      const x = toX(ts), y = toY(pr);
      const prem = Number(t.premium) || 0;
      const r = Math.max(4, Math.min(26, Math.sqrt(prem / maxPrem) * 26));
      const c = classify(t);

      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = c.fill;
      ctx.fill();
      ctx.strokeStyle = c.col;
      ctx.lineWidth = 1.3;
      ctx.stroke();

      plottedBubbles.push({ x, y, r, trade: t, code: c.code, col: c.col });
    });

    // Clean Bubble Labels ($k + lots) with overlap prevention
    const usedBoxes = [];
    ctx.textAlign = 'center';
    ctx.font = 'bold 9px Consolas, monospace';
    [...plottedBubbles]
      .sort((a, b) => (Number(b.trade.premium) || 0) - (Number(a.trade.premium) || 0))
      .slice(0, 32)
      .forEach(b => {
        const prem = Number(b.trade.premium) || 0;
        const txt = `${fmtP(prem)}`;
        const tw = ctx.measureText(txt).width + 4;
        const ly = Math.max(padT + 10, b.y - b.r - 3);
        const box = { x1: b.x - tw / 2, x2: b.x + tw / 2, y1: ly - 9, y2: ly + 2 };
        if (usedBoxes.some(u => !(box.x2 < u.x1 || box.x1 > u.x2 || box.y2 < u.y1 || box.y1 > u.y2))) return;
        usedBoxes.push(box);
        ctx.fillStyle = 'rgba(0,0,0,0.82)';
        ctx.fillRect(box.x1, box.y1, tw, 11);
        ctx.fillStyle = b.col;
        ctx.fillText(txt, b.x, ly);
      });
    ctx.textAlign = 'left';

    // Bottom time axis for left chart
    ctx.fillStyle = '#64748b';
    ctx.font = '10px Consolas, monospace';
    for (let i = 0; i <= 5; i++) {
      const x = 8 + (leftW - 22) * (i / 5);
      const tVal = new Date(minT + (maxT - minT) * (i / 5));
      ctx.fillText(tVal.toISOString().substr(11, 5), Math.max(4, x - 14), H - 6);
    }

    // Top-Right & Bottom-Right Translucent Monospace HUD Overlays (matching screenshot)
    function drawHUD(x, y, w, lines, title, accent) {
      const lh = 13.5;
      const h = (lines.length + 1) * lh + 10;
      ctx.fillStyle = 'rgba(0, 0, 0, 0.78)';
      ctx.fillRect(x, y, w, h);
      ctx.strokeStyle = 'rgba(56, 189, 248, 0.25)';
      ctx.strokeRect(x, y, w, h);
      ctx.fillStyle = accent;
      ctx.font = 'bold 10px Consolas, monospace';
      ctx.fillText(title, x + 7, y + 13);
      ctx.font = '10px Consolas, monospace';
      lines.forEach((ln, idx) => {
        ctx.fillStyle = ln.c || '#cbd5e1';
        ctx.fillText(ln.t, x + 7, y + 13 + (idx + 1) * lh);
      });
    }

    const total = bullSum + bearSum || 1;
    const net = bullSum - bearSum;
    const pc = callSum > 0 ? (putSum / callSum).toFixed(2) : '-';
    const hudW = Math.min(285, Math.max(200, rightW * 0.68));
    const hudX = W - rightAxisW - hudW - 6;

    drawHUD(hudX, padT + 4, hudW, [
      { t: `LIVE FLOW P/C: ${pc} | Bull ${((bullSum/total)*100).toFixed(1)}% vs Bear ${((bearSum/total)*100).toFixed(1)}%`, c: '#e2e8f0' },
      { t: `Bull (LC+SP): ${fmtP(bullSum)} | Bear (LP+SC): ${fmtP(bearSum)}`, c: net >= 0 ? '#00e676' : '#ff3d57' },
      { t: `Net Flow Delta: ${net >= 0 ? '+' : '-'}${fmtP(Math.abs(net))}`, c: net >= 0 ? '#00e676' : '#ff3d57' },
      { t: `Buy Wall: ${buyWallBin.mid.toFixed(0)} (${fmtP(buyWallBin.bull)})`, c: '#00e676' },
      { t: `Sell Wall: ${sellWallBin.mid.toFixed(0)} (${fmtP(sellWallBin.bear)})`, c: '#ff3d57' },
      { t: `POC Magnet: ${pocBin.mid.toFixed(0)} (${fmtP(pocBin.bull + pocBin.bear)})`, c: '#facc15' },
    ], 'OTL LIVE OPTIONS FLOW HUD', '#38bdf8');

    const botLines = [
      { t: `LC: ${fmtP(lcSum)} [${lcCnt} ord] | SC: ${fmtP(scSum)} [${scCnt} ord]`, c: '#38bdf8' },
      { t: `LP: ${fmtP(lpSum)} [${lpCnt} ord] | SP: ${fmtP(spSum)} [${spCnt} ord]`, c: '#00e676' },
      { t: `TOTAL LOTS: Buy ${bullLots} / Sell ${bearLots}`, c: '#e2e8f0' },
      { t: `WHALE: ${whale ? fmtP(Number(whale.premium)) + ' ' + classify(whale).code + ' @ ' + parseFloat(whale.strike||0).toFixed(0) : '-'}`, c: '#facc15' },
      { t: `BIAS: ${net >= 0 ? 'BULLISH ACCUMULATION' : 'BEARISH DISTRIBUTION'}`, c: net >= 0 ? '#00e676' : '#ff3d57' },
    ];
    drawHUD(hudX, H - padB - (botLines.length + 1) * 13.5 - 16, hudW, botLines, 'INSTITUTIONAL QUANT COCKPIT', '#facc15');
  }

  const cv = document.getElementById('c');
  const tt = document.getElementById('tt');
  cv.addEventListener('mousemove', e => {
    const rect = cv.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    const hit = [...plottedBubbles].reverse().find(b => Math.hypot(mx - b.x, my - b.y) <= b.r + 3);
    if (hit) {
      const t = hit.trade;
      tt.style.display = 'block';
      tt.style.left = (e.clientX + 12) + 'px';
      tt.style.top = (e.clientY + 12) + 'px';
      tt.innerHTML = `<b style="color:${hit.col}">${hit.code} · ${t.symbol}</b> (${t.contract_type||''})<br>
        Premium: <b>${fmtP(Number(t.premium)||0)}</b> | Lots: <b>${t.size}</b><br>
        Strike: <b>${parseFloat(t.strike||0).toFixed(0)}</b> | Ref: <b>${parseFloat(t.underlying_price||0).toFixed(1)}</b><br>
        ${(t.timestamp||'').replace('T',' ').substr(0,19)} UTC`;
    } else tt.style.display = 'none';
  });
  cv.addEventListener('mouseleave', () => tt.style.display = 'none');

  async function sendSig(side) {
    const st = document.getElementById('status');
    st.textContent = 'Sending...';
    const r = await fetch('/api/send-signal', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        side,
        entry: document.getElementById('entry').value.trim(),
        sl: document.getElementById('sl').value.trim(),
        tp1: document.getElementById('tp1').value.trim(),
        tp2: document.getElementById('tp2').value.trim(),
        note: document.getElementById('note').value.trim()
      })
    });
    const d = await r.json();
    st.textContent = d.ok ? '✅ Channel-e pathano hoyeche!' : '❌ ' + (d.error || d.description);
  }

  updateSpot();
  tickClock();
  loadOTL();
  setInterval(updateSpot, 5000);
  setInterval(tickClock, 1000);
  setInterval(loadOTL, 60000);
  window.addEventListener('resize', draw);
</script>
</body>
</html>"""
