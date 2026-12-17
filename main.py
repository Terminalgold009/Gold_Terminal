import os
import requests
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Gold Opt wDTE Live Server")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "")  # e.g. @yourchannel or -100xxxxxxxxxx
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")   # optional security token

class Signal(BaseModel):
    side: str        # BUY or SELL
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
        # Binance public API (PAXGUSDT tracks spot gold closely)
        r = requests.get("https://api.binance.com/api/v3/ticker/24hr?symbol=PAXGUSDT", timeout=5)
        data = r.json()
        return {
            "price": float(data["lastPrice"]),
            "high": float(data["highPrice"]),
            "low": float(data["lowPrice"]),
            "change_pct": float(data["priceChangePercent"])
        }
    except Exception as e:
        return {"error": str(e)}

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
  body { background: #0b0e14; color: #e2e8f0; padding: 14px; }
  .topbar { display: flex; justify-content: space-between; align-items: center; background: #131823; padding: 12px 18px; border-radius: 10px; border: 1px solid #1e293b; margin-bottom: 14px; flex-wrap: wrap; gap: 10px; }
  .brand { font-size: 18px; font-weight: 700; color: #f59e0b; }
  .price-box { font-size: 20px; font-weight: 700; color: #22c55e; }
  .grid { display: grid; grid-template-columns: 2fr 1fr; gap: 14px; }
  @media(max-width: 900px) { .grid { grid-template-columns: 1fr; } }
  .card { background: #131823; border: 1px solid #1e293b; border-radius: 10px; padding: 14px; }
  .card h3 { font-size: 14px; color: #94a3b8; margin-bottom: 10px; text-transform: uppercase; letter-spacing: 0.5px; }
  iframe { width: 100%; height: 480px; border: none; border-radius: 8px; }
  label { display: block; font-size: 12px; color: #94a3b8; margin-top: 10px; margin-bottom: 4px; }
  input, select { width: 100%; padding: 9px 10px; background: #0b0e14; border: 1px solid #334155; border-radius: 6px; color: #f8fafc; font-size: 14px; }
  .btn-row { display: flex; gap: 10px; margin-top: 14px; }
  button { flex: 1; padding: 11px; border: none; border-radius: 6px; font-weight: 700; cursor: pointer; font-size: 14px; }
  .btn-buy { background: #16a34a; color: #fff; }
  .btn-sell { background: #dc2626; color: #fff; }
  #status { margin-top: 12px; font-size: 13px; color: #cbd5e1; }
  .clock { font-size: 13px; color: #94a3b8; }
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">⚡ Gold Opt Live Terminal</div>
    <div class="price-box">GOLD: <span id="livePrice">Loading...</span> <span id="chg" style="font-size:13px;"></span></div>
    <div class="clock" id="clock"></div>
  </div>

  <div class="grid">
    <div class="card">
      <h3>Live XAUUSD Chart</h3>
      <iframe src="https://s.tradingview.com/widgetembed/?frameElementId=tv_gold&symbol=OANDA%3AXAUUSD&interval=15&hidesidetoolbar=0&symboledit=1&saveimage=0&toolbarbg=131823&theme=dark&style=1&timezone=Asia%2FDhaka"></iframe>
    </div>

    <div class="card">
      <h3>Send Entry to @GoldFXZbot</h3>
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

<script>
  async function updatePrice() {
    try {
      const r = await fetch('/api/gold-price');
      const d = await r.json();
      if (d.price) {
        document.getElementById('livePrice').textContent = d.price.toFixed(2);
        const chg = document.getElementById('chg');
        chg.textContent = `(${d.change_pct >= 0 ? '+' : ''}${d.change_pct.toFixed(2)}%)`;
        chg.style.color = d.change_pct >= 0 ? '#22c55e' : '#ef4444';
      }
    } catch (e) {}
  }

  function updateClock() {
    const now = new Date();
    const utc = now.toISOString().substr(11, 8);
    const bd = now.toLocaleTimeString('en-GB', { timeZone: 'Asia/Dhaka' });
    document.getElementById('clock').textContent = `UTC: ${utc} | GMT+6: ${bd}`;
  }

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
  setInterval(updatePrice, 5000);
  setInterval(updateClock, 1000);
</script>
</body>
</html>"""
