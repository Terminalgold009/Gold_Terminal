import os
import requests
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Gold Opt wDTE Live Server")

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
    payload = {
        "chat_id": CHANNEL_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    r = requests.post(url, json=payload, timeout=10)
    return r.json()

@app.get("/api/gold-price")
def get_gold_price():
    try:
        r = requests.get("https://api.gold-api.com/price/XAU", timeout=5)
        data = r.json()
        return {"price": float(data["price"])}
    except Exception:
        try:
            r = requests.get("https://api.coinbase.com/v2/prices/PAXG-USD/spot", timeout=5)
            data = r.json()
            return {"price": float(data["data"]["amount"])}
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
    side = data.get("side", "BUY").upper()
    entry = str(data.get("entry", "Market"))
    sl = str(data.get("sl", "-"))
    tp1 = str(data.get("tp1", "-"))
    note = data.get("note", "Auto Webhook Alert")
    sig = Signal(side=side, entry=entry, sl=sl, tp1=tp1, note=note)
    return send_signal(sig)

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OTL Gold Quant Bubble Terminal</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, monospace; }
  body { background: #04060b; color: #e2e8f0; padding: 10px; min-height: 100vh; }
  .topbar {
    display: flex; justify-content: space-between; align-items: center;
    background: #0a0f1a; padding: 9px 14px; border-radius: 10px;
    border: 1px solid #1b2538; margin-bottom: 10px; flex-wrap: wrap; gap: 10px;
  }
  .brand { font-size: 15px; font-weight: 700; color: #facc15; letter-spacing: 0.4px; }
  .price-box { font-size: 17px; font-weight: 700; color: #22c55e; background: #06131c; padding: 4px 12px; border-radius: 6px; border: 1px solid #1e3a4c; }
  .clock { font-size: 12px; color: #94a3b8; }

  .layout { display: grid; grid-template-columns: minmax(0, 1fr) 330px; gap: 10px; }
  @media(max-width: 1020px) { .layout { grid-template-columns: 1fr; } }

  .card { background: #0a0f1a; border: 1px solid #1b2538; border-radius: 10px; padding: 10px; min-width: 0; }
  .toolbar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
  .legend { display: flex; gap: 10px; font-size: 11px; color: #cbd5e1; flex-wrap: wrap; align-items: center; }
  .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; }
  .filters { display: flex; gap: 5px; flex-wrap: wrap; align-items: center; }
  .filters select, .filters input {
    background: #05080f; border: 1px solid #2b3a55; color: #f8fafc;
    padding: 4px 7px; border-radius: 5px; font-size: 11px; width: auto;
  }

  canvas {
    width: 100%; height: 610px; background: #030509;
    border: 1px solid #1b2538; border-radius: 8px; display: block; cursor: crosshair;
  }
  #otlStatus { margin-top: 6px; font-size: 11px; color: #94a3b8; }

  /* Right Sidebar: Quant Cockpit + Tabs */
  .cockpit {
    background: #060a13; border: 1px solid #1e2a40; border-radius: 8px;
    padding: 9px; margin-bottom: 10px; font-size: 11px; line-height: 1.6;
  }
  .cockpit-title { font-size: 11px; font-weight: 700; color: #38bdf8; letter-spacing: 0.6px; margin-bottom: 6px; border-bottom: 1px solid #1e2a40; padding-bottom: 4px; }
  .kv { display: flex; justify-content: space-between; gap: 6px; }
  .kv span:first-child { color: #94a3b8; }
  .bull { color: #22c55e; font-weight: 700; }
  .bear { color: #ef4444; font-weight: 700; }
  .cyan { color: #38bdf8; font-weight: 700; }
  .gold { color: #facc15; font-weight: 700; }

  .tabs { display: flex; gap: 6px; margin-bottom: 8px; }
  .tab-btn {
    flex: 1; padding: 7px; border: 1px solid #1e2a40; background: #060a13;
    color: #94a3b8; border-radius: 6px; font-size: 11px; font-weight: 700; cursor: pointer;
  }
  .tab-btn.active { background: #172554; color: #38bdf8; border-color: #38bdf8; }

  .feed { max-height: 410px; overflow-y: auto; font-size: 11px; }
  .trade-row { display: flex; justify-content: space-between; padding: 7px 5px; border-bottom: 1px solid #151e30; align-items: center; }
  .badge { font-weight: 700; padding: 2px 5px; border-radius: 4px; font-size: 10px; color: #fff; }

  label { display: block; font-size: 11px; color: #94a3b8; margin-top: 8px; margin-bottom: 3px; }
  .bot-form input { width: 100%; padding: 8px; background: #05080f; border: 1px solid #2b3a55; border-radius: 6px; color: #f8fafc; font-size: 12px; }
  .btn-row { display: flex; gap: 8px; margin-top: 12px; }
  .btn-buy, .btn-sell { flex: 1; padding: 10px; border: none; border-radius: 6px; font-weight: 700; cursor: pointer; font-size: 12px; color: #fff; }
  .btn-buy { background: #16a34a; }
  .btn-sell { background: #dc2626; }
  #status { margin-top: 8px; font-size: 11px; color: #cbd5e1; }

  .tooltip {
    position: fixed; pointer-events: none; background: rgba(5,9,18,0.97);
    border: 1px solid #475569; padding: 8px 10px; border-radius: 6px;
    font-size: 11px; color: #f8fafc; display: none; z-index: 999; line-height: 1.5;
  }
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">⚡ OTL GOLD QUANT BUBBLE TERMINAL</div>
    <div class="price-box">GOLD: <span id="livePrice">Loading...</span></div>
    <div class="clock" id="clock"></div>
  </div>

  <div class="layout">
    <!-- Main Full-Screen OTL Quant Bubble Chart -->
    <div class="card">
      <div class="toolbar">
        <div class="legend">
          <span><i class="dot" style="background:#38bdf8"></i>LC (Buy Call)</span>
          <span><i class="dot" style="background:#22c55e"></i>SP (Sell Put / Support)</span>
          <span><i class="dot" style="background:#f97316"></i>LP (Buy Put)</span>
          <span><i class="dot" style="background:#ef4444"></i>SC (Sell Call / Resist)</span>
        </div>
        <div class="filters">
          <select id="labelMode" onchange="renderAll()" title="Bubble Labels">
            <option value="BOTH" selected>Label: $ + Lots</option>
            <option value="PREM">Label: $ Prem</option>
            <option value="LOTS">Label: Lots</option>
            <option value="OFF">Label: Off</option>
          </select>
          <select id="rangeFilter" onchange="renderAll()">
            <option value="AUTO" selected>Zoom: Auto Clean</option>
            <option value="50">Range: ±50</option>
            <option value="100">Range: ±100</option>
            <option value="180">Range: ±180</option>
            <option value="ALL">Range: All</option>
          </select>
          <select id="contractFilter" onchange="renderAll()">
            <option value="ALL">All Exp</option>
            <option value="monthly">Monthly</option>
            <option value="weekly">Weekly</option>
            <option value="0dte">0DTE</option>
            <option value="1dte">1DTE</option>
          </select>
          <select id="typeFilter" onchange="renderAll()">
            <option value="ALL">All Types</option>
            <option value="LC">LC Only</option>
            <option value="SP">SP Only</option>
            <option value="LP">LP Only</option>
            <option value="SC">SC Only</option>
          </select>
          <input type="number" id="minPrem" value="90000" step="50000" style="width:82px" onchange="renderAll()" title="Min Premium ($)">
        </div>
      </div>

      <canvas id="bubbleCanvas"></canvas>
      <div id="otlStatus">Loading OTL bubble data...</div>
    </div>

    <!-- Right Sidebar: Quant Cockpit + Feed / Telegram Bot -->
    <div class="card">
      <div class="cockpit">
        <div class="cockpit-title">INSTITUTIONAL QUANT COCKPIT</div>
        <div class="kv"><span>Bull Flow (LC+SP)</span><span class="bull" id="hudBull">$0</span></div>
        <div class="kv"><span>Bear Flow (LP+SC)</span><span class="bear" id="hudBear">$0</span></div>
        <div class="kv"><span>Net Flow Delta</span><span class="cyan" id="hudNet">$0</span></div>
        <div class="kv"><span>Put / Call Ratio</span><span class="gold" id="hudPC">-</span></div>
        <div class="kv"><span>Total Lots (Buy/Sell)</span><span id="hudLots">0 / 0</span></div>
        <div class="kv"><span>Max Buy Wall</span><span class="bull" id="hudBuyWall">-</span></div>
        <div class="kv"><span>Max Sell Wall</span><span class="bear" id="hudSellWall">-</span></div>
        <div class="kv"><span>Top Whale Order</span><span class="gold" id="hudWhale">-</span></div>
      </div>

      <div class="tabs">
        <button class="tab-btn active" id="tabFeed" onclick="switchTab('feed')">BIG TRADES (<span id="tradeCount">0</span>)</button>
        <button class="tab-btn" id="tabBot" onclick="switchTab('bot')">@GoldFXZbot</button>
      </div>

      <div id="paneFeed" class="feed"></div>

      <div id="paneBot" class="bot-form" style="display:none;">
        <label>Entry Price</label>
        <input type="text" id="entry" placeholder="e.g. 3680 - 3685">
        <label>Stop Loss (SL)</label>
        <input type="text" id="sl" placeholder="e.g. 3670">
        <label>Take Profit 1 (TP1)</label>
        <input type="text" id="tp1" placeholder="e.g. 3700">
        <label>Take Profit 2 (TP2 - Optional)</label>
        <input type="text" id="tp2" placeholder="e.g. 3720">
        <label>Note (Optional)</label>
        <input type="text" id="note" placeholder="e.g. Buy wall support">
        <div class="btn-row">
          <button class="btn-buy" onclick="sendSig('BUY')">🟢 SEND BUY</button>
          <button class="btn-sell" onclick="sendSig('SELL')">🔴 SEND SELL</button>
        </div>
        <div id="status"></div>
      </div>
    </div>
  </div>

  <div class="tooltip" id="tooltip"></div>

<script>
  let rawTrades = [];
  let plottedBubbles = [];
  let lastGoldPrice = null;

  function switchTab(name) {
    document.getElementById('paneFeed').style.display = name === 'feed' ? 'block' : 'none';
    document.getElementById('paneBot').style.display = name === 'bot' ? 'block' : 'none';
    document.getElementById('tabFeed').classList.toggle('active', name === 'feed');
    document.getElementById('tabBot').classList.toggle('active', name === 'bot');
  }

  function classify(t) {
    const isCall = (t.instrument_class || '').toUpperCase() === 'C';
    const isLong = (t.side || '').toUpperCase() === 'LONG';
    if (isLong && isCall) return { code: 'LC', color: '#38bdf8', fill: 'rgba(56,189,248,0.34)', bull: true, isCall: true };
    if (!isLong && !isCall) return { code: 'SP', color: '#22c55e', fill: 'rgba(34,197,94,0.34)', bull: true, isCall: false };
    if (isLong && !isCall) return { code: 'LP', color: '#f97316', fill: 'rgba(249,115,22,0.34)', bull: false, isCall: false };
    return { code: 'SC', color: '#ef4444', fill: 'rgba(239,68,68,0.34)', bull: false, isCall: true };
  }

  function fmtPrem(p) {
    if (p >= 1e6) return '$' + (p / 1e6).toFixed(2) + 'M';
    if (p >= 1e3) return '$' + Math.round(p / 1e3) + 'K';
    return '$' + Math.round(p);
  }

  function median(arr) {
    if (!arr.length) return 0;
    const s = [...arr].sort((a, b) => a - b);
    const m = Math.floor(s.length / 2);
    return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
  }

  async function updatePrice() {
    try {
      const r = await fetch('/api/gold-price');
      const d = await r.json();
      if (d.price) {
        lastGoldPrice = d.price;
        document.getElementById('livePrice').textContent = d.price.toFixed(2);
      }
    } catch (e) {}
  }

  function updateClock() {
    const now = new Date();
    const utc = now.toISOString().substr(11, 8);
    const bd = now.toLocaleTimeString('en-GB', { timeZone: 'Asia/Dhaka' });
    document.getElementById('clock').textContent = `UTC: ${utc} | GMT+6: ${bd}`;
  }

  async function loadOTL() {
    const status = document.getElementById('otlStatus');
    try {
      const r = await fetch('/api/otl-bubbles');
      const d = await r.json();
      if (!d.ok) {
        status.textContent = '⚠️ ' + (d.error || 'Data load hoyni');
        return;
      }
      rawTrades = Array.isArray(d.trades) ? d.trades : [];
      status.textContent = `✅ OTL live synced (${rawTrades.length} trades) · Auto refresh 60s · Hover bubble for exact details`;
      renderAll();
    } catch (e) {
      status.textContent = '❌ OTL fetch error: ' + e.message;
    }
  }

  function renderAll() {
    const tf = document.getElementById('typeFilter').value;
    const cf = document.getElementById('contractFilter').value;
    const minP = Number(document.getElementById('minPrem').value) || 0;

    const filtered = rawTrades.filter(t => {
      const c = classify(t).code;
      const ct = (t.contract_type || '').toLowerCase();
      const p = Number(t.premium) || 0;
      return (tf === 'ALL' || c === tf) && (cf === 'ALL' || ct.includes(cf)) && p >= minP;
    });

    document.getElementById('tradeCount').textContent = filtered.length;
    renderFeed(filtered);
    drawQuantChart(filtered);
  }

  function renderFeed(trades) {
    const feed = document.getElementById('paneFeed');
    feed.innerHTML = trades.slice(0, 100).map(t => {
      const c = classify(t);
      const time = (t.timestamp || '').substr(11, 8);
      return `<div class="trade-row">
        <div>
          <span class="badge" style="background:${c.color}">${c.code}</span>
          <strong style="margin-left:4px">${t.symbol || ''}</strong>
          <div style="color:#94a3b8;font-size:10px">Strike ${parseFloat(t.strike||0).toFixed(0)} · Ref ${parseFloat(t.underlying_price||0).toFixed(1)} · ${time}Z</div>
        </div>
        <div style="text-align:right">
          <div style="font-weight:700;color:${c.color}">${fmtPrem(Number(t.premium)||0)}</div>
          <div style="color:#94a3b8;font-size:10px">x${t.size || 0} lots</div>
        </div>
      </div>`;
    }).join('');
  }

  function drawQuantChart(trades) {
    const canvas = document.getElementById('bubbleCanvas');
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    const ctx = canvas.getContext('2d');
    ctx.scale(dpr, dpr);
    const W = rect.width, H = rect.height;
    ctx.clearRect(0, 0, W, H);
    plottedBubbles = [];

    if (!trades.length) {
      ctx.fillStyle = '#64748b';
      ctx.font = '13px monospace';
      ctx.fillText('No trades matching current filter', 20, H / 2);
      return;
    }

    const sorted = [...trades].sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
    const allPrices = sorted.map(t => parseFloat(t.underlying_price) || parseFloat(t.strike)).filter(n => !isNaN(n) && n > 0);
    const medP = median(allPrices);

    const rangeMode = document.getElementById('rangeFilter').value;
    let minP, maxP, plotTrades = sorted;

    if (rangeMode === 'AUTO') {
      const clean = allPrices.filter(p => Math.abs(p - medP) <= 150);
      const base = clean.length ? clean : allPrices;
      minP = Math.floor((Math.min(...base) - 10) / 5) * 5;
      maxP = Math.ceil((Math.max(...base) + 10) / 5) * 5;
      plotTrades = sorted.filter(t => {
        const p = parseFloat(t.underlying_price) || parseFloat(t.strike);
        return p >= minP && p <= maxP;
      });
    } else if (rangeMode === 'ALL') {
      minP = Math.min(...allPrices) - 15;
      maxP = Math.max(...allPrices) + 15;
    } else {
      const half = Number(rangeMode);
      const center = lastGoldPrice && Math.abs(lastGoldPrice - medP) < 250 ? lastGoldPrice : medP;
      minP = Math.floor((center - half) / 5) * 5;
      maxP = Math.ceil((center + half) / 5) * 5;
      plotTrades = sorted.filter(t => {
        const p = parseFloat(t.underlying_price) || parseFloat(t.strike);
        return p >= minP && p <= maxP;
      });
    }
    if (maxP <= minP) maxP = minP + 40;

    // Quant Cockpit calculations + volume profile bins
    let bullSum = 0, bearSum = 0, callSum = 0, putSum = 0;
    let bullLots = 0, bearLots = 0, whale = null;
    const binSize = Math.max(4, Math.round((maxP - minP) / 32));
    const profile = {};

    plotTrades.forEach(t => {
      const c = classify(t);
      const p = Number(t.premium) || 0;
      const lots = Number(t.size) || 0;
      const pr = parseFloat(t.underlying_price) || parseFloat(t.strike);
      if (c.bull) { bullSum += p; bullLots += lots; } else { bearSum += p; bearLots += lots; }
      if (c.isCall) callSum += p; else putSum += p;
      if (!whale || p > (Number(whale.premium) || 0)) whale = t;

      const bin = Math.round(pr / binSize) * binSize;
      if (!profile[bin]) profile[bin] = { bull: 0, bear: 0, bullLots: 0, bearLots: 0 };
      if (c.bull) { profile[bin].bull += p; profile[bin].bullLots += lots; }
      else { profile[bin].bear += p; profile[bin].bearLots += lots; }
    });

    let maxBuyBin = null, maxBuyVal = 0, maxSellBin = null, maxSellVal = 0, maxProfVal = 1;
    Object.keys(profile).forEach(k => {
      const b = profile[k];
      if (b.bull > maxBuyVal) { maxBuyVal = b.bull; maxBuyBin = Number(k); }
      if (b.bear > maxSellVal) { maxSellVal = b.bear; maxSellBin = Number(k); }
      maxProfVal = Math.max(maxProfVal, b.bull + b.bear);
    });

    const net = bullSum - bearSum;
    document.getElementById('hudBull').textContent = fmtPrem(bullSum);
    document.getElementById('hudBear').textContent = fmtPrem(bearSum);
    const netEl = document.getElementById('hudNet');
    netEl.textContent = (net >= 0 ? '+' : '-') + fmtPrem(Math.abs(net));
    netEl.style.color = net >= 0 ? '#22c55e' : '#ef4444';
    document.getElementById('hudPC').textContent = callSum > 0 ? (putSum / callSum).toFixed(2) : '-';
    document.getElementById('hudLots').innerHTML = `<span class="bull">${bullLots}</span> / <span class="bear">${bearLots}</span>`;
    document.getElementById('hudBuyWall').textContent = maxBuyBin !== null ? `${maxBuyBin} (${fmtPrem(maxBuyVal)})` : '-';
    document.getElementById('hudSellWall').textContent = maxSellBin !== null ? `${maxSellBin} (${fmtPrem(maxSellVal)})` : '-';
    document.getElementById('hudWhale').textContent = whale ? `${fmtPrem(Number(whale.premium))} @ ${parseFloat(whale.strike||0).toFixed(0)}` : '-';

    // Layout: Main Bubble Chart + Price Ladder + Right Volume Profile Strip
    const padL = 12, padT = 18, padB = 26;
    const axisW = 58, profW = 150;
    const plotW = W - padL - axisW - profW - 12;
    const plotH = H - padT - padB;
    const axisX = padL + plotW + 4;
    const profX = axisX + axisW + 6;

    const times = plotTrades.map(t => new Date(t.timestamp).getTime()).filter(n => !isNaN(n));
    if (!times.length) return;
    const minT = Math.min(...times), maxT = Math.max(...times) || (minT + 1);

    const toX = ts => padL + ((ts - minT) / Math.max(maxT - minT, 1)) * (plotW - 12);
    const toY = pr => padT + ((maxP - pr) / (maxP - minP)) * plotH;

    // Horizontal grid + center price ladder
    ctx.strokeStyle = 'rgba(148,163,184,0.10)';
    ctx.fillStyle = '#94a3b8';
    ctx.font = '10px monospace';
    ctx.lineWidth = 1;
    const rows = 10;
    for (let i = 0; i <= rows; i++) {
      const y = padT + plotH * (i / rows);
      const val = maxP - (maxP - minP) * (i / rows);
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - 8, y); ctx.stroke();
      ctx.fillText(val.toFixed(0), axisX + 10, y + 3);
    }

    // Ladder borders
    ctx.strokeStyle = 'rgba(148,163,184,0.22)';
    ctx.strokeRect(axisX, padT, axisW, plotH);

    // Vertical grid + time axis
    const cols = 7;
    for (let i = 0; i <= cols; i++) {
      const x = padL + (plotW - 12) * (i / cols);
      const tVal = new Date(minT + (maxT - minT) * (i / cols));
      const lbl = tVal.toISOString().substr(11, 5);
      ctx.strokeStyle = 'rgba(148,163,184,0.08)';
      ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, H - padB); ctx.stroke();
      ctx.fillStyle = '#94a3b8';
      ctx.fillText(lbl, Math.max(padL, x - 14), H - 8);
    }

    // Profile Header
    ctx.fillStyle = '#38bdf8';
    ctx.font = 'bold 9px monospace';
    ctx.fillText('BUY/SELL VOLUME PROFILE', profX, padT - 5);

    // Draw Horizontal Buy vs Sell Volume Profile bars right of the price ladder
    const barH = Math.max(4, Math.min(16, (binSize / (maxP - minP)) * plotH - 1));
    Object.keys(profile).forEach(k => {
      const price = Number(k);
      const b = profile[k];
      const y = toY(price) - barH / 2;
      const bullW = (b.bull / maxProfVal) * (profW - 8);
      const bearW = (b.bear / maxProfVal) * (profW - 8);
      if (bullW > 0) {
        ctx.fillStyle = 'rgba(34,197,94,0.72)';
        ctx.fillRect(profX, y, bullW, barH);
      }
      if (bearW > 0) {
        ctx.fillStyle = 'rgba(239,68,68,0.72)';
        ctx.fillRect(profX + bullW, y, bearW, barH);
      }
    });

    // Auto Key Level Dashed Lines (Buy Wall & Sell Wall)
    if (maxBuyBin !== null && maxBuyBin >= minP && maxBuyBin <= maxP) {
      const y = toY(maxBuyBin);
      ctx.setLineDash([5, 4]);
      ctx.strokeStyle = 'rgba(34,197,94,0.68)';
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - 8, y); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#22c55e';
      ctx.font = 'bold 9px monospace';
      ctx.fillText(`BUY WALL ${maxBuyBin} (${fmtPrem(maxBuyVal)})`, padL + 4, y - 4);
    }
    if (maxSellBin !== null && maxSellBin >= minP && maxSellBin <= maxP) {
      const y = toY(maxSellBin);
      ctx.setLineDash([5, 4]);
      ctx.strokeStyle = 'rgba(239,68,68,0.68)';
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - 8, y); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#ef4444';
      ctx.font = 'bold 9px monospace';
      ctx.fillText(`SELL WALL ${maxSellBin} (${fmtPrem(maxSellVal)})`, padL + 4, y - 4);
    }

    // White underlying price line behind bubbles
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(241,245,249,0.76)';
    ctx.lineWidth = 1.6;
    let started = false;
    plotTrades.forEach(t => {
      const ts = new Date(t.timestamp).getTime();
      const pr = parseFloat(t.underlying_price);
      if (isNaN(ts) || isNaN(pr)) return;
      const x = toX(ts), y = toY(pr);
      if (!started) { ctx.moveTo(x, y); started = true; }
      else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Draw Bubbles (largest first so smaller ones stay visible)
    const maxPrem = Math.max(...plotTrades.map(t => Number(t.premium) || 1), 150000);
    const labelMode = document.getElementById('labelMode').value;
    const bubbleOrder = [...plotTrades].sort((a, b) => (Number(b.premium) || 0) - (Number(a.premium) || 0));

    bubbleOrder.forEach(t => {
      const ts = new Date(t.timestamp).getTime();
      const pr = parseFloat(t.underlying_price) || parseFloat(t.strike);
      if (isNaN(ts) || isNaN(pr)) return;
      const x = toX(ts), y = toY(pr);
      const prem = Number(t.premium) || 0;
      const r = Math.max(5, Math.min(34, Math.sqrt(prem / maxPrem) * 34));
      const c = classify(t);

      if (r >= 17) {
        ctx.beginPath();
        ctx.arc(x, y, r + 3, 0, Math.PI * 2);
        ctx.strokeStyle = c.color;
        ctx.globalAlpha = 0.28;
        ctx.lineWidth = 2;
        ctx.stroke();
        ctx.globalAlpha = 1;
      }

      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = c.fill;
      ctx.fill();
      ctx.strokeStyle = c.color;
      ctx.lineWidth = 1.4;
      ctx.stroke();

      plottedBubbles.push({ x, y, r, trade: t, code: c.code, color: c.color });
    });

    // Clean Volume/Dollar Labels on significant bubbles
    if (labelMode !== 'OFF') {
      const labelThreshold = maxPrem * 0.11;
      const topLabels = [...plottedBubbles]
        .filter(b => (Number(b.trade.premium) || 0) >= labelThreshold)
        .sort((a, b) => (Number(b.trade.premium) || 0) - (Number(a.trade.premium) || 0))
        .slice(0, 30);

      ctx.textAlign = 'center';
      ctx.font = 'bold 9px monospace';
      const usedBoxes = [];
      topLabels.forEach(b => {
        const prem = Number(b.trade.premium) || 0;
        const lots = b.trade.size || 0;
        let txt = fmtPrem(prem);
        if (labelMode === 'LOTS') txt = `x${lots}`;
        else if (labelMode === 'BOTH') txt = `${fmtPrem(prem)} (${lots})`;

        const tw = ctx.measureText(txt).width + 6;
        const ly = Math.max(padT + 10, b.y - b.r - 4);
        const box = { x1: b.x - tw / 2, x2: b.x + tw / 2, y1: ly - 9, y2: ly + 3 };

        const overlap = usedBoxes.some(u => !(box.x2 < u.x1 || box.x1 > u.x2 || box.y2 < u.y1 || box.y1 > u.y2));
        if (overlap) return;
        usedBoxes.push(box);

        ctx.fillStyle = 'rgba(3,5,9,0.84)';
        ctx.fillRect(box.x1, box.y1, tw, 12);
        ctx.fillStyle = b.color;
        ctx.fillText(txt, b.x, ly);
      });
      ctx.textAlign = 'left';
    }

    // Live Gold Price Yellow Highlight Badge in the middle price ladder
    if (lastGoldPrice && lastGoldPrice >= minP && lastGoldPrice <= maxP) {
      const py = toY(lastGoldPrice);
      ctx.setLineDash([3, 3]);
      ctx.strokeStyle = 'rgba(250,204,21,0.75)';
      ctx.beginPath(); ctx.moveTo(padL, py); ctx.lineTo(W - 8, py); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#facc15';
      ctx.fillRect(axisX + 1, py - 9, axisW - 2, 18);
      ctx.fillStyle = '#04060b';
      ctx.font = 'bold 10px monospace';
      ctx.fillText(lastGoldPrice.toFixed(1), axisX + 6, py + 3);
    }
  }

  const canvas = document.getElementById('bubbleCanvas');
  const tooltip = document.getElementById('tooltip');
  canvas.addEventListener('mousemove', (e) => {
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    const hit = [...plottedBubbles].reverse().find(b => Math.hypot(mx - b.x, my - b.y) <= b.r + 3);
    if (hit) {
      const t = hit.trade;
      tooltip.style.display = 'block';
      tooltip.style.left = (e.clientX + 12) + 'px';
      tooltip.style.top = (e.clientY + 12) + 'px';
      tooltip.innerHTML = `<b style="color:${hit.color}">${hit.code} · ${t.symbol}</b> (${t.contract_type||''})<br>
        Premium: <b>${fmtPrem(Number(t.premium)||0)}</b> (Lots: ${t.size})<br>
        Strike: <b>${parseFloat(t.strike||0).toFixed(0)}</b> | Ref: <b>${parseFloat(t.underlying_price||0).toFixed(1)}</b><br>
        Time: ${(t.timestamp||'').replace('T',' ').substr(0,19)} UTC`;
    } else {
      tooltip.style.display = 'none';
    }
  });
  canvas.addEventListener('mouseleave', () => tooltip.style.display = 'none');

  async function sendSig(side) {
    const status = document.getElementById('status');
    status.textContent = 'Sending to @GoldFXZbot...';
    const payload = {
      side,
      entry: document.getElementById('entry').value.trim(),
      sl: document.getElementById('sl').value.trim(),
      tp1: document.getElementById('tp1').value.trim(),
      tp2: document.getElementById('tp2').value.trim(),
      note: document.getElementById('note').value.trim()
    };
    const r = await fetch('/api/send-signal', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const d = await r.json();
    status.textContent = d.ok ? '✅ Signal channel-e pathano hoyeche!' : '❌ Error: ' + (d.error || d.description);
  }

  updatePrice();
  updateClock();
  loadOTL();
  setInterval(updatePrice, 5000);
  setInterval(updateClock, 1000);
  setInterval(loadOTL, 60000);
  window.addEventListener('resize', () => renderAll());
</script>
</body>
</html>"""
