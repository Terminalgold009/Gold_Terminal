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
<title>Gold Opt wDTE Live Terminal</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }
  body { background: #070a10; color: #e2e8f0; padding: 12px; }
  .topbar { display: flex; justify-content: space-between; align-items: center; background: #101520; padding: 10px 16px; border-radius: 10px; border: 1px solid #1e293b; margin-bottom: 12px; flex-wrap: wrap; gap: 10px; }
  .brand { font-size: 16px; font-weight: 700; color: #f59e0b; }
  .price-box { font-size: 18px; font-weight: 700; color: #22c55e; }
  .clock { font-size: 12px; color: #94a3b8; }
  .grid { display: grid; grid-template-columns: minmax(0, 2.3fr) minmax(290px, 1fr); gap: 12px; margin-bottom: 12px; }
  @media(max-width: 960px) { .grid { grid-template-columns: 1fr; } }
  .card { background: #101520; border: 1px solid #1e293b; border-radius: 10px; padding: 12px; min-width: 0; }
  .card-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; gap: 8px; flex-wrap: wrap; }
  .card h3 { font-size: 12px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.6px; }
  iframe { width: 100%; height: 420px; border: none; border-radius: 8px; }
  canvas { width: 100%; height: 410px; background: #05070c; border: 1px solid #1e293b; border-radius: 8px; display: block; cursor: crosshair; }
  label { display: block; font-size: 12px; color: #94a3b8; margin-top: 8px; margin-bottom: 4px; }
  input, select { width: 100%; padding: 8px 10px; background: #070a10; border: 1px solid #334155; border-radius: 6px; color: #f8fafc; font-size: 13px; }
  .btn-row { display: flex; gap: 8px; margin-top: 12px; }
  button { flex: 1; padding: 10px 8px; border: none; border-radius: 6px; font-weight: 700; cursor: pointer; font-size: 13px; }
  .btn-buy { background: #16a34a; color: #fff; }
  .btn-sell { background: #dc2626; color: #fff; }
  #status, #otlStatus { margin-top: 8px; font-size: 12px; color: #cbd5e1; }
  .legend { display: flex; gap: 10px; font-size: 11px; color: #cbd5e1; flex-wrap: wrap; align-items: center; }
  .dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; }
  .sentiment { font-size: 12px; font-weight: 700; display: flex; gap: 12px; }
  .bull-txt { color: #22c55e; }
  .bear-txt { color: #ef4444; }
  .feed { max-height: 410px; overflow-y: auto; font-size: 12px; }
  .trade-row { display: flex; justify-content: space-between; padding: 7px 6px; border-bottom: 1px solid #1a2234; align-items: center; }
  .badge { font-weight: 700; padding: 2px 6px; border-radius: 4px; font-size: 10px; color: #fff; }
  .tooltip { position: fixed; pointer-events: none; background: rgba(11,15,25,0.96); border: 1px solid #475569; padding: 8px 10px; border-radius: 6px; font-size: 12px; color: #f8fafc; display: none; z-index: 999; line-height: 1.5; }
  .filters { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
  .filters select, .filters input { width: auto; padding: 4px 7px; font-size: 11px; }
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">⚡ Gold Opt wDTE Live Terminal</div>
    <div class="price-box">GOLD: <span id="livePrice">Loading...</span></div>
    <div class="clock" id="clock"></div>
  </div>

  <!-- Row 1: TradingView Chart + Telegram Sender -->
  <div class="grid">
    <div class="card">
      <div class="card-head">
        <h3>Live XAUUSD Chart (Indicators button theke Moving Average / EMA add koro)</h3>
      </div>
      <iframe src="https://s.tradingview.com/widgetembed/?frameElementId=tv_gold&symbol=OANDA%3AXAUUSD&interval=15&hidesidetoolbar=0&symboledit=1&saveimage=0&toolbarbg=101520&theme=dark&style=1&timezone=Asia%2FDhaka"></iframe>
    </div>

    <div class="card">
      <div class="card-head"><h3>Send Entry to @GoldFXZbot</h3></div>
      <label>Entry Price</label>
      <input type="text" id="entry" placeholder="e.g. 3680 - 3685">
      <label>Stop Loss (SL)</label>
      <input type="text" id="sl" placeholder="e.g. 3670">
      <label>Take Profit 1 (TP1)</label>
      <input type="text" id="tp1" placeholder="e.g. 3700">
      <label>Take Profit 2 (TP2 - Optional)</label>
      <input type="text" id="tp2" placeholder="e.g. 3720">
      <label>Note (Optional)</label>
      <input type="text" id="note" placeholder="e.g. Support bounce">
      <div class="btn-row">
        <button class="btn-buy" onclick="sendSig('BUY')">🟢 SEND BUY</button>
        <button class="btn-sell" onclick="sendSig('SELL')">🔴 SEND SELL</button>
      </div>
      <div id="status"></div>
    </div>
  </div>

  <!-- Row 2: Live OTL Bubble Chart + Big Trades Feed -->
  <div class="grid">
    <div class="card">
      <div class="card-head">
        <div>
          <h3>Live OTL Options Flow</h3>
          <div class="sentiment" id="sentiment">
            <span class="bull-txt">Bull (LC+SP): $0</span>
            <span class="bear-txt">Bear (LP+SC): $0</span>
          </div>
        </div>
        <div class="legend">
          <span><i class="dot" style="background:#3b82f6"></i>LC</span>
          <span><i class="dot" style="background:#22c55e"></i>SP</span>
          <span><i class="dot" style="background:#f97316"></i>LP</span>
          <span><i class="dot" style="background:#ef4444"></i>SC</span>
        </div>
        <div class="filters">
          <select id="rangeFilter" onchange="renderAll()" title="Y-Axis Zoom">
            <option value="AUTO" selected>Zoom: Auto Clean</option>
            <option value="60">Range: ±60</option>
            <option value="120">Range: ±120</option>
            <option value="200">Range: ±200</option>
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
          <input type="number" id="minPrem" value="90000" step="50000" style="width:88px" onchange="renderAll()" title="Min Premium ($)">
        </div>
      </div>
      <canvas id="bubbleCanvas"></canvas>
      <div id="otlStatus">Loading OTL bubble data...</div>
    </div>

    <div class="card">
      <div class="card-head"><h3>Big Trades Feed</h3><span id="tradeCount" style="font-size:11px;color:#94a3b8;">0</span></div>
      <div class="feed" id="feed"></div>
    </div>
  </div>

  <div class="tooltip" id="tooltip"></div>

<script>
  let rawTrades = [];
  let plottedBubbles = [];
  let lastGoldPrice = null;

  function classify(t) {
    const isCall = (t.instrument_class || '').toUpperCase() === 'C';
    const isLong = (t.side || '').toUpperCase() === 'LONG';
    if (isLong && isCall) return { code: 'LC', color: '#3b82f6', fill: 'rgba(59,130,246,0.42)', bull: true };
    if (!isLong && !isCall) return { code: 'SP', color: '#22c55e', fill: 'rgba(34,197,94,0.42)', bull: true };
    if (isLong && !isCall) return { code: 'LP', color: '#f97316', fill: 'rgba(249,115,22,0.42)', bull: false };
    return { code: 'SC', color: '#ef4444', fill: 'rgba(239,68,68,0.42)', bull: false };
  }

  function fmtPrem(p) {
    if (p >= 1e6) return '$' + (p/1e6).toFixed(2) + 'M';
    if (p >= 1e3) return '$' + (p/1e3).toFixed(0) + 'K';
    return '$' + p;
  }

  function median(arr) {
    if (!arr.length) return 0;
    const s = [...arr].sort((a, b) => a - b);
    const mid = Math.floor(s.length / 2);
    return s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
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
      status.textContent = `✅ OTL live synced (${rawTrades.length} trades)`;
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
      const matchType = (tf === 'ALL' || c === tf);
      const matchContract = (cf === 'ALL' || ct.includes(cf));
      return matchType && matchContract && p >= minP;
    });

    let bullSum = 0, bearSum = 0;
    filtered.forEach(t => {
      const c = classify(t);
      const p = Number(t.premium) || 0;
      if (c.bull) bullSum += p; else bearSum += p;
    });
    document.getElementById('sentiment').innerHTML =
      `<span class="bull-txt">Bull (LC+SP): ${fmtPrem(bullSum)}</span>` +
      `<span class="bear-txt">Bear (LP+SC): ${fmtPrem(bearSum)}</span>`;

    document.getElementById('tradeCount').textContent = `${filtered.length} trades`;
    renderFeed(filtered);
    drawBubbles(filtered);
  }

  function renderFeed(trades) {
    const feed = document.getElementById('feed');
    feed.innerHTML = trades.slice(0, 80).map(t => {
      const c = classify(t);
      const time = (t.timestamp || '').substr(11, 8);
      return `<div class="trade-row">
        <div>
          <span class="badge" style="background:${c.color}">${c.code}</span>
          <strong style="margin-left:4px">${t.symbol || ''}</strong>
          <div style="color:#94a3b8;font-size:11px">Strike ${parseFloat(t.strike||0).toFixed(0)} · Ref ${parseFloat(t.underlying_price||0).toFixed(1)} · ${time}Z</div>
        </div>
        <div style="text-align:right">
          <div style="font-weight:700;color:${c.color}">${fmtPrem(Number(t.premium)||0)}</div>
          <div style="color:#94a3b8;font-size:11px">x${t.size || 0}</div>
        </div>
      </div>`;
    }).join('');
  }

  function drawBubbles(trades) {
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
      ctx.font = '13px sans-serif';
      ctx.fillText('No bubbles matching filter', 20, H / 2);
      return;
    }

    // Sort chronologically for clean white price line
    const sorted = [...trades].sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
    const allPrices = sorted.map(t => parseFloat(t.underlying_price) || parseFloat(t.strike)).filter(n => !isNaN(n) && n > 0);
    const medP = median(allPrices);

    const rangeMode = document.getElementById('rangeFilter').value;
    let minP, maxP, plotTrades = sorted;

    if (rangeMode === 'AUTO') {
      // Remove extreme far-dated outliers (more than ±160 from median)
      const cleanPrices = allPrices.filter(p => Math.abs(p - medP) <= 160);
      const base = cleanPrices.length ? cleanPrices : allPrices;
      minP = Math.floor((Math.min(...base) - 12) / 10) * 10;
      maxP = Math.ceil((Math.max(...base) + 12) / 10) * 10;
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
      minP = Math.floor((center - half) / 10) * 10;
      maxP = Math.ceil((center + half) / 10) * 10;
      plotTrades = sorted.filter(t => {
        const p = parseFloat(t.underlying_price) || parseFloat(t.strike);
        return p >= minP && p <= maxP;
      });
    }
    if (maxP <= minP) maxP = minP + 40;

    const padL = 14, padR = 58, padT = 18, padB = 28;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const times = plotTrades.map(t => new Date(t.timestamp).getTime()).filter(n => !isNaN(n));
    if (!times.length) return;
    const minT = Math.min(...times), maxT = Math.max(...times) || (minT + 1);

    const toX = ts => padL + ((ts - minT) / Math.max(maxT - minT, 1)) * plotW;
    const toY = pr => padT + ((maxP - pr) / (maxP - minP)) * plotH;

    // Horizontal grid + right-side price axis
    ctx.strokeStyle = 'rgba(148,163,184,0.12)';
    ctx.fillStyle = '#94a3b8';
    ctx.font = '10px sans-serif';
    ctx.lineWidth = 1;
    const rows = 8;
    for (let i = 0; i <= rows; i++) {
      const y = padT + plotH * (i / rows);
      const val = maxP - (maxP - minP) * (i / rows);
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.fillText(val.toFixed(0), W - padR + 8, y + 3);
    }

    // Vertical grid + bottom time axis
    const cols = 6;
    for (let i = 0; i <= cols; i++) {
      const x = padL + plotW * (i / cols);
      const tVal = new Date(minT + (maxT - minT) * (i / cols));
      const lbl = tVal.toISOString().substr(11, 5);
      ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, H - padB); ctx.stroke();
      ctx.fillText(lbl, Math.max(padL, x - 14), H - 10);
    }

    // Draw white underlying price line behind bubbles
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(226,232,240,0.75)';
    ctx.lineWidth = 1.4;
    let started = false;
    plotTrades.forEach(t => {
      const ts = new Date(t.timestamp).getTime();
      const pr = parseFloat(t.underlying_price);
      if (isNaN(ts) || isNaN(pr) || pr < minP || pr > maxP) return;
      const x = toX(ts), y = toY(pr);
      if (!started) { ctx.moveTo(x, y); started = true; }
      else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Draw bubbles sorted largest-first so smaller bubbles remain visible
    const maxPrem = Math.max(...plotTrades.map(t => Number(t.premium) || 1), 150000);
    const bubbleOrder = [...plotTrades].sort((a, b) => (Number(b.premium) || 0) - (Number(a.premium) || 0));

    bubbleOrder.forEach(t => {
      const ts = new Date(t.timestamp).getTime();
      const pr = parseFloat(t.underlying_price) || parseFloat(t.strike);
      if (isNaN(ts) || isNaN(pr)) return;
      const x = toX(ts), y = toY(pr);
      const prem = Number(t.premium) || 0;
      const r = Math.max(4, Math.min(28, Math.sqrt(prem / maxPrem) * 28));
      const c = classify(t);

      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = c.fill;
      ctx.fill();
      ctx.strokeStyle = c.color;
      ctx.lineWidth = 1.2;
      ctx.stroke();

      plottedBubbles.push({ x, y, r, trade: t, code: c.code, color: c.color });
    });

    // Yellow highlight badge for live gold price if inside range
    if (lastGoldPrice && lastGoldPrice >= minP && lastGoldPrice <= maxP) {
      const py = toY(lastGoldPrice);
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = 'rgba(234,179,8,0.65)';
      ctx.beginPath(); ctx.moveTo(padL, py); ctx.lineTo(W - padR, py); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#eab308';
      ctx.fillRect(W - padR + 2, py - 9, 52, 18);
      ctx.fillStyle = '#070a10';
      ctx.font = 'bold 10px sans-serif';
      ctx.fillText(lastGoldPrice.toFixed(1), W - padR + 6, py + 3);
    }
  }

  const canvas = document.getElementById('bubbleCanvas');
  const tooltip = document.getElementById('tooltip');
  canvas.addEventListener('mousemove', (e) => {
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    // Check smallest/front bubble first
    const hit = [...plottedBubbles].reverse().find(b => Math.hypot(mx - b.x, my - b.y) <= b.r + 3);
    if (hit) {
      const t = hit.trade;
      tooltip.style.display = 'block';
      tooltip.style.left = (e.clientX + 12) + 'px';
      tooltip.style.top = (e.clientY + 12) + 'px';
      tooltip.innerHTML = `<b style="color:${hit.color}">${hit.code} · ${t.symbol}</b> (${t.contract_type||''})<br>
        Premium: <b>${fmtPrem(Number(t.premium)||0)}</b> (Size: ${t.size})<br>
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
