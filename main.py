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
  body { background: #0b0e14; color: #e2e8f0; padding: 12px; }
  .topbar { display: flex; justify-content: space-between; align-items: center; background: #131823; padding: 10px 16px; border-radius: 10px; border: 1px solid #1e293b; margin-bottom: 12px; flex-wrap: wrap; gap: 10px; }
  .brand { font-size: 16px; font-weight: 700; color: #f59e0b; }
  .price-box { font-size: 18px; font-weight: 700; color: #22c55e; }
  .clock { font-size: 12px; color: #94a3b8; }
  .grid { display: grid; grid-template-columns: minmax(0, 2.2fr) minmax(290px, 1fr); gap: 12px; margin-bottom: 12px; }
  @media(max-width: 960px) { .grid { grid-template-columns: 1fr; } }
  .card { background: #131823; border: 1px solid #1e293b; border-radius: 10px; padding: 12px; min-width: 0; position: relative; }
  .card-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; gap: 8px; flex-wrap: wrap; }
  .card h3 { font-size: 13px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; }
  iframe { width: 100%; height: 420px; border: none; border-radius: 8px; }
  canvas { width: 100%; height: 340px; background: #070a0f; border: 1px solid #1e293b; border-radius: 8px; display: block; cursor: crosshair; }
  label { display: block; font-size: 12px; color: #94a3b8; margin-top: 8px; margin-bottom: 4px; }
  input, select { width: 100%; padding: 8px 10px; background: #0b0e14; border: 1px solid #334155; border-radius: 6px; color: #f8fafc; font-size: 13px; }
  .btn-row { display: flex; gap: 8px; margin-top: 12px; }
  button { flex: 1; padding: 10px 8px; border: none; border-radius: 6px; font-weight: 700; cursor: pointer; font-size: 13px; }
  .btn-buy { background: #16a34a; color: #fff; }
  .btn-sell { background: #dc2626; color: #fff; }
  #status, #otlStatus { margin-top: 8px; font-size: 12px; color: #cbd5e1; }
  .legend { display: flex; gap: 10px; font-size: 11px; color: #cbd5e1; flex-wrap: wrap; }
  .dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 4px; }
  .feed { max-height: 340px; overflow-y: auto; font-size: 12px; }
  .trade-row { display: flex; justify-content: space-between; padding: 7px 6px; border-bottom: 1px solid #1e293b; align-items: center; }
  .badge { font-weight: 700; padding: 2px 6px; border-radius: 4px; font-size: 11px; color: #fff; }
  .tooltip { position: fixed; pointer-events: none; background: rgba(15,23,42,0.95); border: 1px solid #475569; padding: 8px 10px; border-radius: 6px; font-size: 12px; color: #f8fafc; display: none; z-index: 999; line-height: 1.5; }
  .filters { display: flex; gap: 8px; align-items: center; }
  .filters select, .filters input { width: auto; padding: 4px 8px; font-size: 12px; }
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">⚡ Gold Opt Live Terminal</div>
    <div class="price-box">GOLD: <span id="livePrice">Loading...</span></div>
    <div class="clock" id="clock"></div>
  </div>

  <!-- Row 1: TradingView Chart + Telegram Sender -->
  <div class="grid">
    <div class="card">
      <div class="card-head"><h3>Live XAUUSD Chart</h3></div>
      <iframe src="https://s.tradingview.com/widgetembed/?frameElementId=tv_gold&symbol=OANDA%3AXAUUSD&interval=15&hidesidetoolbar=0&symboledit=1&saveimage=0&toolbarbg=131823&theme=dark&style=1&timezone=Asia%2FDhaka"></iframe>
    </div>

    <div class="card">
      <div class="card-head"><h3>Send Entry to @GoldFXZbot</h3></div>
      <label>Entry Price</label>
      <input type="text" id="entry" placeholder="e.g. 3705 - 3710">
      <label>Stop Loss (SL)</label>
      <input type="text" id="sl" placeholder="e.g. 3695">
      <label>Take Profit 1 (TP1)</label>
      <input type="text" id="tp1" placeholder="e.g. 3725">
      <label>Take Profit 2 (TP2 - Optional)</label>
      <input type="text" id="tp2" placeholder="e.g. 3745">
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
        <h3>Live OTL Options Bubble Chart</h3>
        <div class="legend">
          <span><i class="dot" style="background:#3b82f6"></i>LC (Bull)</span>
          <span><i class="dot" style="background:#22c55e"></i>SP (Support)</span>
          <span><i class="dot" style="background:#f97316"></i>LP (Bear)</span>
          <span><i class="dot" style="background:#ef4444"></i>SC (Resist)</span>
        </div>
        <div class="filters">
          <select id="typeFilter" onchange="renderAll()">
            <option value="ALL">All Types</option>
            <option value="LC">LC Only</option>
            <option value="SP">SP Only</option>
            <option value="LP">LP Only</option>
            <option value="SC">SC Only</option>
          </select>
          <input type="number" id="minPrem" value="90000" step="50000" style="width:95px" onchange="renderAll()" title="Min Premium">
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

  function classify(t) {
    const isCall = (t.instrument_class || '').toUpperCase() === 'C';
    const isLong = (t.side || '').toUpperCase() === 'LONG';
    if (isLong && isCall) return { code: 'LC', color: '#3b82f6', rgba: 'rgba(59,130,246,0.58)' };
    if (!isLong && !isCall) return { code: 'SP', color: '#22c55e', rgba: 'rgba(34,197,94,0.58)' };
    if (isLong && !isCall) return { code: 'LP', color: '#f97316', rgba: 'rgba(249,115,22,0.58)' };
    return { code: 'SC', color: '#ef4444', rgba: 'rgba(239,68,68,0.58)' };
  }

  function fmtPrem(p) {
    if (p >= 1e6) return '$' + (p/1e6).toFixed(2) + 'M';
    if (p >= 1e3) return '$' + (p/1e3).toFixed(0) + 'K';
    return '$' + p;
  }

  async function updatePrice() {
    try {
      const r = await fetch('/api/gold-price');
      const d = await r.json();
      if (d.price) document.getElementById('livePrice').textContent = d.price.toFixed(2);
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
    const minP = Number(document.getElementById('minPrem').value) || 0;
    const filtered = rawTrades.filter(t => {
      const c = classify(t).code;
      const p = Number(t.premium) || 0;
      return (tf === 'ALL' || c === tf) && p >= minP;
    });
    document.getElementById('tradeCount').textContent = `${filtered.length} trades`;
    renderFeed(filtered);
    drawBubbles(filtered);
  }

  function renderFeed(trades) {
    const feed = document.getElementById('feed');
    feed.innerHTML = trades.slice(0, 60).map(t => {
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
      ctx.fillText('No bubbles matching filter', 20, H/2);
      return;
    }

    const padL = 52, padR = 16, padT = 18, padB = 26;
    const times = trades.map(t => new Date(t.timestamp).getTime()).filter(n => !isNaN(n));
    const prices = trades.map(t => parseFloat(t.underlying_price) || parseFloat(t.strike)).filter(n => !isNaN(n));
    const minT = Math.min(...times), maxT = Math.max(...times) || (minT + 1);
    let minP = Math.min(...prices) - 10, maxP = Math.max(...prices) + 10;
    if (maxP <= minP) maxP = minP + 20;

    // Grid lines
    ctx.strokeStyle = '#1e293b';
    ctx.fillStyle = '#64748b';
    ctx.font = '10px sans-serif';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 5; i++) {
      const y = padT + (H - padT - padB) * (i / 5);
      const val = maxP - (maxP - minP) * (i / 5);
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(W - padR, y); ctx.stroke();
      ctx.fillText(val.toFixed(0), 8, y + 3);
    }

    // Bubbles (plot using underlying_price over time)
    const maxPrem = Math.max(...trades.map(t => Number(t.premium)||1), 100000);
    trades.forEach(t => {
      const ts = new Date(t.timestamp).getTime();
      const pr = parseFloat(t.underlying_price) || parseFloat(t.strike);
      if (isNaN(ts) || isNaN(pr)) return;
      const x = padL + ((ts - minT) / Math.max(maxT - minT, 1)) * (W - padL - padR);
      const y = padT + ((maxP - pr) / (maxP - minP)) * (H - padT - padB);
      const prem = Number(t.premium) || 0;
      const r = Math.max(5, Math.min(34, Math.sqrt(prem / maxPrem) * 34));
      const c = classify(t);

      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = c.rgba;
      ctx.fill();
      ctx.strokeStyle = c.color;
      ctx.lineWidth = 1.2;
      ctx.stroke();

      plottedBubbles.push({ x, y, r, trade: t, code: c.code, color: c.color });
    });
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
