<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>GOLD TERMINAL // Institutional Quant</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Inter, system-ui, sans-serif; }
  html, body { background: #05080f; color: #e2e8f0; min-height: 100vh; overflow-x: hidden; }
  .mono { font-family: 'JetBrains Mono', 'Consolas', 'Courier New', monospace; font-variant-numeric: tabular-nums; }

  header {
    display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    padding: 8px 16px; background: #080d18; border-bottom: 1px solid #162032;
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .logo {
    width: 30px; height: 30px; border-radius: 7px;
    background: linear-gradient(135deg, #f59e0b, #d97706); color: #05080f;
    display: grid; place-items: center; font-weight: 900; font-size: 15px;
    box-shadow: 0 0 12px rgba(245,158,11,0.28);
  }
  .title { font-size: 13px; font-weight: 800; letter-spacing: 0.6px; color: #f8fafc; }
  .sub { font-size: 10px; color: #8492a6; display: flex; align-items: center; gap: 7px; margin-top: 2px; flex-wrap: wrap; }
  .dot { width: 6px; height: 6px; border-radius: 50%; background: #22c55e; display: inline-block; }
  .dot.err { background: #ef4444; }
  .dot.ws { background: #38bdf8; box-shadow: 0 0 6px #38bdf8; }

  .hdr-actions { display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }
  .offset-wrap {
    display: inline-flex; align-items: center; gap: 4px; background: #0d1526;
    border: 1px solid #334155; border-radius: 6px; padding: 3px 7px; font-size: 10px; color: #fbbf24; font-weight: 700;
  }
  .offset-wrap input {
    width: 46px; background: #05080f; border: 1px solid #1e293b; color: #fef08a;
    border-radius: 4px; padding: 2px 4px; font-size: 10.5px; font-weight: 700; text-align: center; outline: none;
  }
  .btn {
    border: 1px solid #1e293b; background: #0d1526; color: #94a3b8; padding: 5px 8px;
    border-radius: 6px; font-size: 10.5px; font-weight: 700; cursor: pointer; transition: 0.15s;
  }
  .btn:hover { border-color: #334155; color: #e2e8f0; }
  .btn.active { border-color: #0ea5e9; color: #38bdf8; background: rgba(14,165,233,0.12); }
  .btn.active-amber { border-color: #f59e0b; color: #fbbf24; background: rgba(245,158,11,0.12); }
  .btn.active-purple { border-color: #a855f7; color: #c084fc; background: rgba(168,85,247,0.12); }
  .btn.active-green { border-color: #22c55e; color: #4ade80; background: rgba(34,197,94,0.12); }
  .btn.active-cyan { border-color: #22d3ee; color: #67e8f9; background: rgba(34,211,238,0.12); }
  .btn-green { background: #0f3d23; color: #4ade80; border-color: #16a34a; }
  .btn-green:hover { background: #14532d; }

  .container { padding: 10px 14px 18px; max-width: 1920px; margin: 0 auto; }

  .contract-bar {
    display: flex; align-items: center; gap: 6px; flex-wrap: wrap; margin-bottom: 8px;
    background: #080d18; border: 1px solid #162032; border-radius: 7px; padding: 5px 8px;
  }
  .contract-label { font-size: 9.5px; font-weight: 800; color: #64748b; margin-right: 4px; letter-spacing: 0.5px; }
  .ctab {
    border: 1px solid #1e293b; background: #0b1220; color: #94a3b8; padding: 3px 9px;
    border-radius: 5px; font-size: 10px; font-weight: 700; cursor: pointer; transition: 0.15s;
  }
  .ctab:hover { color: #e2e8f0; border-color: #334155; }
  .ctab.active { border-color: #38bdf8; color: #38bdf8; background: rgba(56,189,248,0.14); }
  .ctab-meta { margin-left: auto; font-size: 9.5px; color: #94a3b8; }

  .kpis { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; margin-bottom: 8px; }
  @media (max-width: 1100px) { .kpis { grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); } }
  .kpi {
    background: #090f1c; border: 1px solid #162032; border-radius: 8px; padding: 8px 12px;
    display: flex; flex-direction: column; justify-content: center;
  }
  .kpi-label { font-size: 9.5px; text-transform: uppercase; letter-spacing: 0.6px; color: #64748b; font-weight: 700; }
  .kpi-val { font-size: 19px; font-weight: 800; margin-top: 2px; line-height: 1.15; }
  .kpi-sub { font-size: 10px; color: #64748b; margin-top: 3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .gold { color: #fbbf24; } .blue { color: #38bdf8; } .green { color: #22c55e; } .red { color: #ef4444; }

  .sent-bar { height: 4px; border-radius: 4px; background: #1e293b; overflow: hidden; display: flex; margin-top: 5px; }
  .sent-bull { background: #22c55e; transition: width 0.4s; }
  .sent-bear { background: #ef4444; transition: width 0.4s; }

  .gate-bar {
    display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    padding: 7px 12px; border-radius: 7px; margin-bottom: 8px;
    border: 1px solid #334155; background: #0b1220; font-size: 11px;
  }
  .gate-bar.bull { border-color: #16a34a; background: rgba(22,163,74,0.12); color: #4ade80; }
  .gate-bar.bear { border-color: #dc2626; background: rgba(220,38,38,0.12); color: #f87171; }
  .gate-bar.conflict { border-color: #f59e0b; background: rgba(245,158,11,0.11); color: #fde68a; }
  .gate-badge { font-weight: 900; letter-spacing: 0.4px; }
  .gate-detail { font-size: 10px; color: #cbd5e1; }

  .plan-row { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 8px; }
  @media (max-width: 900px) { .plan-row { grid-template-columns: 1fr; } }
  .plan-card {
    padding: 8px 12px; border-radius: 7px; font-size: 10.5px; line-height: 1.5;
    display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
  }
  .plan-buy { background: rgba(22,163,74,0.10); border: 1px solid #16a34a; color: #bbf7d0; }
  .plan-sell { background: rgba(220,38,38,0.10); border: 1px solid #dc2626; color: #fecaca; }
  .plan-tag { font-weight: 900; font-size: 11px; letter-spacing: 0.5px; }

  .plan-actions { display: flex; gap: 8px; justify-content: flex-end; align-items: center; flex-wrap: wrap; margin: -4px 0 8px; }

  .quant-row { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; margin-bottom: 10px; }
  @media (max-width: 1200px) { .quant-row { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  @media (max-width: 720px) { .quant-row { grid-template-columns: 1fr; } }
  .qcard { background: #090f1c; border: 1px solid #162032; border-radius: 8px; padding: 8px 11px; }
  .qcard-head {
    display: flex; justify-content: space-between; align-items: center;
    font-size: 9.5px; font-weight: 800; letter-spacing: 0.5px; color: #94a3b8;
    margin-bottom: 6px; padding-bottom: 4px; border-bottom: 1px solid #131c2e;
  }
  .qpill { padding: 1.5px 6px; border-radius: 4px; font-size: 9px; font-weight: 800; background: #1e293b; color: #cbd5e1; }
  .qpill.bull { background: rgba(34,197,94,0.18); color: #4ade80; border: 1px solid #16a34a; }
  .qpill.bear { background: rgba(239,68,68,0.18); color: #f87171; border: 1px solid #dc2626; }
  .qpill.warn { background: rgba(245,158,11,0.18); color: #fbbf24; border: 1px solid #d97706; }
  .qline { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: 10.5px; padding: 2px 0; color: #cbd5e1; }
  .qline span:first-child { color: #64748b; }

  .main-grid { display: grid; grid-template-columns: 1fr; gap: 12px; }
  .panel { background: #090f1c; border: 1px solid #162032; border-radius: 10px; padding: 10px 12px; }
  .chart-toolbar {
    display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
    padding-bottom: 8px; margin-bottom: 8px; border-bottom: 1px solid #131c2e;
  }
  .tf-group { display: flex; gap: 3px; background: #05080f; padding: 2px; border-radius: 6px; border: 1px solid #162032; }
  .tf-btn {
    border: 1px solid transparent; background: transparent; color: #64748b; font-size: 10.5px; font-weight: 700;
    padding: 4px 8px; border-radius: 4px; cursor: pointer; outline: none; transition: 0.12s;
  }
  .tf-btn:hover { color: #e2e8f0; background: #0f172a; }
  .tf-btn.active { background: #1e293b; color: #38bdf8; border-color: rgba(56,189,248,0.45); }

  .controls { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .controls select, .controls input {
    background: #05080f; color: #cbd5e1; border: 1px solid #1e293b; border-radius: 5px;
    padding: 4px 7px; font-size: 10.5px; font-weight: 600; outline: none;
  }
  .controls select:focus, .controls input:focus { border-color: #38bdf8; }

  .legend {
    display: flex; align-items: center; gap: 12px; font-size: 10px; color: #94a3b8;
    margin-bottom: 7px; flex-wrap: wrap; font-weight: 700;
  }
  .leg-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; vertical-align: middle; }
  .leg-dot-hedge-buy { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 4px; vertical-align: middle; background: #2563eb; border: 2px solid #22c55e; }
  .leg-dot-hedge-sell { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 4px; vertical-align: middle; background: #2563eb; border: 2px solid #ef4444; }
  #viewInfo { cursor: pointer; }
  #viewInfo:hover { text-decoration: underline; }

  .chart-box {
    position: relative; width: 100%; height: 760px; background: #000000;
    border: 1px solid #2b2b2b; border-radius: 6px; overflow: hidden; user-select: none;
  }
  canvas { width: 100%; height: 100%; display: block; cursor: crosshair; }
  canvas.dragging { cursor: grabbing; }
  canvas.ns-resize { cursor: ns-resize; }

  .bottom-grid { display: grid; grid-template-columns: 1.45fr 1fr; gap: 12px; }
  @media (max-width: 1080px) { .bottom-grid { grid-template-columns: 1fr; } }

  .side-head { display: flex; justify-content: space-between; align-items: center; padding-bottom: 6px; margin-bottom: 8px; border-bottom: 1px solid #131c2e; }
  .side-head h3 { font-size: 10.5px; font-weight: 800; letter-spacing: 0.6px; color: #cbd5e1; }
  #ladderList { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 6px; }
  .ladder-row {
    display: grid; grid-template-columns: 1fr auto auto; gap: 8px; align-items: center;
    padding: 6px 9px; border-radius: 5px; font-size: 10.5px;
    background: #060a14; border: 1px solid #131c2e; border-left: 3px solid #334155;
  }
  .ladder-row .dist { font-size: 9.5px; min-width: 48px; text-align: right; color: #64748b; }
  .ladder-row.spot { border-color: #f59e0b; border-left-width: 4px; background: rgba(245,158,11,0.14); color: #fde68a; font-weight: 800; }
  .ladder-row.flip { border-color: #f43f5e; border-left-width: 4px; background: rgba(244,63,94,0.10); font-weight: 700; }
  .ladder-row.poc { border-color: #38bdf8; border-left-width: 4px; background: rgba(56,189,248,0.08); font-weight: 700; }
  .ladder-row.wall-ask { border-left-color: #facc15; }
  .ladder-row.wall-bid { border-left-color: #ff8c00; }
  .ladder-row.va { border-left-color: #a855f7; }
  .ladder-row.vanna { border-left-color: #22d3ee; background: rgba(34,211,238,0.07); }
  .ladder-row.charm { border-left-color: #fb923c; background: rgba(251,146,60,0.07); }

  .of-title { font-size: 10px; font-weight: 800; color: #38bdf8; margin-bottom: 6px; letter-spacing: 0.5px; }
  .of-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 5px; margin-bottom: 8px; }
  @media (max-width: 680px) { .of-grid { grid-template-columns: 1fr 1fr; } }
  .of-mini { background: #060a14; border: 1px solid #131c2e; border-radius: 5px; padding: 5px 7px; }
  .of-mini-lbl { font-size: 9px; color: #64748b; text-transform: uppercase; }
  .of-mini-val { font-size: 11px; font-weight: 700; margin-top: 2px; }

  .tape { max-height: 150px; overflow-y: auto; font-size: 10px; }
  .tape-row {
    display: flex; justify-content: space-between; padding: 3.5px 6px;
    border-radius: 4px; margin-bottom: 2px; background: #060a14; border-left: 2px solid transparent;
  }
  .tape-row.buy { color: #4ade80; border-left-color: #22c55e; }
  .tape-row.sell { color: #f87171; border-left-color: #ef4444; }

  .tooltip {
    position: fixed; pointer-events: none; background: rgba(0, 0, 0, 0.94);
    border: 1px solid #facc15; padding: 8px 10px; border-radius: 4px;
    font-size: 10.5px; color: #f8fafc; display: none; z-index: 999; line-height: 1.5;
    box-shadow: 0 10px 28px rgba(0,0,0,0.88);
  }

  .drawer {
    position: fixed; top: 56px; right: 14px; width: 315px;
    background: #0a101d; border: 1px solid #1e293b; border-radius: 10px;
    padding: 14px; display: none; z-index: 900; box-shadow: 0 14px 36px rgba(0,0,0,0.78);
  }
  .drawer h4 { font-size: 11.5px; color: #fbbf24; display: flex; justify-content: space-between; margin-bottom: 8px; }
  .drawer label { display: block; font-size: 10px; color: #94a3b8; margin-top: 7px; margin-bottom: 2px; }
  .drawer input { width: 100%; background: #05080f; border: 1px solid #1e293b; color: #fff; padding: 6px 8px; border-radius: 5px; font-size: 12px; }
  .btn-row { display: flex; gap: 8px; margin-top: 10px; }
  .btn-buy, .btn-sell { flex: 1; padding: 8px; border: none; border-radius: 6px; font-weight: 800; color: #fff; cursor: pointer; }
  .btn-buy { background: #16a34a; } .btn-sell { background: #dc2626; }
  .btn-snap {
    width: 100%; margin-top: 8px; padding: 8px; border: 1px solid #0ea5e9;
    border-radius: 6px; font-weight: 800; color: #38bdf8; background: rgba(14,165,233,0.14);
    cursor: pointer; font-size: 11px;
  }
  .btn-snap:hover { background: rgba(14,165,233,0.24); }
  #sigStatus { font-size: 11px; margin-top: 7px; color: #cbd5e1; }
</style>
</head>
<body>
  <header>
    <div class="brand">
      <div class="logo">↗</div>
      <div>
        <div class="title">GOLD TERMINAL // INSTITUTIONAL QUANT</div>
        <div class="sub mono">
          <span><span class="dot ws" id="candleDot"></span> <span id="candleText">Connecting MT4...</span></span>
          <span>•</span>
          <span><span class="dot" id="syncDot"></span> <span id="syncText">Connecting OTL...</span></span>
          <span>•</span>
          <span><span class="dot" id="cdDot"></span> <span id="cdText">MT4 CD...</span></span>
          <span>•</span>
          <span id="offsetInfo" style="color:#fbbf24">MT4 Direct</span>
          <span>•</span>
          <span id="clock">BD --:--:-- | MT4 --:--:--</span>
        </div>
      </div>
    </div>
    <div class="hdr-actions">
      <span class="offset-wrap mono" title="Manual price adjustment (0 for raw MT4)">
        MT4 Adj <input type="number" id="manualOffsetInput" step="0.5" value="0" oninput="onManualOffsetChange()" />
      </span>
      <span class="offset-wrap mono" title="Fine-tune Futures-to-Spot (GC - XAUUSD) basis offset">
        Basis Adj <input type="number" id="manualBasisInput" step="0.5" value="0" oninput="onManualBasisChange()" />
      </span>
      <button class="btn active-amber" id="hudToggleBtn" onclick="toggleOpt('hud')">HUD: ON</button>
      <button class="btn active-green" id="pulseToggleBtn" onclick="togglePulse()">Pulse: ON</button>
      <button class="btn active-green" id="otlZoneToggleBtn" onclick="toggleOpt('otlZone')">Zones: ON</button>
      <button class="btn active-cyan" id="profileToggleBtn" onclick="toggleOpt('profile')">VP: ON</button>
      <button class="btn active-cyan" id="cdToggleBtn" onclick="toggleOpt('clusterdelta')">MT4 CD: ON</button>
      <button class="btn active-cyan" id="vwapToggleBtn" onclick="toggleOpt('vwap')">VWAP: ON</button>
      <button class="btn active-purple" id="emaToggleBtn" onclick="toggleOpt('ema')">EMA 9/21: OFF</button>
      <button class="btn active-cyan" id="sma200ToggleBtn" onclick="toggleOpt('sma200')">SMA 200: ON</button>
      <button class="btn active" id="levelsToggleBtn" onclick="toggleOpt('levels')">Levels: ON</button>
      <button class="btn active-amber" id="liqToggleBtn" onclick="toggleOpt('liq')">Liquidity: ON</button>
      <button class="btn active-green" id="otlToggleBtn" onclick="toggleOpt('otl')">Splash: ON</button>
      <button class="btn" onclick="exportCSV()" title="Download loaded OTL flow trades as CSV">CSV ↓</button>
      <button class="btn" onclick="resetToLive()" title="Jump to latest live candle & auto scale">⌖ Live</button>
      <button class="btn" onclick="loadOTL(); loadClusterDelta(); loadSnapshots(); loadContracts(); loadContractProfile(activeContract); loadKlines(true); loadCME(); updateSpotOffset(); loadQuantExtra();">↻</button>
      <button class="btn btn-green" onclick="toggleBot()">@GoldFXZbot</button>
    </div>
  </header>

  <div class="container">
    <div class="contract-bar mono" id="contractBar">
      <span class="contract-label">CONTRACTS:</span>
      <span style="font-size:10px;color:#64748b">Loading active contracts...</span>
    </div>

    <div class="kpis">
      <div class="kpi">
        <div class="kpi-label">Spot Gold (MT4 Live)</div>
        <div class="kpi-val gold mono" id="kpiSpot">$---.--</div>
        <div class="kpi-sub mono" id="kpiRange">Range: loading...</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">CME Futures (GC=F)</div>
        <div class="kpi-val blue mono" id="kpiCme">$---.--</div>
        <div class="kpi-sub mono" id="kpiCmeSub">Gap: loading...</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">OTL Options Flow</div>
        <div class="kpi-val mono" id="kpiFlow">$0</div>
        <div class="sent-bar">
          <div class="sent-bull" id="barBull" style="width:50%"></div>
          <div class="sent-bear" id="barBear" style="width:50%"></div>
        </div>
        <div class="kpi-sub mono" id="kpiFlowSub">Buy $0 · Sell $0 · Hedge $0</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Live Bar Delta / CVD</div>
        <div class="kpi-val mono green" id="kpiDelta">+0.00</div>
        <div class="kpi-sub mono" id="kpiCvdSub">CVD: 0.00 · Vol: 0.00</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Gamma Flip (Spot Eq.)</div>
        <div class="kpi-val gold mono" id="kpiFlipVal">$3,613.50</div>
        <div class="kpi-sub mono" id="kpiFlipDist">IV: -- · D-VWAP: --</div>
      </div>
    </div>

    <div class="gate-bar conflict mono" id="gateBar">
      <span class="gate-badge" id="gateTitle">GATE: WAITING FOR DATA...</span>
      <span class="gate-detail" id="gateDetail">Syncing D-VWAP, NTM (±$45) flow, GEX &amp; 15m/30m momentum...</span>
    </div>

    <div class="plan-row mono">
      <div class="plan-card plan-buy" id="planBuyCard">
        <span class="plan-tag">▲ BUY ZONE (LOCKED)</span>
        <span id="planBuyText">Calculating setup...</span>
      </div>
      <div class="plan-card plan-sell" id="planSellCard">
        <span class="plan-tag">▼ SELL ZONE (LOCKED)</span>
        <span id="planSellText">Calculating setup...</span>
      </div>
    </div>
    <div class="plan-actions mono">
      <span id="activeTradeBadge" style="margin-right:auto;font-size:10.5px;color:#fbbf24;"></span>
      <button class="btn active-green" id="autoTgBtn" onclick="toggleAutoTG()">Auto-TG: ON</button>
      <button class="btn" onclick="lockTradePlan(true)">↻ Re-Lock Entry</button>
      <button class="btn btn-buy" style="padding:4px 10px;font-size:10px;flex:none;" onclick="sendLockedPlanToTG('BUY', false)">Send BUY to TG</button>
      <button class="btn btn-sell" style="padding:4px 10px;font-size:10px;flex:none;" onclick="sendLockedPlanToTG('SELL', false)">Send SELL to TG</button>
    </div>

    <div class="quant-row mono">
      <div class="qcard">
        <div class="qcard-head">
          <span>GEX REGIME &amp; DEALER DELTA</span>
          <span class="qpill" id="gexPill">--</span>
        </div>
        <div class="qline"><span>Total / 0DTE GEX</span><b id="qGexVals">-- / --</b></div>
        <div class="qline"><span>Dealer Δ (All / 0DTE)</span><b id="qDeltaVals">-- / --</b></div>
        <div class="qline"><span>Call / Put Wall (<span id="qWallContract">OG3Z6</span>)</span><b id="qWalls">-- / --</b></div>
      </div>

      <div class="qcard">
        <div class="qcard-head">
          <span>NTM (±$45) FLOW &amp; MOMENTUM</span>
          <span class="qpill" id="ntmPill">--</span>
        </div>
        <div class="qline"><span>NTM Bull vs Bear</span><b id="qNtmSplit">$0 vs $0</b></div>
        <div class="sent-bar" style="margin:3px 0 5px">
          <div class="sent-bull" id="ntmBarBull" style="width:50%"></div>
          <div class="sent-bear" id="ntmBarBear" style="width:50%"></div>
        </div>
        <div class="qline"><span>Mom (15m / 30m / 60m)</span><b id="qMomentum">-- / -- / --</b></div>
        <div class="qline"><span>Option CVD (5m)</span><b id="qOptCvd">$0</b></div>
      </div>

      <div class="qcard">
        <div class="qcard-head">
          <span>TOP STRIKES &amp; EXP. MOVE</span>
          <span class="qpill" id="pcPill">P/C --</span>
        </div>
        <div class="qline"><span>LC / SC Top</span><b id="qTopCalls" style="color:#4ade80">--</b></div>
        <div class="qline"><span>LP / SP Top</span><b id="qTopPuts" style="color:#f87171">--</b></div>
        <div class="qline"><span>1D EM / Max Pain</span><b id="qEmPain" style="color:#fbbf24">--</b></div>
      </div>

      <div class="qcard">
        <div class="qcard-head">
          <span>VOLATILITY &amp; D-VWAP</span>
          <span class="qpill" id="vwapPill">D-VWAP --</span>
        </div>
        <div class="qline"><span>Avg IV / 1D Exp Move</span><b id="qAvgIv" style="color:#c084fc">--</b></div>
        <div class="qline"><span>Realized Vol (15m/1h/1d)</span><b id="qRVol">-- / -- / --</b></div>
        <div class="qline"><span>D-VWAP / Spot Dist</span><b id="qVwapDist">--</b></div>
      </div>
    </div>

    <div class="main-grid">
      <div class="panel">
        <div class="chart-toolbar">
          <div class="tf-group mono" id="tfButtons">
            <button class="tf-btn" data-tf="1m" onclick="setTF('1m')">1M</button>
            <button class="tf-btn active" data-tf="5m" onclick="setTF('5m')">5M</button>
            <button class="tf-btn" data-tf="15m" onclick="setTF('15m')">15M</button>
            <button class="tf-btn" data-tf="30m" onclick="setTF('30m')">30M</button>
            <button class="tf-btn" data-tf="1h" onclick="setTF('1h')">1H</button>
          </div>
          <div class="controls mono">
            <select id="zoneBinSize" onchange="scheduleDraw()" title="OTL Buy/Sell Zone row size">
              <option value="1.5">Zone: $1.5</option>
              <option value="2.5" selected>Zone: $2.5</option>
              <option value="5">Zone: $5.0</option>
            </select>
            <select id="vpScope" onchange="vpCacheKey=''; scheduleDraw();" title="Volume Profile candle range">
              <option value="sessions" selected>VP: Sessions (Asia/LDN/NY)</option>
              <option value="visible">VP: Visible</option>
              <option value="day">VP: BD-Day</option>
            </select>
            <select id="vpType" onchange="vpCacheKey=''; scheduleDraw();" title="Profile mode">
              <option value="volume" selected>Volume Profile</option>
              <option value="delta">Delta Profile</option>
              <option value="askbid">Ask/Bid Profile</option>
            </select>
            <select id="vpPlace" onchange="scheduleDraw()" title="Profile position">
              <option value="center" selected>Place: Chart</option>
              <option value="left">Place: Left</option>
              <option value="right">Place: Right</option>
            </select>
            <select id="vpRows" onchange="vpCacheKey=''; scheduleDraw();" title="Profile row resolution">
              <option value="40">Rows: 40</option>
              <option value="70" selected>Rows: 70</option>
              <option value="110">Rows: 110</option>
            </select>
            <select id="flowFilter" onchange="scheduleDraw()">
              <option value="ALL">ALL SPLASH</option>
              <option value="BUY">BUY (LC)</option>
              <option value="SELL">SELL (LP)</option>
              <option value="HEDGE">HEDGE (SP/SC)</option>
            </select>
            <input type="number" id="minPrem" value="25000" step="25000" style="width:86px" onchange="scheduleDraw()" title="Min OTL Premium $" />
          </div>
        </div>
        <div class="legend mono">
          <span><span class="leg-dot" style="background:#38bdf8"></span><span style="color:#38bdf8">ASIA (06-14)</span></span>
          <span><span class="leg-dot" style="background:#facc15"></span><span style="color:#facc15">LDN (14-19)</span></span>
          <span><span class="leg-dot" style="background:#4ade80"></span><span style="color:#4ade80">NY (19-06)</span></span>
          <span><span class="leg-dot" style="background:#00e5ff"></span><span style="color:#22d3ee">VA (70%)</span></span>
          <span><span class="leg-dot" style="background:#ff1e1e"></span><span style="color:#ff4d4d">POC</span></span>
          <span><span class="leg-dot-hedge-buy"></span><span style="color:#60a5fa">BUY HEDGE (SP)</span></span>
          <span><span class="leg-dot-hedge-sell"></span><span style="color:#60a5fa">SELL HEDGE (SC)</span></span>
          <span><span class="leg-dot" style="background:#00ff66"></span><span style="color:#00ff66">▲ BUY (LC)</span></span>
          <span><span class="leg-dot" style="background:#ff2a2a"></span><span style="color:#ff5252">▼ SELL (LP)</span></span>
          <span style="color:#e2e8f0">--- D-VWAP</span>
          <span style="color:#22d3ee">— SMA200</span>
          <span id="viewInfo" onclick="resetToLive()" title="Middle Wheel Up/Down: Zoom Candles Smaller/Larger | Drag or Shift+Wheel: Pan All History | Double-click: Reset" style="color:#22c55e;margin-left:auto">LIVE</span>
        </div>
        <div class="chart-box">
          <canvas id="chartCanvas"></canvas>
        </div>
      </div>

      <div class="panel bottom-grid">
        <div>
          <div class="side-head">
            <h3>KEY LEVELS LADDER (SPOT EQ.)</h3>
            <span class="mono" style="font-size:9.5px;color:#64748b">SPOT PRICE · DIST</span>
          </div>
          <div id="ladderList" class="mono"></div>
        </div>

        <div class="of-box mono">
          <div class="of-title">LIVE ORDERFLOW &amp; WALLS</div>
          <div class="of-grid">
            <div class="of-mini"><div class="of-mini-lbl">Top Bid Wall (Lower)</div><div class="of-mini-val" style="color:#fdba74" id="statBidWall">--</div></div>
            <div class="of-mini"><div class="of-mini-lbl">Top Ask Wall (Upper)</div><div class="of-mini-val" style="color:#fde047" id="statAskWall">--</div></div>
            <div class="of-mini"><div class="of-mini-lbl">Buy Vol</div><div class="of-mini-val green" id="statBuyVol">0.00</div></div>
            <div class="of-mini"><div class="of-mini-lbl">Sell Vol</div><div class="of-mini-val red" id="statSellVol">0.00</div></div>
          </div>
          <div class="of-title" style="color:#fbbf24">LIVE FEED STATUS (MT4 DIRECT)</div>
          <div class="tape" id="whaleTape">
            <div style="color:#4ade80;font-size:10px;padding:4px">Streaming directly from FP Markets MT4 (/api/mt4-candles)...</div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="tooltip mono" id="tt"></div>

  <div class="drawer" id="botDrawer">
    <h4><span>SEND TO @GoldFXZbot</span><span style="cursor:pointer;color:#94a3b8" onclick="toggleBot()">✕</span></h4>
    <label>Entry Price</label><input id="entry" placeholder="3610 - 3613.5" />
    <label>Stop Loss (SL)</label><input id="sl" placeholder="3620" />
    <label>TP1</label><input id="tp1" placeholder="3600" />
    <label>TP2 (Optional)</label><input id="tp2" placeholder="3585" />
    <label>Note (Optional)</label><input id="note" placeholder="Short Gamma fade setup" />
    <div class="btn-row">
      <button class="btn-buy" onclick="sendSig('BUY')">BUY + CHART</button>
      <button class="btn-sell" onclick="sendSig('SELL')">SELL + CHART</button>
    </div>
    <button class="btn-snap" onclick="sendSig('UPDATE')">📸 SEND CHART SNAPSHOT + DETAILS</button>
    <div id="sigStatus"></div>
  </div>

<script>
  const BD_OFFSET_MS = 6 * 60 * 60 * 1000;
  const MT4_OFFSET_MS = 2 * 60 * 60 * 1000;
  const TF_MS = { '1m': 60000, '5m': 300000, '15m': 900000, '30m': 1800000, '1h': 3600000 };

  const DEFAULT_BAR_STEP = 7.5;
  const MIN_BAR_STEP = 2.5;
  const MAX_BAR_STEP = 34.0;
  let barStep = DEFAULT_BAR_STEP;
  let viewOffset = 0;
  let priceZoom = 1.0, pricePan = 0.0, lastBaseSpan = 20.0;

  const candlesByTF = {
    '1m': new Map(),
    '5m': new Map(),
    '15m': new Map(),
    '30m': new Map(),
    '1h': new Map()
  };

  function formatBDTime(tsMs, withSeconds = false) {
    const d = new Date(tsMs + BD_OFFSET_MS);
    const hh = String(d.getUTCHours()).padStart(2, '0');
    const mm = String(d.getUTCMinutes()).padStart(2, '0');
    if (!withSeconds) return `${hh}:${mm}`;
    return `${hh}:${mm}:${String(d.getUTCSeconds()).padStart(2, '0')}`;
  }

  function formatMT4Time(tsMs, withSeconds = true) {
    const d = new Date(tsMs + MT4_OFFSET_MS);
    const hh = String(d.getUTCHours()).padStart(2, '0');
    const mm = String(d.getUTCMinutes()).padStart(2, '0');
    if (!withSeconds) return `${hh}:${mm}`;
    return `${hh}:${mm}:${String(d.getUTCSeconds()).padStart(2, '0')}`;
  }

  function formatBDDateTime(tsMs) {
    const d = new Date(tsMs + BD_OFFSET_MS);
    return `${d.getUTCFullYear()}-${String(d.getUTCMonth()+1).padStart(2,'0')}-${String(d.getUTCDate()).padStart(2,'0')} ${String(d.getUTCHours()).padStart(2,'0')}:${String(d.getUTCMinutes()).padStart(2,'0')}:${String(d.getUTCSeconds()).padStart(2,'0')} BDT`;
  }

  function getBDDayKey(tsMs) { return new Date(tsMs + BD_OFFSET_MS).toISOString().slice(0, 10); }

  function parseOTLTs(raw) {
    if (raw === null || raw === undefined || raw === '') return NaN;
    let ms = NaN;
    if (typeof raw === 'number' && isFinite(raw)) {
      ms = raw < 1e12 ? raw * 1000 : raw;
    } else {
      const s = String(raw).trim();
      if (!s) return NaN;
      if (/^\d+(\.\d+)?$/.test(s)) {
        const n = Number(s);
        ms = n < 1e12 ? n * 1000 : n;
      } else {
        const hasTZ = /(Z|[+-]\d{2}:?\d{2})$/i.test(s);
        const iso = s.includes('T') ? s : s.replace(' ', 'T');
        ms = Date.parse(hasTZ ? iso : (iso + 'Z'));
        if (isNaN(ms)) ms = Date.parse(iso);
      }
    }
    if (!isNaN(ms)) {
      const refNow = (typeof rawCandles !== 'undefined' && rawCandles.length)
        ? rawCandles[rawCandles.length - 1].time
        : Date.now();
      if (ms > refNow + 10 * 60 * 1000) {
        ms -= BD_OFFSET_MS;
      }
    }
    return ms;
  }

  async function fetchWithTimeout(url, options = {}, timeoutMs = 6000) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), timeoutMs);
    try { return await fetch(url, { ...options, signal: ctrl.signal }); } finally { clearTimeout(timer); }
  }

  function _extractListJS(obj, keys) {
    if (Array.isArray(obj)) return obj;
    if (obj && typeof obj === 'object') for (const k of keys) if (Array.isArray(obj[k])) return obj[k];
    return [];
  }

  let vannaFlipPrice = null, vannaMagnetPrice = 3700.0, charmPinPrice = 3500.0, quantExtraInFlight = false;
  async function loadQuantExtra() {
    if (quantExtraInFlight) return; quantExtraInFlight = true;
    try {
      const r = await fetchWithTimeout('/api/quant-extra', {}, 5000);
      const q = await r.json();
      if (!q || !q.ok) return;
      if (q.vanna_flip !== null && isFinite(Number(q.vanna_flip))) vannaFlipPrice = Number(q.vanna_flip);
      if (q.vanna_magnet !== null && isFinite(Number(q.vanna_magnet))) vannaMagnetPrice = Number(q.vanna_magnet);
      if (q.charm_pin !== null && isFinite(Number(q.charm_pin))) charmPinPrice = Number(q.charm_pin);
      rebuildKeyLevels();
    } catch (e) {} finally { quantExtraInFlight = false; }
  }

  let clusterDeltaObjects = [], cdInFlight = false;
  async function loadClusterDelta() {
    if (cdInFlight) return; cdInFlight = true;
    const dot = document.getElementById('cdDot'), txt = document.getElementById('cdText');
    try {
      const r = await fetchWithTimeout('/api/clusterdelta-live', {}, 4000);
      const d = await r.json();
      if (!d || !d.ok) { if (dot) dot.classList.add('err'); if (txt) txt.textContent = 'MT4 CD Off'; return; }
      clusterDeltaObjects = Array.isArray(d.objects) ? d.objects : [];
      if (dot) dot.classList.remove('err');
      if (txt) txt.textContent = `MT4 CD (${clusterDeltaObjects.length})`;
      scheduleDraw();
    } catch (e) {
      if (dot) dot.classList.add('err'); if (txt) txt.textContent = 'MT4 CD Err';
    } finally { cdInFlight = false; }
  }

  let dynamicFlip = 3613.50;
  // SUB_H & GAP_H set to 0 to completely remove bottom VOLUME x DELTA panel
  const PAD_L = 10, PAD_R = 78, PAD_T = 18, PAD_B = 26, SUB_H = 0, GAP_H = 0;

  let currentTF = '5m', activeContract = 'OG3Z6', activeContractsList = [], latestSnapshot = null;
  let callWallPrice = 3650.0, putWallPrice = 3600.0;
  let liveSpot = null, latestRawPrice = null, cmePrice = null;
  let baseMT4Candles = [], rawCandles = [], mt4SymbolName = 'XAUUSD';
  let priceOffset = 0;
  let manualOffset = parseFloat(localStorage.getItem('gold_mt5_offset') || '0') || 0;
  let manualBasisAdj = parseFloat(localStorage.getItem('gold_basis_adj') || '0') || 0;
  let autoBasisFromOTL = null;
  let rawTrades = [], depthBids = [], depthAsks = [], plottedBubbles = [], plottedCandles = [];
  let isLoadingKlines = false;

  let liveFlowPulse = true;
  const candleFlowPulse = new Map();

  let lockedPlan = { buy: null, sell: null, cw: null, pw: null, basis: null };
  let autoTGEnabled = true, lastAutoSentKey = '', lastAutoSentTs = 0;

  let activeTrade = JSON.parse(localStorage.getItem('gold_active_trade') || 'null');
  function saveActiveTrade() {
    if (activeTrade) localStorage.setItem('gold_active_trade', JSON.stringify(activeTrade));
    else localStorage.removeItem('gold_active_trade');
    renderActiveTradeBadge();
  }
  function renderActiveTradeBadge() {
    const el = document.getElementById('activeTradeBadge');
    if (!el) return;
    if (!activeTrade) { el.textContent = ''; return; }
    el.textContent = `● ACTIVE ${activeTrade.side}: Entry $${activeTrade.entryMid.toFixed(1)} | SL $${activeTrade.sl.toFixed(1)} | TP1 $${activeTrade.tp1.toFixed(1)}${activeTrade.tp1Hit ? ' (BE)' : ''}`;
  }
  function checkActiveTradeUpdates() {
    if (!activeTrade || !liveSpot) return;
    const t = activeTrade, p = liveSpot;
    let updateMsg = null, closeTrade = false;
    if (t.side === 'BUY') {
      if (!t.tp1Hit && p >= t.tp1) {
        t.tp1Hit = true; t.sl = t.entryMid;
        updateMsg = `✅ TP1 HIT (+$${(t.tp1 - t.entryMid).toFixed(1)}) on BUY!\n🔒 SL moved to Breakeven (BE): $${t.entryMid.toFixed(1)}\nNext Target TP2: $${t.tp2.toFixed(1)}`;
        saveActiveTrade();
      } else if (t.tp1Hit && p >= t.tp2) {
        updateMsg = `🎯 TP2 HIT (+$${(t.tp2 - t.entryMid).toFixed(1)}) on BUY! Trade Closed in FULL PROFIT!`;
        closeTrade = true;
      } else if (p <= t.sl) {
        updateMsg = t.tp1Hit ? `🔒 BREAVEN (BE) HIT at $${t.sl.toFixed(1)} on BUY. TP1 already secured.` : `🛑 STOP LOSS (SL) HIT at $${t.sl.toFixed(1)} on BUY.`;
        closeTrade = true;
      }
    } else if (t.side === 'SELL') {
      if (!t.tp1Hit && p <= t.tp1) {
        t.tp1Hit = true; t.sl = t.entryMid;
        updateMsg = `✅ TP1 HIT (+$${(t.entryMid - t.tp1).toFixed(1)}) on SELL!\n🔒 SL moved to Breakeven (BE): $${t.entryMid.toFixed(1)}\nNext Target TP2: $${t.tp2.toFixed(1)}`;
        saveActiveTrade();
      } else if (t.tp1Hit && p <= t.tp2) {
        updateMsg = `🎯 TP2 HIT (+$${(t.entryMid - t.tp2).toFixed(1)}) on SELL! Trade Closed in FULL PROFIT!`;
        closeTrade = true;
      } else if (p >= t.sl) {
        updateMsg = t.tp1Hit ? `🔒 BREAVEN (BE) HIT at $${t.sl.toFixed(1)} on SELL. TP1 already secured.` : `🛑 STOP LOSS (SL) HIT at $${t.sl.toFixed(1)} on SELL.`;
        closeTrade = true;
      }
    }
    if (updateMsg) {
      document.getElementById('note').value = updateMsg;
      sendSig('UPDATE');
      if (closeTrade) { activeTrade = null; saveActiveTrade(); }
    }
  }

  let drawPending = false, kpiTimer = null, pendingKpiPrice = null;
  let lastLadderRender = 0, latestDVWAP = null;
  let offsetInFlight = false, otlInFlight = false, cmeInFlight = false, snapInFlight = false, profInFlight = false, contractsInFlight = false;
  let closedVersion = 1, baseCache = null, vpCacheKey = '';
  let isDragging = false, isScalingPrice = false, dragMoved = false, dragStartX = 0, dragStartY = 0, dragStartOffset = 0, dragStartPricePan = 0, dragStartPriceZoom = 1.0;
  let mouseX = null, mouseY = null;

  const OPTS = { hud: true, otlZone: true, profile: true, clusterdelta: true, vwap: true, ema: false, sma200: true, levels: true, liq: false, otl: true };
  let KEY_LEVELS = [];

  function markCandlesDirty() { closedVersion++; vpCacheKey = ''; }
  function effOffset() { return priceOffset + manualOffset; }

  function aggregateCandles(m1List, tf) {
    if (!Array.isArray(m1List) || !m1List.length) return [];
    const barMs = TF_MS[tf] || 60000;
    if (barMs <= 60000) return m1List.slice();

    const buckets = new Map();
    for (let i = 0; i < m1List.length; i++) {
      const c = m1List[i];
      const bTime = Math.floor(c.time / barMs) * barMs;
      let b = buckets.get(bTime);
      if (!b) {
        b = {
          time: bTime,
          open: c.open,
          high: c.high,
          low: c.low,
          close: c.close,
          vol: c.vol || 0,
          buyVol: c.buyVol || 0
        };
        buckets.set(bTime, b);
      } else {
        if (c.high > b.high) b.high = c.high;
        if (c.low < b.low) b.low = c.low;
        b.close = c.close;
        b.vol += (c.vol || 0);
        b.buyVol += (c.buyVol || 0);
      }
    }
    return Array.from(buckets.values()).sort((a, b) => a.time - b.time);
  }

  function applyTimeframeCandles() {
    const tfMap = candlesByTF[currentTF];
    const nativeList = tfMap && tfMap.size ? Array.from(tfMap.values()).sort((a, b) => a.time - b.time) : [];
    const resampled = baseMT4Candles.length ? aggregateCandles(baseMT4Candles, currentTF) : [];

    if (nativeList.length >= resampled.length && nativeList.length > 0) {
      rawCandles = nativeList;
    } else if (resampled.length > 0) {
      rawCandles = resampled;
    } else {
      return;
    }

    const tfLabel = currentTF.toUpperCase();
    const dot = document.getElementById('candleDot'), txt = document.getElementById('candleText');
    dot.className = 'dot ws';
    txt.textContent = `MT4 ${mt4SymbolName} ${tfLabel} (${rawCandles.length})`;

    latestRawPrice = rawCandles[rawCandles.length - 1].close;
    liveSpot = latestRawPrice + effOffset();
    markCandlesDirty();
    updateOffsetBadge();
    updateAutoBasisFromOTL();
    const hi = Math.max(...rawCandles.map(c => c.high + effOffset()));
    const lo = Math.min(...rawCandles.map(c => c.low + effOffset()));
    document.getElementById('kpiRange').textContent = `MT4 ${tfLabel} Range: $${lo.toFixed(2)} – $${hi.toFixed(2)}`;
    updateKPIPriceDisplay(liveSpot, false);
    updateQuantAnalytics();
    scheduleDraw();
  }

  function getEffectiveBasis() {
    let base = 0;
    if (cmePrice !== null && liveSpot !== null) {
      const cmeGap = cmePrice - liveSpot;
      if (Math.abs(cmeGap) <= 25) base = cmeGap;
    } else if (autoBasisFromOTL !== null && isFinite(autoBasisFromOTL) && Math.abs(autoBasisFromOTL) <= 15) {
      base = autoBasisFromOTL;
    }
    return base + manualBasisAdj;
  }

  function updateAutoBasisFromOTL() {
    if (!liveSpot || !rawTrades.length) return;
    const refClose = rawCandles.length ? rawCandles[rawCandles.length - 1].close + effOffset() : liveSpot;
    const latest = [...rawTrades]
      .filter(t => {
        const fp = getTradeFuturesPrice(t);
        return fp > 0 && Math.abs(fp - refClose) <= 15 && !isNaN(parseOTLTs(t.timestamp));
      })
      .sort((a, b) => parseOTLTs(b.timestamp) - parseOTLTs(a.timestamp))[0];
    if (!latest) {
      autoBasisFromOTL = 0;
      return;
    }
    const diff = getTradeFuturesPrice(latest) - refClose;
    autoBasisFromOTL = Math.max(-15, Math.min(15, diff));
  }

  function futuresToSpot(futPrice) {
    const p = Number(futPrice);
    if (!isFinite(p) || p <= 0) return NaN;
    return p - getEffectiveBasis();
  }

  function findExactCandleIndex(baseList, latest, tsMs, barMs) {
    const totalLen = baseList.length + 1;
    if (!totalLen) return -1;
    const firstT = baseList.length ? baseList[0].time : latest.time;
    const lastT = latest.time;
    if (tsMs < firstT || tsMs > lastT + barMs) return -1;
    if (tsMs >= lastT) return totalLen - 1;

    let lo = 0, hi = baseList.length - 1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      const tMid = baseList[mid].time;
      if (tsMs >= tMid && tsMs < tMid + barMs) return mid;
      if (tsMs < tMid) hi = mid - 1;
      else lo = mid + 1;
    }
    return Math.max(0, Math.min(totalLen - 1, hi));
  }

  function onManualBasisChange() {
    const val = parseFloat(document.getElementById('manualBasisInput').value);
    manualBasisAdj = isNaN(val) ? 0 : val;
    localStorage.setItem('gold_basis_adj', String(manualBasisAdj));
    updateBasis(); rebuildKeyLevels(); scheduleDraw();
  }

  function getTradeFuturesPrice(t) {
    const p = parseFloat(t.underlying_price ?? t.spot_price ?? t.price ?? t.cme_gold_price ?? 0);
    return (isFinite(p) && p > 0) ? p : NaN;
  }

  function toggleAutoTG() {
    autoTGEnabled = !autoTGEnabled;
    const btn = document.getElementById('autoTgBtn');
    btn.textContent = `Auto-TG: ${autoTGEnabled ? 'ON' : 'OFF'}`;
    btn.classList.toggle('active-green', autoTGEnabled);
  }

  function lockTradePlan(force = false) {
    if (!liveSpot || !putWallPrice || !callWallPrice) return;
    const rHalf = v => Math.round(v * 2) / 2;
    const currentBasis = getEffectiveBasis();
    const invalidSell = lockedPlan.sell && lockedPlan.sell.entryLow < liveSpot - 1.0;
    const invalidBuy = lockedPlan.buy && lockedPlan.buy.entryHigh > liveSpot + 1.0;
    const wallChanged = lockedPlan.cw !== callWallPrice || lockedPlan.pw !== putWallPrice || Math.abs((lockedPlan.basis || 0) - currentBasis) > 0.4;
    if (!force && lockedPlan.buy && lockedPlan.sell && !wallChanged && !invalidSell && !invalidBuy) {
      checkAutoTelegramTrigger(); return;
    }
    lockedPlan.cw = callWallPrice; lockedPlan.pw = putWallPrice; lockedPlan.basis = currentBasis;
    const spot = liveSpot, cwSpot = futuresToSpot(callWallPrice), pwSpot = futuresToSpot(putWallPrice);
    const vwap = latestDVWAP || spot, flipSpot = futuresToSpot(dynamicFlip);
    const emMaxSpot = latestSnapshot && latestSnapshot.max_1d ? futuresToSpot(Number(latestSnapshot.max_1d)) : NaN;
    const emMinSpot = latestSnapshot && latestSnapshot.min_1d ? futuresToSpot(Number(latestSnapshot.min_1d)) : NaN;
    const resistances = [cwSpot, vwap, emMaxSpot, flipSpot].filter(p => isFinite(p) && p >= spot + 1.5 && p <= spot + 60).sort((a, b) => a - b);
    const supports = [pwSpot, vwap, emMinSpot, flipSpot].filter(p => isFinite(p) && p <= spot - 1.5 && p >= spot - 60).sort((a, b) => b - a);
    const sellAnchor = resistances.length ? resistances[0] : (spot + 5.5);
    const sellHigh = rHalf(sellAnchor), sellLow = rHalf(Math.max(spot + 0.5, sellHigh - 2.5));
    const sellSL = rHalf(sellHigh + 8.0), sellTP1 = rHalf(supports.length ? Math.min(sellLow - 6.0, supports[0]) : (sellLow - 10.0));
    const sellTP2 = rHalf(Math.min(sellTP1 - 6.0, supports.length > 1 ? supports[1] : (sellTP1 - 12.0)));
    const buyAnchor = supports.length ? supports[0] : (spot - 5.5);
    const buyLow = rHalf(buyAnchor), buyHigh = rHalf(Math.min(spot - 0.5, buyLow + 2.5));
    const buySL = rHalf(buyLow - 8.0), buyTP1 = rHalf(resistances.length ? Math.max(buyHigh + 6.0, resistances[0]) : (buyHigh + 10.0));
    const buyTP2 = rHalf(Math.max(buyTP1 + 6.0, resistances.length > 1 ? resistances[1] : (buyTP1 + 12.0)));
    lockedPlan.buy = { entryLow: buyLow, entryHigh: buyHigh, sl: buySL, tp1: buyTP1, tp2: buyTP2 };
    lockedPlan.sell = { entryLow: sellLow, entryHigh: sellHigh, sl: sellSL, tp1: sellTP1, tp2: sellTP2 };
    renderLockedPlanUI(); checkAutoTelegramTrigger();
  }

  function renderLockedPlanUI() {
    if (!lockedPlan.buy || !lockedPlan.sell) return;
    const b = lockedPlan.buy, s = lockedPlan.sell;
    document.getElementById('planBuyText').innerHTML = `Entry: <b>$${b.entryLow.toFixed(1)}–$${b.entryHigh.toFixed(1)}</b> · SL: <b>$${b.sl.toFixed(1)}</b> · TP1: <b>$${b.tp1.toFixed(1)}</b> · TP2: <b>$${b.tp2.toFixed(1)}</b>`;
    document.getElementById('planSellText').innerHTML = `Entry: <b>$${s.entryLow.toFixed(1)}–$${s.entryHigh.toFixed(1)}</b> · SL: <b>$${s.sl.toFixed(1)}</b> · TP1: <b>$${s.tp1.toFixed(1)}</b> · TP2: <b>$${s.tp2.toFixed(1)}</b>`;
  }

  function updateTradePlanStrip() { lockTradePlan(false); }

  function checkAutoTelegramTrigger() {
    if (!autoTGEnabled || !liveSpot || !lockedPlan.buy || !lockedPlan.sell) return;
    const now = Date.now(); if (now - lastAutoSentTs < 30 * 60 * 1000) return;
    const gateTxt = (document.getElementById('gateTitle')?.textContent || '').toUpperCase();
    const isBullGate = gateTxt.includes('BULLISH ALIGNED'), isBearGate = gateTxt.includes('BEARISH ALIGNED');
    const b = lockedPlan.buy, s = lockedPlan.sell;
    if (isBullGate && liveSpot >= b.entryLow && liveSpot <= b.entryHigh) {
      const key = `BUY_${b.entryLow.toFixed(1)}`;
      if (key !== lastAutoSentKey) { lastAutoSentKey = key; lastAutoSentTs = now; sendLockedPlanToTG('BUY', true); }
    } else if (isBearGate && liveSpot >= s.entryLow && liveSpot <= s.entryHigh) {
      const key = `SELL_${s.entryHigh.toFixed(1)}`;
      if (key !== lastAutoSentKey) { lastAutoSentKey = key; lastAutoSentTs = now; sendLockedPlanToTG('SELL', true); }
    }
  }

  async function sendLockedPlanToTG(side, isAuto = false) {
    if (!lockedPlan.buy || !lockedPlan.sell) lockTradePlan(true);
    const p = side === 'BUY' ? lockedPlan.buy : lockedPlan.sell; if (!p) return;
    document.getElementById('entry').value = `${p.entryLow.toFixed(1)} - ${p.entryHigh.toFixed(1)}`;
    document.getElementById('sl').value = p.sl.toFixed(1);
    document.getElementById('tp1').value = p.tp1.toFixed(1);
    document.getElementById('tp2').value = p.tp2.toFixed(1);
    document.getElementById('note').value = isAuto ? `Auto-Triggered inside locked ${side} zone (${activeContract})` : `Locked ${side} setup (${activeContract})`;
    await sendSig(side);
    activeTrade = { side, entryLow: p.entryLow, entryHigh: p.entryHigh, entryMid: (p.entryLow + p.entryHigh) / 2, sl: p.sl, tp1: p.tp1, tp2: p.tp2, tp1Hit: false };
    saveActiveTrade();
  }

  function togglePulse() {
    liveFlowPulse = !liveFlowPulse;
    const btn = document.getElementById('pulseToggleBtn');
    btn.textContent = `Pulse: ${liveFlowPulse ? 'ON' : 'OFF'}`;
    btn.classList.toggle('active-green', liveFlowPulse);
    scheduleDraw();
  }

  function rebuildKeyLevels() {
    const s = latestSnapshot, spotP = liveSpot || (s ? futuresToSpot(Number(s.atm_price)) : 3600);
    const levels = [
      { label: `Call Wall (${activeContract})`, short: 'CW', price: futuresToSpot(callWallPrice), futPrice: callWallPrice, cls: 'wall-ask', color: '#facc15', dash: [6, 4] },
      { label: `Put Wall (${activeContract})`, short: 'PW', price: futuresToSpot(putWallPrice), futPrice: putWallPrice, cls: 'wall-bid', color: '#ff8c00', dash: [6, 4] },
      { label: 'Gamma Flip', short: 'FLIP', price: futuresToSpot(dynamicFlip), futPrice: dynamicFlip, cls: 'flip', color: '#f43f5e', dash: [] },
      { label: 'Spot Gold', short: 'SPOT', price: spotP, cls: 'spot', color: '#facc15', dash: [3, 3], isSpot: true }
    ];
    if (vannaFlipPrice !== null) levels.push({ label: 'Vanna Flip', short: 'V-FLIP', price: futuresToSpot(vannaFlipPrice), futPrice: vannaFlipPrice, cls: 'vanna', color: '#22d3ee', dash: [6, 3] });
    if (vannaMagnetPrice !== null) levels.push({ label: 'Vanna Magnet', short: 'V-MAG', price: futuresToSpot(vannaMagnetPrice), futPrice: vannaMagnetPrice, cls: 'vanna', color: '#06b6d4', dash: [3, 3] });
    if (charmPinPrice !== null) levels.push({ label: 'Charm Pin', short: 'C-PIN', price: futuresToSpot(charmPinPrice), futPrice: charmPinPrice, cls: 'charm', color: '#fb923c', dash: [5, 3] });
    if (s) {
      if (s.above_poc) levels.push({ label: 'Above POC', short: 'A-POC', price: futuresToSpot(Number(s.above_poc)), futPrice: Number(s.above_poc), cls: 'va', color: '#a855f7', dash: [5, 4] });
      if (s.under_poc) levels.push({ label: 'Under POC', short: 'U-POC', price: futuresToSpot(Number(s.under_poc)), futPrice: Number(s.under_poc), cls: 'va', color: '#a855f7', dash: [5, 4] });
      if (s.max_1d) levels.push({ label: '1D EM Max', short: 'EM MAX', price: futuresToSpot(Number(s.max_1d)), futPrice: Number(s.max_1d), cls: '', color: '#94a3b8', dash: [3, 4] });
      if (s.min_1d) levels.push({ label: '1D EM Min', short: 'EM MIN', price: futuresToSpot(Number(s.min_1d)), futPrice: Number(s.min_1d), cls: '', color: '#94a3b8', dash: [3, 4] });
      if (s.poc) levels.push({ label: 'Max Pain / POC', short: 'POC', price: futuresToSpot(Number(s.poc)), futPrice: Number(s.poc), cls: 'poc', color: '#38bdf8', dash: [6, 3] });
    }
    KEY_LEVELS = levels;
    renderLadder(); updateTradePlanStrip(); scheduleDraw();
  }

  function onManualOffsetChange() {
    const val = parseFloat(document.getElementById('manualOffsetInput').value);
    manualOffset = isNaN(val) ? 0 : val;
    localStorage.setItem('gold_mt5_offset', String(manualOffset));
    if (latestRawPrice !== null) { liveSpot = latestRawPrice + effOffset(); updateKPIPriceDisplay(liveSpot, true); }
    else if (rawCandles.length) { latestRawPrice = rawCandles[rawCandles.length - 1].close; liveSpot = latestRawPrice + effOffset(); updateKPIPriceDisplay(liveSpot, true); }
    markCandlesDirty(); updateOffsetBadge(); updateAutoBasisFromOTL(); rebuildKeyLevels(); updateQuantAnalytics(); scheduleDraw();
  }

  function updateOffsetBadge() {
    const mStr = manualOffset !== 0 ? ` (Adj ${manualOffset >= 0 ? '+' : ''}${manualOffset.toFixed(1)})` : '';
    document.getElementById('offsetInfo').textContent = `MT4 Direct${mStr}`;
  }

  function syncToggleUI() {
    const map = {
      hud:          { id: 'hudToggleBtn', label: 'HUD', cls: 'active-amber' },
      otlZone:      { id: 'otlZoneToggleBtn', label: 'Zones', cls: 'active-green' },
      profile:      { id: 'profileToggleBtn', label: 'VP', cls: 'active-cyan' },
      clusterdelta: { id: 'cdToggleBtn', label: 'MT4 CD', cls: 'active-cyan' },
      vwap:         { id: 'vwapToggleBtn', label: 'VWAP', cls: 'active-cyan' },
      ema:          { id: 'emaToggleBtn', label: 'EMA 9/21', cls: 'active-purple' },
      sma200:       { id: 'sma200ToggleBtn', label: 'SMA 200', cls: 'active-cyan' },
      levels:       { id: 'levelsToggleBtn', label: 'Levels', cls: 'active' },
      liq:          { id: 'liqToggleBtn', label: 'Liquidity', cls: 'active-amber' },
      otl:          { id: 'otlToggleBtn', label: 'Splash', cls: 'active-green' }
    };
    Object.keys(map).forEach(k => {
      const m = map[k], el = document.getElementById(m.id); if (!el) return;
      el.textContent = `${m.label}: ${OPTS[k] ? 'ON' : 'OFF'}`;
      el.classList.toggle(m.cls, OPTS[k]);
    });
  }

  function scheduleDraw() { if (drawPending) return; drawPending = true; requestAnimationFrame(() => { drawPending = false; draw(); }); }
  function scheduleKpiUpdate(price) {
    pendingKpiPrice = price; if (kpiTimer !== null) return;
    kpiTimer = setTimeout(() => { kpiTimer = null; if (pendingKpiPrice !== null) { updateKPIPriceDisplay(pendingKpiPrice, false); pendingKpiPrice = null; } }, 100);
  }

  function setTF(tf) {
    currentTF = tf;
    document.querySelectorAll('.tf-btn').forEach(b => b.classList.toggle('active', b.dataset.tf === tf));
    viewOffset = 0;
    priceZoom = 1.0;
    pricePan = 0.0;
    applyTimeframeCandles();
    loadKlines(true);
  }
  function resetPriceScale() { priceZoom = 1.0; pricePan = 0.0; scheduleDraw(); }
  function resetToLive() { viewOffset = 0; barStep = DEFAULT_BAR_STEP; priceZoom = 1.0; pricePan = 0.0; vpCacheKey = ''; scheduleDraw(); }
  function toggleOpt(key) { OPTS[key] = !OPTS[key]; syncToggleUI(); scheduleDraw(); }

  function renderLadder() {
    const spotObj = KEY_LEVELS.find(k => k.isSpot); if (spotObj && liveSpot) spotObj.price = liveSpot;
    const sorted = [...KEY_LEVELS].sort((a, b) => b.price - a.price);
    document.getElementById('ladderList').innerHTML = sorted.map(k => {
      let distHtml = '<span class="dist">—</span>';
      if (!k.isSpot && liveSpot) { const d = k.price - liveSpot; distHtml = `<span class="dist" style="color:${d>=0?'#4ade80':'#f87171'}">${d>=0?'+':''}${d.toFixed(1)}</span>`; }
      else if (k.isSpot) distHtml = `<span class="dist" style="color:#fbbf24">LIVE</span>`;
      const titleAttr = k.futPrice ? `title="GC Futures: $${k.futPrice.toFixed(2)}"` : '';
      return `<div class="ladder-row ${k.cls}" ${titleAttr}><span>${k.label}</span><span>$${k.price.toFixed(2)}</span>${distHtml}</div>`;
    }).join('');
  }

  function classify(t) {
    const isCall = (t.instrument_class || '').toUpperCase() === 'C';
    const isLong = (t.side || '').toUpperCase() === 'LONG';
    if (isLong && isCall)  return { group: 'BUY',   label: 'BUY',        code: 'LC', ring: '#22c55e', core: null,      col: '#22c55e', textCol: '#4ade80', dir: 1,  isHedge: false };
    if (isLong && !isCall) return { group: 'SELL',  label: 'SELL',       code: 'LP', ring: '#ef4444', core: null,      col: '#ef4444', textCol: '#f87171', dir: -1, isHedge: false };
    if (!isLong && !isCall)return { group: 'HEDGE', label: 'BUY HEDGE',  code: 'SP', ring: '#22c55e', core: '#2563eb', col: '#22c55e', textCol: '#60a5fa', dir: 1,  isHedge: true };
    return                        { group: 'HEDGE', label: 'SELL HEDGE', code: 'SC', ring: '#ef4444', core: '#2563eb', col: '#ef4444', textCol: '#60a5fa', dir: -1, isHedge: true };
  }

  function fmtP(v) {
    const abs = Math.abs(v);
    if (abs >= 1e9) return (v < 0 ? '-$' : '$') + (abs / 1e9).toFixed(2) + 'B';
    if (abs >= 1e6) return (v < 0 ? '-$' : '$') + (abs / 1e6).toFixed(2) + 'M';
    if (abs >= 1e3) return (v < 0 ? '-$' : '$') + Math.round(abs / 1e3) + 'k';
    return (v < 0 ? '-$' : '$') + Math.round(abs);
  }
  function fmtCompactK(v) {
    const abs = Math.abs(v);
    if (abs >= 1e6) return (abs / 1e6).toFixed(1) + 'M';
    if (abs >= 1e3) return Math.round(abs / 1e3) + 'K';
    return Math.round(abs) + '';
  }
  function fmtSignedCompactK(v) { return Math.abs(v) < 1000 ? '0' : ((v > 0 ? '+' : '-') + fmtCompactK(v)); }
  function fmtSignedP(v) { return (v >= 0 ? '+' : '') + fmtP(v); }
  function toggleBot() { const d = document.getElementById('botDrawer'); d.style.display = d.style.display === 'block' ? 'none' : 'block'; }
  function tickClock() { const now = Date.now(); document.getElementById('clock').textContent = `BD ${formatBDTime(now, true)} | MT4 ${formatMT4Time(now, true)}`; }

  function updateBasis() {
    if (liveSpot !== null) {
      const eff = getEffectiveBasis();
      const src = (cmePrice !== null && Math.abs(cmePrice - liveSpot) <= 25) ? 'LIVE CME' : 'AUTO';
      const adjTxt = manualBasisAdj !== 0 ? ` (Adj ${manualBasisAdj >= 0 ? '+' : ''}${manualBasisAdj.toFixed(1)})` : '';
      document.getElementById('kpiCmeSub').textContent = `${src} Basis: ${eff >= 0 ? '+' : ''}$${eff.toFixed(2)}${adjTxt}`;
    }
  }

  function updateKPIPriceDisplay(syncedPrice, forceLadder = false) {
    if (syncedPrice === null || isNaN(syncedPrice)) return;
    document.getElementById('kpiSpot').textContent = '$' + syncedPrice.toFixed(2);
    const ivTxt = latestSnapshot && latestSnapshot.avg_iv ? `${(Number(latestSnapshot.avg_iv) * 100).toFixed(1)}%` : '--';
    const vwapTxt = latestDVWAP ? `$${latestDVWAP.toFixed(1)}` : '--';
    document.getElementById('kpiFlipVal').textContent = `$${futuresToSpot(dynamicFlip).toFixed(2)}`;
    document.getElementById('kpiFlipDist').textContent = `IV: ${ivTxt} · D-VWAP: ${vwapTxt}`;
    const spotObj = KEY_LEVELS.find(k => k.isSpot); if (spotObj) spotObj.price = syncedPrice;
    updateBasis(); checkActiveTradeUpdates(); checkAutoTelegramTrigger();
    const now = Date.now(); if (forceLadder || now - lastLadderRender > 220) { lastLadderRender = now; renderLadder(); updateTradePlanStrip(); }
  }

  async function loadContracts() {
    if (contractsInFlight) return; contractsInFlight = true;
    const bar = document.getElementById('contractBar');
    try {
      const r = await fetchWithTimeout('/api/otl-contracts', {}, 8000), res = await r.json();
      if (!res.ok) { if (!activeContractsList.length) bar.innerHTML = `<span class="contract-label">CONTRACTS:</span><button class="ctab active" onclick="selectContract('${activeContract}')">${activeContract}</button>`; return; }
      const rawList = _extractListJS(res.data, ['contracts', 'active_contracts', 'data', 'results', 'items']);
      const normalized = rawList.map(c => typeof c === 'string' ? { symbol: c.replace(/[^a-zA-Z0-9_-]/g, ''), dte: '--', type: 'OPT', trades: 0, total_premium: 0 } : (c && typeof c === 'object' ? { symbol: String(c.symbol || c.contract || c.code || '').replace(/[^a-zA-Z0-9_-]/g, ''), dte: c.dte ?? '--', type: c.type || 'OPT', trades: c.trades ?? 0, total_premium: Number(c.total_premium || 0) } : null)).filter(x => x && x.symbol);
      if (!normalized.length) return;
      activeContractsList = normalized;
      if (!activeContractsList.find(c => c.symbol === activeContract)) { activeContract = activeContractsList[0].symbol; document.getElementById('qWallContract').textContent = activeContract; }
      renderContractBar(); loadContractProfile(activeContract);
    } catch (e) {} finally { contractsInFlight = false; }
  }

  function renderContractBar() {
    const bar = document.getElementById('contractBar');
    const btns = activeContractsList.map(c => `<button class="ctab ${c.symbol === activeContract ? 'active' : ''}" onclick="selectContract('${c.symbol}')">${c.symbol} (${c.dte}D)</button>`).join('');
    const cur = activeContractsList.find(c => c.symbol === activeContract);
    bar.innerHTML = `<span class="contract-label">CONTRACTS:</span>${btns}${cur ? `<span class="ctab-meta">${String(cur.type).toUpperCase()} · ${cur.trades} trades · ${fmtP(cur.total_premium)}</span>` : ''}`;
  }
  function selectContract(sym) { activeContract = sym; document.getElementById('qWallContract').textContent = sym; renderContractBar(); loadContractProfile(sym); }

  async function loadContractProfile(sym) {
    if (profInFlight) return; profInFlight = true;
    try {
      const r = await fetchWithTimeout(`/api/otl-profile/${encodeURIComponent(sym)}`, {}, 10000), res = await r.json();
      if (!res.ok || !res.data || !Array.isArray(res.data.strikes)) return;
      const d = res.data; let maxCall = -1, maxPut = -1, cw = callWallPrice, pw = putWallPrice;
      const ref = latestSnapshot ? Number(latestSnapshot.atm_price) : (cmePrice || liveSpot || 3600);
      for (let i = 0; i < d.strikes.length; i++) {
        const strike = Number(d.strikes[i]); if (isNaN(strike) || strike >= 8000 || strike < ref - 1500) continue;
        const cVal = Number(d.call?.[i] || 0), pVal = Number(d.put?.[i] || 0);
        if (cVal > maxCall) { maxCall = cVal; cw = strike; } if (pVal > maxPut) { maxPut = pVal; pw = strike; }
      }
      callWallPrice = cw; putWallPrice = pw;
      document.getElementById('qWalls').textContent = `CW $${futuresToSpot(cw).toFixed(0)} / PW $${futuresToSpot(pw).toFixed(0)}`;
      rebuildKeyLevels();
    } catch (e) {} finally { profInFlight = false; }
  }

  async function loadSnapshots() {
    if (snapInFlight) return; snapInFlight = true;
    try {
      const r = await fetchWithTimeout('/api/otl-snapshots?hours=1&limit=1', {}, 9000), res = await r.json();
      const sList = _extractListJS(res?.data, ['snapshots', 'data', 'items', 'results']);
      const s = sList[0] || (res?.data && res.data.atm_price ? res.data : null);
      if (!res.ok || !s) return;
      latestSnapshot = s;
      const sumValidMap = obj => !obj || typeof obj !== 'object' ? 0 : Object.entries(obj).reduce((acc, [k, v]) => (isNaN(Number(k)) || Number(k) >= 8000) ? acc : acc + (Number(v) || 0), 0);
      const totalGex = sumValidMap(s.gex_data), gex0 = sumValidMap(s.gex_0dte), netDelta = sumValidMap(s.net_delta_data), delta0 = sumValidMap(s.net_delta_0dte);
      if (s.gex_data && s.atm_price) {
        const atm = Number(s.atm_price), entries = Object.entries(s.gex_data).map(([k, v]) => [Number(k), Number(v)]).filter(([k]) => !isNaN(k) && k < 8000 && k > 2500).sort((a, b) => a[0] - b[0]);
        let bestFlip = null, bestDist = Infinity;
        for (let i = 1; i < entries.length; i++) {
          const [p1, g1] = entries[i - 1], [p2, g2] = entries[i];
          if ((g1 < 0 && g2 > 0) || (g1 > 0 && g2 < 0)) {
            const flipP = p1 + (p2 - p1) * (Math.abs(g1) / (Math.abs(g1) + Math.abs(g2)));
            if (Math.abs(flipP - atm) < bestDist) { bestDist = Math.abs(flipP - atm); bestFlip = flipP; }
          }
        }
        if (bestFlip !== null) dynamicFlip = bestFlip;
      }
      const gp = document.getElementById('gexPill'); gp.textContent = totalGex >= 0 ? 'LONG GAMMA' : 'SHORT GAMMA'; gp.className = 'qpill ' + (totalGex >= 0 ? 'bull' : 'bear');
      document.getElementById('qGexVals').textContent = `${totalGex.toFixed(0)} / ${gex0.toFixed(0)}`;
      document.getElementById('qDeltaVals').textContent = `${netDelta >= 0 ? '+' : ''}${netDelta.toFixed(1)} / ${delta0 >= 0 ? '+' : ''}${delta0.toFixed(1)}`;
      document.getElementById('qAvgIv').textContent = `${(Number(s.avg_iv || 0) * 100).toFixed(2)}% / ±$${Number(s.exp_move || 0).toFixed(2)}`;
      document.getElementById('qEmPain').textContent = `$${futuresToSpot(Number(s.min_1d || 0)).toFixed(0)}–$${futuresToSpot(Number(s.max_1d || 0)).toFixed(0)} / $${futuresToSpot(Number(s.max_pain || 0)).toFixed(0)}`;
      rebuildKeyLevels(); updateQuantAnalytics();
    } catch (e) {} finally { snapInFlight = false; }
  }

  function exportCSV() {
    if (!rawTrades.length) { alert('Kono OTL trade load hoyni ekhono.'); return; }
    const cols = ['timestamp', 'symbol', 'instrument_class', 'side', 'code', 'strike', 'size', 'premium', 'futures_price', 'spot_eq_price'], lines = [cols.join(',')];
    rawTrades.forEach(t => {
      const c = classify(t), fp = getTradeFuturesPrice(t), sp = isNaN(fp) ? '' : futuresToSpot(fp).toFixed(2);
      lines.push([`"${(t.timestamp||'').toString().replace(/"/g,'""')}"`, `"${(t.symbol||'GC').replace(/"/g,'""')}"`, `"${(t.instrument_class||'').replace(/"/g,'""')}"`, `"${(t.side||'').replace(/"/g,'""')}"`, c.code, t.strike??'', t.size??'', t.premium??'', fp||'', sp].join(','));
    });
    const blob = new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8;' }), url = URL.createObjectURL(blob), a = document.createElement('a');
    a.href = url; a.download = `gold_otl_flow_${new Date().toISOString().slice(0,16).replace(/[:T]/g,'-')}.csv`;
    document.body.appendChild(a); a.click(); document.body.removeChild(a); URL.revokeObjectURL(url);
  }

  function calcDVWAPSeries(candles) {
    let curDay = '', cumPV = 0, cumV = 0;
    return candles.map(c => {
      const day = getBDDayKey(c.time); if (day !== curDay) { curDay = day; cumPV = 0; cumV = 0; }
      const v = Math.max(c.vol || 0, 0); cumPV += ((c.high + c.low + c.close) / 3) * v; cumV += v;
      return cumV > 0 ? cumPV / cumV : c.close;
    });
  }

  function calcRealizedVol(candles, windowBars, barMinutes) {
    if (candles.length < windowBars + 2) return null;
    const slice = candles.slice(-windowBars - 1), rets = [];
    for (let i = 1; i < slice.length; i++) if (slice[i-1].close > 0 && slice[i].close > 0) rets.push(Math.log(slice[i].close / slice[i-1].close));
    if (rets.length < 3) return null;
    const mean = rets.reduce((a, b) => a + b, 0) / rets.length;
    const variance = rets.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / (rets.length - 1);
    return Math.sqrt(variance * ((365 * 24 * 60) / barMinutes)) * 100;
  }

  function updateQuantAnalytics() {
    const tfMinMap = { '1m': 1, '5m': 5, '15m': 15, '30m': 30, '1h': 60 }, barMin = tfMinMap[currentTF] || 1, eo = effOffset();
    let vwapPos = 'NEUTRAL';
    if (rawCandles.length > 5) {
      const adj = rawCandles.map(c => ({ time: c.time, high: c.high + eo, low: c.low + eo, close: c.close + eo, vol: c.vol || 0 }));
      latestDVWAP = calcDVWAPSeries(adj)[adj.length - 1];
      const spotNow = liveSpot ?? adj[adj.length - 1].close, dist = spotNow - latestDVWAP; vwapPos = dist >= 0 ? 'ABOVE' : 'BELOW';
      const dEl = document.getElementById('qVwapDist'); dEl.textContent = `$${latestDVWAP.toFixed(1)} (${dist >= 0 ? '+' : ''}${dist.toFixed(1)})`; dEl.style.color = dist >= 0 ? '#4ade80' : '#f87171';
      const vp = document.getElementById('vwapPill'); vp.textContent = dist >= 0 ? 'ABOVE VWAP' : 'BELOW VWAP'; vp.className = 'qpill ' + (dist >= 0 ? 'bull' : 'bear');
      const fRV = v => (v !== null && isFinite(v)) ? `${v.toFixed(1)}%` : '--';
      document.getElementById('qRVol').textContent = `${fRV(calcRealizedVol(adj, Math.max(4, Math.round(15/barMin)), barMin))} / ${fRV(calcRealizedVol(adj, Math.max(4, Math.round(60/barMin)), barMin))} / ${fRV(calcRealizedVol(adj, Math.min(adj.length-2, Math.max(10, Math.round(1440/barMin))), barMin))}`;
    }
    let ntmBias = 'NEUTRAL', mom15 = 0, mom30 = 0, mom60 = 0, optCvd5 = 0;
    if (rawTrades.length) {
      const refPrice = cmePrice || (latestSnapshot ? Number(latestSnapshot.atm_price) : (liveSpot || 3600)), nowMs = Date.now();
      let ntmBull = 0, ntmBear = 0, callPrem = 0, putPrem = 0;
      const byCode = { LC: {}, SC: {}, LP: {}, SP: {} };
      rawTrades.forEach(t => {
        const prem = Number(t.premium) || 0, lots = Number(t.size) || 0, strike = parseFloat(t.strike || 0), cls = classify(t);
        const ts = parseOTLTs(t.timestamp), ageMin = isNaN(ts) ? 9999 : (nowMs - ts) / 60000;
        if (cls.code === 'LC' || cls.code === 'SC') callPrem += prem; else putPrem += prem;
        if (strike > 0 && strike < 8000) { if (!byCode[cls.code][strike]) byCode[cls.code][strike] = { prem: 0, lots: 0 }; byCode[cls.code][strike].prem += prem; byCode[cls.code][strike].lots += lots; }
        if (strike > 0 ? Math.abs(strike - refPrice) <= 45 : true) { if (cls.dir > 0) ntmBull += prem; else ntmBear += prem; }
        if (ageMin <= 5) optCvd5 += cls.dir * prem;
        if (ageMin <= 15) mom15 += cls.dir * prem;
        if (ageMin <= 30) mom30 += cls.dir * prem;
        if (ageMin <= 60) mom60 += cls.dir * prem;
      });
      const ntmTotal = ntmBull + ntmBear, bullPct = ntmTotal > 0 ? Math.round((ntmBull / ntmTotal) * 100) : 50;
      document.getElementById('qNtmSplit').textContent = `${fmtP(ntmBull)} (${bullPct}%) vs ${fmtP(ntmBear)} (${100-bullPct}%)`;
      document.getElementById('ntmBarBull').style.width = `${bullPct}%`; document.getElementById('ntmBarBear').style.width = `${100-bullPct}%`;
      if (ntmBull > ntmBear * 1.1) ntmBias = 'BULL'; else if (ntmBear > ntmBull * 1.1) ntmBias = 'BEAR';
      const np = document.getElementById('ntmPill'); np.textContent = ntmBias; np.className = 'qpill ' + (ntmBias==='BULL'?'bull':(ntmBias==='BEAR'?'bear':''));
      document.getElementById('qMomentum').textContent = `${fmtSignedP(mom15)} / ${fmtSignedP(mom30)} / ${fmtSignedP(mom60)}`;
      const ocEl = document.getElementById('qOptCvd'); ocEl.textContent = fmtSignedP(optCvd5); ocEl.style.color = optCvd5 >= 0 ? '#4ade80' : '#f87171';
      const pcRatio = callPrem > 0 ? (putPrem / callPrem) : 0;
      const pcEl = document.getElementById('pcPill'); pcEl.textContent = `P/C ${pcRatio.toFixed(2)}`; pcEl.className = 'qpill ' + (pcRatio>1.2?'bear':(pcRatio<0.8?'bull':''));
      const topOf = obj => { const ent = Object.entries(obj).sort((a,b)=>b[1].prem-a[1].prem)[0]; return ent ? `$${Number(ent[0]).toFixed(0)} (${fmtP(ent[1].prem)}${ent[1].lots>0?` | ${Math.round(ent[1].lots)}L`:''})` : '--'; };
      document.getElementById('qTopCalls').textContent = `${topOf(byCode.LC)} | ${topOf(byCode.SC)}`;
      document.getElementById('qTopPuts').textContent = `${topOf(byCode.LP)} | ${topOf(byCode.SP)}`;
    }
    const gexTxt = document.getElementById('gexPill').textContent, isShortGamma = gexTxt === 'SHORT GAMMA';
    const cwTxt = `$${futuresToSpot(callWallPrice).toFixed(0)}`, pwTxt = `$${futuresToSpot(putWallPrice).toFixed(0)}`;
    const planTxt = isShortGamma ? `Plan: Short Gamma — Fade CW ${cwTxt} | Buy dips PW ${pwTxt}` : (gexTxt === 'LONG GAMMA' ? `Plan: Long Gamma — Buy PW ${pwTxt} | Fade CW ${cwTxt}` : '');
    const gateBar = document.getElementById('gateBar'), gateTitle = document.getElementById('gateTitle'), gateDetail = document.getElementById('gateDetail');
    const momDir = (mom15 >= 0 && mom30 >= 0) ? 'BULL' : ((mom15 < 0 && mom30 < 0) ? 'BEAR' : 'MIXED');
    if (!rawTrades.length || vwapPos === 'NEUTRAL') { gateBar.className = 'gate-bar conflict mono'; gateTitle.textContent = 'GATE: WAITING FOR DATA'; gateDetail.textContent = 'Waiting for live D-VWAP & OTL flow ticks...'; }
    else if (vwapPos === 'ABOVE' && ntmBias === 'BULL' && momDir === 'BULL') { gateBar.className = 'gate-bar bull mono'; gateTitle.textContent = 'GATE: BULLISH ALIGNED (BUY BIAS)'; gateDetail.textContent = `Spot ABOVE D-VWAP + NTM BULL · ${planTxt}`; }
    else if (vwapPos === 'BELOW' && ntmBias === 'BEAR' && momDir === 'BEAR') { gateBar.className = 'gate-bar bear mono'; gateTitle.textContent = 'GATE: BEARISH ALIGNED (SELL BIAS)'; gateDetail.textContent = `Spot BELOW D-VWAP + NTM BEAR · ${planTxt}`; }
    else { gateBar.className = 'gate-bar conflict mono'; gateTitle.textContent = 'GATE: NO ENTRY (CONFLICT)'; gateDetail.textContent = `Spot ${vwapPos} D-VWAP · Mom ${momDir} · NTM ${ntmBias}${planTxt ? ' · ' + planTxt : ''}`; }
    updateTradePlanStrip();
  }

  async function loadKlines(forceTF = false) {
    if (isLoadingKlines && !forceTF) return;
    isLoadingKlines = true;
    const reqTF = currentTF;
    const dot = document.getElementById('candleDot'), txt = document.getElementById('candleText');
    try {
      const url = `/api/mt4-candles?tf=${encodeURIComponent(reqTF)}&limit=5000&count=5000&all=1`;
      const r = await fetchWithTimeout(url, { cache: 'no-store' }, 6000);
      const d = await r.json();
      if (!d || !d.ok || !Array.isArray(d.candles) || !d.candles.length) {
        dot.className = 'dot err';
        txt.textContent = 'Waiting MT4 Candles...';
        return;
      }

      const incoming = d.candles.map(c => ({
        time: Number(c.time),
        open: parseFloat(c.open),
        high: parseFloat(c.high),
        low: parseFloat(c.low),
        close: parseFloat(c.close),
        vol: parseFloat(c.vol) || 0,
        buyVol: parseFloat(c.buyVol) || 0
      })).filter(c => c.time > 0 && isFinite(c.close));

      if (!incoming.length) return;

      let isNativeTF = true;
      if (reqTF !== '1m' && incoming.length >= 2) {
        const diffMs = Math.abs(incoming[1].time - incoming[0].time);
        const expectedMs = TF_MS[reqTF] || 60000;
        if (diffMs < expectedMs * 0.8) {
          isNativeTF = false;
        }
      }

      if (isNativeTF) {
        if (!candlesByTF[reqTF]) candlesByTF[reqTF] = new Map();
        const tfMap = candlesByTF[reqTF];
        incoming.forEach(c => tfMap.set(c.time, c));
        if (reqTF === '1m') {
          baseMT4Candles = Array.from(tfMap.values()).sort((a, b) => a.time - b.time);
        }
      } else {
        incoming.forEach(c => candlesByTF['1m'].set(c.time, c));
        baseMT4Candles = Array.from(candlesByTF['1m'].values()).sort((a, b) => a.time - b.time);
      }

      mt4SymbolName = d.symbol || 'XAUUSD';
      if (reqTF === currentTF) {
        applyTimeframeCandles();
      }
    } catch (e) {
      dot.className = 'dot err';
      txt.textContent = 'MT4 Feed Error';
    } finally {
      isLoadingKlines = false;
    }
  }

  async function updateSpotOffset() {
    if (offsetInFlight) return; offsetInFlight = true;
    try {
      if (rawCandles.length) {
        latestRawPrice = rawCandles[rawCandles.length - 1].close;
        liveSpot = latestRawPrice + effOffset();
        updateOffsetBadge();
        updateAutoBasisFromOTL();
        rebuildKeyLevels();
        updateKPIPriceDisplay(liveSpot, false);
      }
    } finally { offsetInFlight = false; }
  }

  async function loadCME() {
    if (cmeInFlight) return; cmeInFlight = true;
    try {
      const r = await fetchWithTimeout('/api/cme-gold', {}, 8000), d = await r.json();
      if (d.ok && d.price) { cmePrice = Number(d.price); document.getElementById('kpiCme').textContent = '$' + cmePrice.toFixed(2); updateBasis(); rebuildKeyLevels(); updateQuantAnalytics(); }
      else document.getElementById('kpiCmeSub').textContent = 'CME unavailable';
    } catch (e) { document.getElementById('kpiCmeSub').textContent = 'CME Offline'; } finally { cmeInFlight = false; }
  }

  async function loadOTL() {
    if (otlInFlight) return; otlInFlight = true;
    const dot = document.getElementById('syncDot'), txt = document.getElementById('syncText');
    try {
      const r = await fetchWithTimeout('/api/otl-bubbles', {}, 8000), d = await r.json();
      if (!d.ok) { dot.classList.add('err'); txt.textContent = d.error || 'OTL Error'; return; }
      dot.classList.remove('err'); rawTrades = _extractListJS(d.trades, ['trades', 'data', 'results', 'items']); txt.textContent = `OTL ${rawTrades.length}`;
      updateAutoBasisFromOTL();
      let buy = 0, sell = 0, hedge = 0;
      rawTrades.forEach(t => { const p = Number(t.premium)||0, g = classify(t).group; if (g==='BUY') buy+=p; else if (g==='SELL') sell+=p; else hedge+=p; });
      document.getElementById('kpiFlow').textContent = fmtP(buy + sell + hedge);
      document.getElementById('kpiFlowSub').textContent = `Buy ${fmtP(buy)} · Sell ${fmtP(sell)} · Hdg ${fmtP(hedge)}`;
      if (buy + sell > 0) { document.getElementById('barBull').style.width = ((buy/(buy+sell))*100).toFixed(1)+'%'; document.getElementById('barBear').style.width = ((sell/(buy+sell))*100).toFixed(1)+'%'; }
      updateBasis(); rebuildKeyLevels(); updateQuantAnalytics(); scheduleDraw();
    } catch (e) { dot.classList.add('err'); txt.textContent = 'OTL Offline'; } finally { otlInFlight = false; }
  }

  function drawPill(ctx, text, x, y, bg, border, textColor, align = 'left', padX = 5, h = 14) {
    ctx.font = 'bold 9.5px Consolas, monospace';
    const w = ctx.measureText(text).width + padX * 2;
    const rx = align === 'center' ? x - w / 2 : (align === 'right' ? x - w : x);
    ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(rx, y - h / 2, w, h, 2); ctx.fill();
    if (border) { ctx.strokeStyle = border; ctx.lineWidth = 1; ctx.stroke(); }
    ctx.fillStyle = textColor; ctx.textAlign = 'left'; ctx.fillText(text, rx + padX, y + 3.2);
    return w;
  }

  function layoutRightLabels(labels, minY, maxY, blockZone, minGap = 16) {
    if (!labels.length) return [];
    const items = labels.map(l => ({ ...l, drawY: Math.max(minY, Math.min(maxY, l.idealY)) })).sort((a, b) => a.drawY - b.drawY);
    for (let i = 1; i < items.length; i++) if (items[i].drawY - items[i-1].drawY < minGap) items[i].drawY = items[i-1].drawY + minGap;
    if (items[items.length-1].drawY > maxY) { items[items.length-1].drawY = maxY; for (let i = items.length-2; i >= 0; i--) if (items[i+1].drawY - items[i].drawY < minGap) items[i].drawY = Math.max(minY, items[i+1].drawY - minGap); }
    if (blockZone !== null) {
      const pad = 15;
      for (let i = 0; i < items.length; i++) if (Math.abs(items[i].drawY - blockZone) < pad) items[i].drawY = (items[i].idealY <= blockZone) ? Math.max(minY, blockZone - pad) : Math.min(maxY, blockZone + pad);
      items.sort((a,b)=>a.drawY-b.drawY);
      for (let i = 1; i < items.length; i++) if (items[i].drawY - items[i-1].drawY < minGap) items[i].drawY = items[i-1].drawY + minGap;
    }
    return items;
  }

  function splashRadius(prem) { return Math.max(4.5, Math.min(20, Math.sqrt(Math.max(prem, 0) / 800000) * 18)); }

  function ensureBaseCache(eo) {
    const prevLen = rawCandles.length - 1, key = `${currentTF}|${closedVersion}|${prevLen}|${rawCandles[0]?.time||0}|${rawCandles[prevLen]?.time||0}`;
    if (baseCache && baseCache.key === key && Math.abs(baseCache.eo - eo) < 0.05) return baseCache;
    const k9 = 2/10, k21 = 2/22, list = [], closedCloses = [];
    let prevE9 = null, prevE21 = null, prevCloseAdj = null, curDay = '', cumPV = 0, cumV = 0, cvd = 0, totalBuy = 0, totalSell = 0, smaSum = 0;
    for (let i = 0; i < prevLen; i++) {
      const c = rawCandles[i]; let o = c.open+eo, h = c.high+eo, l = c.low+eo; const cl = c.close+eo;
      if (currentTF === '1m' && prevCloseAdj !== null && Math.abs(o - prevCloseAdj) <= 1.50) { o = prevCloseAdj; if (o > h) h = o; if (o < l) l = o; }
      prevCloseAdj = cl;
      const vol = c.vol||0, bVol = Math.min(vol, Math.max(0, c.buyVol||0)), sVol = Math.max(0, vol-bVol), delta = bVol-sVol;
      cvd += delta; totalBuy += bVol; totalSell += sVol;
      prevE9 = i===0?cl:(cl*k9+prevE9*(1-k9)); prevE21 = i===0?cl:(cl*k21+prevE21*(1-k21));
      closedCloses.push(cl); smaSum += cl; if (i>=200) smaSum -= closedCloses[i-200];
      const day = getBDDayKey(c.time); if (day !== curDay) { curDay = day; cumPV = 0; cumV = 0; }
      cumPV += ((h+l+cl)/3)*Math.max(vol,0); cumV += Math.max(vol,0);
      list.push({ time: c.time, open: o, high: h, low: l, close: cl, ema9: prevE9, ema21: prevE21, sma200: i>=199?smaSum/200:null, dvwap: cumV>0?cumPV/cumV:cl, vol, buyVol: bVol, sellVol: sVol, delta, cvd });
    }
    let sma199Sum = 0; if (prevLen >= 199) for (let i = prevLen-199; i < prevLen; i++) sma199Sum += closedCloses[i];
    baseCache = { key, eo, list, prevE9, prevE21, prevCloseAdj, sma199Sum, curDay, cumPV, cumV, cvd, totalBuy, totalSell };
    return baseCache;
  }

  function buildAllCandlesFast(eo) {
    const base = ensureBaseCache(eo), last = rawCandles[rawCandles.length - 1];
    let o = last.open+eo, h = last.high+eo, l = last.low+eo; const cl = last.close+eo;
    if (currentTF === '1m' && base.prevCloseAdj !== null && Math.abs(o - base.prevCloseAdj) <= 1.50) { o = base.prevCloseAdj; if (o>h) h=o; if (o<l) l=o; }
    const vol = last.vol||0, bVol = Math.min(vol, Math.max(0, last.buyVol||0)), sVol = Math.max(0, vol-bVol), delta = bVol-sVol;
    const day = getBDDayKey(last.time), cPV = (day===base.curDay?base.cumPV:0)+((h+l+cl)/3)*Math.max(vol,0), cV = (day===base.curDay?base.cumV:0)+Math.max(vol,0);
    return { baseList: base.list, latest: { time: last.time, open: o, high: h, low: l, close: cl, ema9: base.prevE9===null?cl:(cl*(2/10)+base.prevE9*(1-2/10)), ema21: base.prevE21===null?cl:(cl*(2/22)+base.prevE21*(1-2/22)), sma200: rawCandles.length>=200?(base.sma199Sum+cl)/200:null, dvwap: cV>0?cPV/cV:cl, vol, buyVol: bVol, sellVol: sVol, delta, cvd: base.cvd+delta }, totalCount: base.list.length+1, totalBuy: base.totalBuy+bVol, totalSell: base.totalSell+sVol, cvd: base.cvd+delta };
  }
  function getCandleAt(pack, idx) { return idx === pack.baseList.length ? pack.latest : pack.baseList[idx]; }

  function drawInstitutionalHUD(ctx, W, PAD_T) {
    if (!OPTS.hud) return;
    const boxW = 248, x = W - PAD_R - boxW - 10, y = PAD_T + 10;
    const lines = [
      { t: 'INSTITUTIONAL QUANT COCKPIT', c: '#fbbf24', b: true },
      { t: `GEX: ${document.getElementById('gexPill').textContent} (${document.getElementById('qGexVals').textContent})`, c: '#e2e8f0' },
      { t: `Dealer Δ: ${document.getElementById('qDeltaVals').textContent}`, c: '#38bdf8' },
      { t: `Walls (${activeContract}): ${document.getElementById('qWalls').textContent}`, c: '#fde047' },
      { t: `Gamma Flip: $${futuresToSpot(dynamicFlip).toFixed(2)}`, c: '#fb7185' },
      { t: `V-Flip: ${vannaFlipPrice !== null ? '$' + futuresToSpot(vannaFlipPrice).toFixed(1) : '--'} · V-Mag: $${futuresToSpot(vannaMagnetPrice).toFixed(0)}`, c: '#22d3ee' },
      { t: `Charm Pin: $${futuresToSpot(charmPinPrice).toFixed(0)}`, c: '#fb923c' },
      { t: `NTM: ${document.getElementById('ntmPill').textContent} · ${document.getElementById('qNtmSplit').textContent}`, c: '#a7f3d0' },
      { t: `Opt CVD(5m): ${document.getElementById('qOptCvd').textContent} · ${document.getElementById('pcPill').textContent}`, c: '#c084fc' },
      { t: `D-VWAP: ${document.getElementById('qVwapDist').textContent}`, c: '#f8fafc' },
      { t: `1D EM/Pain: ${document.getElementById('qEmPain').textContent}`, c: '#fbbf24' },
      { t: `Basis: ${getEffectiveBasis()>=0?'+':''}$${getEffectiveBasis().toFixed(2)}`, c: '#4ade80' }
    ];
    const h = lines.length * 14 + 14;
    ctx.save();
    ctx.fillStyle = 'rgba(3, 7, 15, 0.80)'; ctx.strokeStyle = 'rgba(250, 204, 21, 0.42)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.roundRect(x, y, boxW, h, 5); ctx.fill(); ctx.stroke();
    lines.forEach((l, i) => {
      ctx.font = l.b ? 'bold 9.5px Consolas, monospace' : '9px Consolas, monospace';
      ctx.fillStyle = l.c; ctx.textAlign = 'left'; ctx.fillText(l.t, x + 9, y + 14 + i * 14);
    });
    ctx.restore();
  }

  function draw() {
    const cv = document.getElementById('chartCanvas'), dpr = window.devicePixelRatio || 1, rect = cv.getBoundingClientRect();
    const tw = Math.round(rect.width * dpr), th = Math.round(rect.height * dpr);
    if (cv.width !== tw || cv.height !== th) { cv.width = tw; cv.height = th; }
    const ctx = cv.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const W = rect.width, H = rect.height;
    ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, W, H);
    plottedBubbles = []; plottedCandles = [];
    if (!rawCandles.length) { ctx.fillStyle = '#facc15'; ctx.font = '12px Consolas, monospace'; ctx.fillText('WAITING FOR MT4 CANDLES (/api/mt4-candles)...', 24, H / 2); return; }

    const eo = effOffset(), pack = buildAllCandlesFast(eo), latest = pack.latest, totalLen = pack.totalCount;
    latestDVWAP = latest.dvwap;
    const kd = document.getElementById('kpiDelta'); kd.textContent = (latest.delta >= 0 ? '+' : '') + latest.delta.toFixed(2); kd.className = 'kpi-val mono ' + (latest.delta >= 0 ? 'green' : 'red');
    document.getElementById('kpiCvdSub').textContent = `CVD: ${pack.cvd >= 0 ? '+' : ''}${pack.cvd.toFixed(2)} · Vol: ${latest.vol.toFixed(2)}`;
    document.getElementById('statBuyVol').textContent = pack.totalBuy.toFixed(2);
    document.getElementById('statSellVol').textContent = pack.totalSell.toFixed(2);

    const plotW = W - PAD_L - PAD_R, mainH = H - PAD_T - PAD_B - SUB_H - GAP_H, subTop = PAD_T + mainH + GAP_H;

    barStep = Math.max(MIN_BAR_STEP, Math.min(MAX_BAR_STEP, barStep));
    const stepX = barStep;
    const count = Math.max(10, Math.floor(plotW / stepX));
    const rightMarginPx = 64;
    const maxPanLeft = Math.max(0, totalLen - 2);
    const maxPanRight = Math.max(2, Math.floor(count * 0.40));
    viewOffset = Math.max(-maxPanRight, Math.min(maxPanLeft, Math.round(viewOffset)));

    const rightBarIdx = totalLen - 1 - viewOffset;
    const leftBarIdx = rightBarIdx - count + 1;
    const visStart = Math.max(0, leftBarIdx);
    const visEnd = Math.min(totalLen, rightBarIdx + 1);
    const candles = [];
    for (let i = visStart; i < visEnd; i++) candles.push(getCandleAt(pack, i));

    const rightAnchorX = W - PAD_R - rightMarginPx;
    const toXGlobal = g => rightAnchorX - (rightBarIdx - g) * stepX;

    const viewInfoEl = document.getElementById('viewInfo');
    viewInfoEl.textContent = (viewOffset <= 0 ? `LIVE ${currentTF.toUpperCase()} (${candles.length}/${totalLen}) · STEP ${stepX.toFixed(1)}px` : `PAN -${viewOffset} (${candles.length}/${totalLen}) · STEP ${stepX.toFixed(1)}px`);
    viewInfoEl.style.color = viewOffset <= 0 ? '#a3ff12' : '#fbbf24';

    let cMin = Infinity, cMax = -Infinity;
    candles.forEach(c => { if (c.low < cMin) cMin = c.low; if (c.high > cMax) cMax = c.high; });
    if (!isFinite(cMin)) { cMin = latest.low - 5; cMax = latest.high + 5; }

    if (OPTS.levels && KEY_LEVELS.length) {
      const refSpot = latest.close;
      KEY_LEVELS.forEach(lvl => {
        if (!lvl.isSpot && isFinite(lvl.price) && Math.abs(lvl.price - refSpot) <= 45) {
          if (lvl.price < cMin) cMin = lvl.price;
          if (lvl.price > cMax) cMax = lvl.price;
        }
      });
    }

    const padPrice = Math.max(3.0, cMax - cMin) * 0.12;
    const baseMid = (cMin - padPrice + cMax + padPrice) / 2, baseSpan = Math.max(1.0, (cMax + padPrice) - (cMin - padPrice));
    lastBaseSpan = baseSpan;
    const effSpan = baseSpan * priceZoom, effMid = baseMid + pricePan, minP = effMid - effSpan / 2, maxP = effMid + effSpan / 2;
    const toY = pr => PAD_T + ((maxP - pr) / Math.max(maxP - minP, 0.01)) * mainH;
    const curPrice = latest.close, curY = (curPrice >= minP && curPrice <= maxP) ? toY(curPrice) : null;

    ctx.save();
    ctx.strokeStyle = 'rgba(255,255,255,0.07)';
    ctx.setLineDash([2, 4]);
    ctx.fillStyle = '#facc15';
    ctx.font = '10.5px Consolas, monospace';

    const rawStep = (maxP - minP) / 8;
    let niceStep = 1;
    if (rawStep <= 0.25) niceStep = 0.25;
    else if (rawStep <= 0.5) niceStep = 0.5;
    else if (rawStep <= 1) niceStep = 1;
    else if (rawStep <= 2) niceStep = 2;
    else if (rawStep <= 5) niceStep = 5;
    else if (rawStep <= 10) niceStep = 10;
    else niceStep = Math.ceil(rawStep / 5) * 5;

    const firstTick = Math.ceil(minP / niceStep) * niceStep;
    for (let p = firstTick; p <= maxP; p += niceStep) {
      const y = toY(p);
      if (y < PAD_T + 8 || y > PAD_T + mainH - 8) continue;
      ctx.beginPath();
      ctx.moveTo(PAD_L, y);
      ctx.lineTo(W - PAD_R, y);
      ctx.stroke();
      if (!(curY !== null && Math.abs(y - curY) < 13)) {
        ctx.fillText(p.toFixed(2), W - PAD_R + 8, y + 3.5);
      }
    }
    ctx.restore();

    const rightLabels = [];
    ctx.save(); ctx.beginPath(); ctx.rect(PAD_L, PAD_T, plotW, mainH); ctx.clip();

    // FP Markets MT4 Volume Profile / MarketProfile Renderer
    if (OPTS.clusterdelta && clusterDeltaObjects.length > 0) {
      ctx.save();
      const mqlColorToHex = (c) => {
        const n = Number(c);
        if (!isFinite(n) || n < 0) return '#00bcd4';
        const r = n & 0xff, g = (n >> 8) & 0xff, b = (n >> 16) & 0xff;
        return `rgb(${r},${g},${b})`;
      };

      const vpObjs = clusterDeltaObjects.filter(obj => {
        const nm = String(obj.name || '').toLowerCase();
        return nm.includes('profile') || nm.includes('mp_') || nm.includes('vp') || nm.includes('volume') || nm.includes('poc');
      });

      const listToDraw = vpObjs.length ? vpObjs : clusterDeltaObjects;
      const barMsAxis = TF_MS[currentTF] || 60000;

      listToDraw.forEach(obj => {
        const p1 = Number(obj.price);
        const p2 = Number(obj.price2 || p1);
        if (!isFinite(p1) || p1 <= 0) return;

        const prTop = Math.max(p1, p2);
        const prBot = Math.min(p1, p2);
        if (prBot > maxP || prTop < minP) return;

        const y1 = toY(prTop);
        const y2 = toY(prBot);
        const rectH = Math.max(2, Math.abs(y2 - y1));
        const col = mqlColorToHex(obj.color);

        const t1Raw = Number(obj.time || 0);
        const t2Raw = Number(obj.time2 || obj.time || 0);
        const t1Ms = t1Raw * (t1Raw > 0 && t1Raw < 1e12 ? 1000 : 1);
        const t2Ms = t2Raw * (t2Raw > 0 && t2Raw < 1e12 ? 1000 : 1);

        if (t1Ms > 0 && t2Ms > t1Ms) {
          const i1 = findExactCandleIndex(pack.baseList, pack.latest, t1Ms, barMsAxis);
          const i2 = findExactCandleIndex(pack.baseList, pack.latest, t2Ms, barMsAxis);
          if (i1 >= 0 && i2 >= 0) {
            const x1 = toXGlobal(i1);
            const x2 = toXGlobal(i2);
            const w = Math.max(3, Math.abs(x2 - x1));
            ctx.globalAlpha = String(obj.name || '').toLowerCase().includes('poc') ? 0.85 : 0.42;
            ctx.fillStyle = col;
            ctx.fillRect(Math.min(x1, x2), Math.min(y1, y2) - (rectH <= 2 ? 1 : 0), w, rectH);
            return;
          }
        }

        // Fallback: right-side bar when time2 is missing
        ctx.globalAlpha = 0.55;
        ctx.fillStyle = col;
        ctx.fillRect(W - PAD_R - 46, Math.min(y1, y2) - 1, 44, Math.max(2, rectH));
      });
      ctx.restore();
    }

    if (OPTS.profile && totalLen > 0) {
      const vpType = document.getElementById('vpType').value;
      const vpRowNum = parseInt(document.getElementById('vpRows').value, 10) || 70;
      const vpScope = document.getElementById('vpScope').value || 'sessions';
      if (vpScope === 'sessions') {
        const allC = pack.baseList.concat(latest);
        const sessDefs = [
          { key: 'ASIA', label: 'ASIA', anchor: '#38bdf8', va: '#00d8e6', out: '#475569', poc: '#ff2e2e', check: h => h >= 6 && h < 14 },
          { key: 'LDN',  label: 'LDN',  anchor: '#facc15', va: '#0ea5e9', out: '#4b5563', poc: '#facc15', check: h => h >= 14 && h < 19 },
          { key: 'NY',   label: 'NY',   anchor: '#4ade80', va: '#22d3ee', out: '#334155', poc: '#ff5722', check: h => h >= 19 || h < 6 }
        ];
        const groups = {};
        allC.forEach((c, idx) => {
          const d = new Date(c.time + BD_OFFSET_MS), h = d.getUTCHours();
          let dayKey = getBDDayKey(c.time); if (h < 6) dayKey = new Date(c.time + BD_OFFSET_MS - 86400000).toISOString().slice(0, 10);
          const sd = sessDefs.find(s => s.check(h)), gKey = `${dayKey}|${sd.key}`;
          if (!groups[gKey]) groups[gKey] = { def: sd, startIdx: idx, endIdx: idx, candles: [] };
          groups[gKey].endIdx = idx; groups[gKey].candles.push(c);
        });
        Object.values(groups).forEach(g => {
          if (g.endIdx < leftBarIdx || g.startIdx > rightBarIdx || g.candles.length < 2) return;
          const xStart = toXGlobal(g.startIdx), xEnd = toXGlobal(g.endIdx), trueSessW = Math.max(24, xEnd - xStart), maxBarW = Math.min(110, trueSessW * 0.42);
          const lo = Math.min(...g.candles.map(c=>c.low)), hi = Math.max(...g.candles.map(c=>c.high));
          const rowsCount = Math.min(60, Math.max(28, vpRowNum)), step = Math.max(0.4, hi-lo) / rowsCount;
          const rows = Array.from({ length: rowsCount }, (_, i) => ({ idx: i, pMid: lo + (i + 0.5) * step, vol: 0, buyVol: 0, sellVol: 0 }));
          g.candles.forEach(c => {
            const iS = Math.max(0, Math.min(rowsCount-1, Math.floor((c.low-lo)/step))), iE = Math.max(iS, Math.min(rowsCount-1, Math.floor((c.high-lo)/step)));
            const span = iE-iS+1, cVol = Math.max(0, c.vol||0), cBuy = Math.min(cVol, Math.max(0, c.buyVol||0));
            for (let i = iS; i <= iE; i++) { rows[i].vol += cVol/span; rows[i].buyVol += cBuy/span; rows[i].sellVol += Math.max(0, cVol-cBuy)/span; }
          });
          const totalVol = rows.reduce((s, r) => s + r.vol, 0); let pocIdx = 0, maxVol = 0.0001;
          rows.forEach((r, i) => { if (r.vol > maxVol) { maxVol = r.vol; pocIdx = i; } });
          let vaSum = rows[pocIdx].vol, lowIdx = pocIdx, highIdx = pocIdx;
          while (vaSum < totalVol * 0.70 && (lowIdx > 0 || highIdx < rowsCount - 1)) {
            if ((highIdx<rowsCount-1?rows[highIdx+1].vol:-1) >= (lowIdx>0?rows[lowIdx-1].vol:-1)) { highIdx++; vaSum += rows[highIdx].vol; } else { lowIdx--; vaSum += rows[lowIdx].vol; }
          }
          ctx.save();
          ctx.strokeStyle = g.def.anchor; ctx.globalAlpha = 0.45; ctx.beginPath(); ctx.moveTo(xStart, PAD_T); ctx.lineTo(xStart, PAD_T + mainH); ctx.stroke();
          ctx.fillStyle = g.def.anchor; ctx.globalAlpha = 0.03; ctx.fillRect(xStart, PAD_T, xEnd - xStart, mainH);
          ctx.globalAlpha = 0.9; ctx.font = 'bold 9.5px Consolas, monospace'; ctx.fillText(g.def.label, xStart + 5, PAD_T + 12);
          rows.forEach(r => {
            const yC = toY(r.pMid); if (yC < PAD_T || yC > PAD_T + mainH) return;
            const bH = Math.max(1.6, Math.min(4.2, (step / Math.max(maxP - minP, 0.01)) * mainH * 0.78));
            const wTotal = (r.vol / maxVol) * maxBarW; if (wTotal < 1) return;
            const inVA = r.idx >= lowIdx && r.idx <= highIdx;
            if (vpType === 'askbid') {
              ctx.globalAlpha = inVA ? 0.65 : 0.25;
              const wB = (r.buyVol / maxVol) * maxBarW, wS = (r.sellVol / maxVol) * maxBarW;
              ctx.fillStyle = '#00e5ff'; ctx.fillRect(xStart, yC - bH / 2, wB, bH);
              ctx.fillStyle = '#ff3b30'; ctx.fillRect(xStart + wB, yC - bH / 2, wS, bH);
            } else {
              ctx.globalAlpha = r.idx === pocIdx ? 0.88 : (inVA ? 0.42 : 0.20);
              ctx.fillStyle = r.idx === pocIdx ? g.def.poc : (inVA ? g.def.va : g.def.out);
              ctx.fillRect(xStart, yC - bH / 2, wTotal, bH);
            }
          });
          ctx.restore();
        });
      }
    }

    if (lockedPlan.buy && lockedPlan.buy.entryHigh >= minP && lockedPlan.buy.entryLow <= maxP) {
      ctx.fillStyle = 'rgba(34,197,94,0.09)';
      ctx.fillRect(PAD_L, toY(lockedPlan.buy.entryHigh), plotW, Math.max(6, toY(lockedPlan.buy.entryLow) - toY(lockedPlan.buy.entryHigh)));
    }
    if (lockedPlan.sell && lockedPlan.sell.entryHigh >= minP && lockedPlan.sell.entryLow <= maxP) {
      ctx.fillStyle = 'rgba(239,68,68,0.09)';
      ctx.fillRect(PAD_L, toY(lockedPlan.sell.entryHigh), plotW, Math.max(6, toY(lockedPlan.sell.entryLow) - toY(lockedPlan.sell.entryHigh)));
    }

    if (OPTS.levels) {
      KEY_LEVELS.forEach(lvl => {
        if (lvl.isSpot || lvl.price < minP || lvl.price > maxP) return;
        const y = toY(lvl.price);
        ctx.save(); ctx.setLineDash(lvl.dash); ctx.strokeStyle = lvl.color; ctx.lineWidth = 1.05; ctx.globalAlpha = 0.85;
        ctx.beginPath(); ctx.moveTo(PAD_L, y); ctx.lineTo(W - PAD_R, y); ctx.stroke(); ctx.restore();
        rightLabels.push({ text: `${lvl.short} $${lvl.price.toFixed(1)}`, idealY: y, bg: 'rgba(0,0,0,0.92)', border: lvl.color, col: lvl.color, h: 14 });
      });
    }

    if (OPTS.vwap && candles.length > 1) {
      ctx.save(); ctx.setLineDash([6, 4]); ctx.strokeStyle = '#e2e8f0'; ctx.lineWidth = 1.45; ctx.beginPath();
      candles.forEach((c, i) => { const x = toXGlobal(visStart+i), y = toY(c.dvwap); if (i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y); }); ctx.stroke(); ctx.restore();
    }
    if (OPTS.sma200 && candles.length > 1) {
      ctx.save(); ctx.strokeStyle = '#22d3ee'; ctx.lineWidth = 1.85; ctx.beginPath(); let started = false;
      candles.forEach((c, i) => { if (c.sma200===null) return; const x=toXGlobal(visStart+i), y=toY(c.sma200); if (!started) { ctx.moveTo(x,y); started=true; } else ctx.lineTo(x,y); });
      if (started) ctx.stroke(); ctx.restore();
    }
    if (OPTS.ema && candles.length > 1) {
      ctx.save(); ctx.strokeStyle = '#c084fc'; ctx.lineWidth = 1.25; ctx.beginPath();
      candles.forEach((c, i) => { const x=toXGlobal(visStart+i), y=toY(c.ema9); if (i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y); }); ctx.stroke();
      ctx.strokeStyle = '#fbbf24'; ctx.beginPath();
      candles.forEach((c, i) => { const x=toXGlobal(visStart+i), y=toY(c.ema21); if (i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y); }); ctx.stroke(); ctx.restore();
    }

    let bodyW = Math.max(1, Math.min(26, Math.round(stepX * 0.76)));
    if (bodyW % 2 === 0 && bodyW > 2) bodyW -= 1;
    const halfBody = Math.floor(bodyW / 2);
    candles.forEach((c, i) => {
      const xInt = Math.round(toXGlobal(visStart + i)), cx = xInt + 0.5, yO = toY(c.open), yC = toY(c.close), yH = toY(c.high), yL = toY(c.low);
      const col = c.close >= c.open ? '#00e600' : '#ff1a1a';
      ctx.strokeStyle = col; ctx.lineWidth = 1.1;
      ctx.beginPath(); ctx.moveTo(cx, Math.round(yH)); ctx.lineTo(cx, Math.round(yL)); ctx.stroke();
      ctx.fillStyle = col;
      ctx.fillRect(xInt - halfBody, Math.round(Math.min(yO, yC)), bodyW, Math.max(2, Math.round(Math.abs(yC - yO))));
      plottedCandles.push({ cx, halfW: Math.max(3, stepX * 0.5), candle: c });
    });

    if (OPTS.otlZone) {
      const binSize = parseFloat(document.getElementById('zoneBinSize').value) || 2.5;
      const minPrem = Number(document.getElementById('minPrem').value) || 0;
      const ff = document.getElementById('flowFilter').value;
      const bins = {};
      rawTrades.forEach(t => {
        const prem = Number(t.premium) || 0, pr = futuresToSpot(getTradeFuturesPrice(t));
        if (prem < minPrem || isNaN(pr) || pr < minP - binSize || pr > maxP + binSize) return;
        const grp = classify(t).group; if (ff !== 'ALL' && grp !== ff) return;
        const key = Math.floor(pr / binSize) * binSize;
        if (!bins[key]) bins[key] = { price: key, buy: 0, sell: 0, hedge: 0, total: 0 };
        if (grp === 'BUY') bins[key].buy += prem; else if (grp === 'SELL') bins[key].sell += prem; else bins[key].hedge += prem;
        bins[key].total += prem;
      });
      const binList = Object.values(bins), maxTotal = Math.max(...binList.map(b => b.total), 1);
      const maxBarW = Math.min(54, plotW * 0.065);
      binList.forEach(b => {
        const yTop = toY(b.price + binSize) + 1, yBot = toY(b.price) - 1, h = Math.max(4, yBot - yTop);
        let xCur = PAD_L;
        const wB = (b.buy / maxTotal) * maxBarW, wS = (b.sell / maxTotal) * maxBarW, wH = (b.hedge / maxTotal) * maxBarW;
        if (wB > 0.5) { ctx.fillStyle = 'rgba(34,197,94,0.58)'; ctx.fillRect(xCur, yTop, wB, h); xCur += wB; }
        if (wS > 0.5) { ctx.fillStyle = 'rgba(239,68,68,0.58)'; ctx.fillRect(xCur, yTop, wS, h); xCur += wS; }
        if (wH > 0.5) { ctx.fillStyle = 'rgba(37,99,235,0.62)'; ctx.fillRect(xCur, yTop, wH, h); xCur += wH; }
        if (h >= 10 && b.total >= maxTotal * 0.30) {
          const delta = b.buy - b.sell, totTxt = fmtCompactK(b.total), delTxt = `(${fmtSignedCompactK(delta)})`;
          ctx.font = 'bold 8px Consolas, monospace'; const ty = yTop + h / 2 + 2.5;
          ctx.fillStyle = '#f8fafc'; ctx.fillText(totTxt, xCur + 2, ty);
          const twTot = ctx.measureText(totTxt).width;
          ctx.fillStyle = delta > 0 ? '#4ade80' : (delta < 0 ? '#f87171' : '#fbbf24');
          ctx.fillText(delTxt, xCur + 4 + twTot, ty);
        }
      });
    }

    if (curY !== null) {
      ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.72)'; ctx.beginPath(); ctx.moveTo(PAD_L, Math.round(curY) + 0.5); ctx.lineTo(W - PAD_R, Math.round(curY) + 0.5); ctx.stroke(); ctx.restore();
      const dCol = latest.delta >= 0 ? '#4ade80' : '#f87171', dBg = latest.delta >= 0 ? 'rgba(6,28,16,0.94)' : 'rgba(34,8,10,0.94)';
      drawPill(ctx, `BAR Δ ${latest.delta >= 0 ? '+' : ''}${latest.delta.toFixed(2)} | V ${latest.vol.toFixed(2)}`, PAD_L + 4, Math.max(PAD_T + 10, Math.min(PAD_T + mainH - 10, curY)), dBg, dCol, dCol, 'left', 5, 14);
    }

    layoutRightLabels(rightLabels, PAD_T + 10, PAD_T + mainH - 10, curY, 16).forEach(lbl => drawPill(ctx, lbl.text, W - PAD_R - 9, lbl.drawY, lbl.bg, lbl.border, lbl.col, 'right', 5, lbl.h || 14));

    if (OPTS.otl && candles.length > 0 && rawTrades.length > 0) {
      const barMs = TF_MS[currentTF] || 60000;
      const ff = document.getElementById('flowFilter').value;
      const minPrem = Number(document.getElementById('minPrem').value) || 0;
      const basisNow = getEffectiveBasis();

      const matched = [];
      for (let i = 0; i < rawTrades.length; i++) {
        const t = rawTrades[i];
        const prem = Number(t.premium) || 0;
        if (prem < minPrem) continue;
        if (ff !== 'ALL' && classify(t).group !== ff) continue;

        const ts = parseOTLTs(t.timestamp);
        if (isNaN(ts)) continue;
        const gIdx = findExactCandleIndex(pack.baseList, pack.latest, ts, barMs);
        if (gIdx < visStart || gIdx >= visEnd) continue;

        const futPr = getTradeFuturesPrice(t);
        const pr = futuresToSpot(futPr);
        if (isNaN(pr) || pr < minP || pr > maxP) continue;
        matched.push({ t, ts, gIdx, futPr, pr, prem });
      }

      matched.sort((a, b) => b.prem - a.prem).forEach(m => {
        const { t, gIdx, futPr, pr, prem } = m;
        const x = toXGlobal(gIdx);
        const y = toY(pr);
        const r = splashRadius(prem);
        const c = classify(t);

        ctx.save();
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fillStyle = c.ring;
        ctx.globalAlpha = prem >= 250000 ? 0.94 : 0.88;
        ctx.fill();
        ctx.globalAlpha = 1;
        ctx.lineWidth = 1.0;
        ctx.strokeStyle = '#000000';
        ctx.stroke();

        if (c.isHedge && c.core) {
          ctx.beginPath();
          ctx.arc(x, y, Math.max(2.2, r * 0.48), 0, Math.PI * 2);
          ctx.fillStyle = c.core;
          ctx.fill();
        } else if (r >= 9) {
          ctx.beginPath();
          ctx.arc(x, y, r * 0.45, 0, Math.PI * 2);
          ctx.strokeStyle = 'rgba(0,0,0,0.45)';
          ctx.lineWidth = 0.9;
          ctx.stroke();
        }
        ctx.restore();

        plottedBubbles.push({
          x, y, r, trade: t, spotEq: pr, futPr,
          basisUsed: basisNow, group: c.group, label: c.label, code: c.code, col: c.col, textCol: c.textCol
        });
      });
    }

    drawInstitutionalHUD(ctx, W, PAD_T);
    ctx.restore();

    if (curY !== null) drawPill(ctx, curPrice.toFixed(2), W - PAD_R + 2, curY, '#facc15', '#facc15', '#000000', 'left', 6, 16);

    ctx.strokeStyle = '#333333';
    ctx.beginPath(); ctx.moveTo(W-PAD_R, 0); ctx.lineTo(W-PAD_R, H); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(PAD_L, subTop+SUB_H); ctx.lineTo(W-PAD_R, subTop+SUB_H); ctx.stroke();
    ctx.fillStyle = '#facc15'; ctx.font = 'bold 10px Consolas, monospace';
    const barMsAxis = TF_MS[currentTF] || 60000;
    const axisStep = Math.max(1, Math.round(candles.length / 6));
    for (let i = 0; i < candles.length; i += axisStep) {
      const gIdx = visStart + i;
      const x = toXGlobal(gIdx);
      if (x < PAD_L + 10 || x > W - PAD_R - 40) continue;
      ctx.fillText(formatBDTime(candles[i].time, false), x - 14, H - 8);
    }

    if (mouseX !== null && mouseY !== null && mouseX >= PAD_L && mouseX <= W - PAD_R && mouseY >= PAD_T && mouseY <= subTop + SUB_H) {
      ctx.save();
      ctx.setLineDash([4, 4]); ctx.strokeStyle = 'rgba(250, 204, 21, 0.75)'; ctx.lineWidth = 1;
      const vx = Math.round(mouseX) + 0.5;
      ctx.beginPath(); ctx.moveTo(vx, PAD_T); ctx.lineTo(vx, subTop + SUB_H); ctx.stroke();
      if (mouseY >= PAD_T && mouseY <= PAD_T + mainH) {
        const hy = Math.round(mouseY) + 0.5;
        ctx.beginPath(); ctx.moveTo(PAD_L, hy); ctx.lineTo(W - PAD_R, hy); ctx.stroke();
        ctx.setLineDash([]);
        const hoverPrice = maxP - ((mouseY - PAD_T) / mainH) * (maxP - minP);
        drawPill(ctx, hoverPrice.toFixed(2), W - PAD_R + 2, hy, '#1e293b', '#facc15', '#facc15', 'left', 6, 16);
      }
      const gIdxHover = Math.round(rightBarIdx - (rightAnchorX - mouseX) / stepX);
      const hoverTs = (gIdxHover >= 0 && gIdxHover < totalLen) ? getCandleAt(pack, gIdxHover).time : (gIdxHover < 0 ? getCandleAt(pack, 0).time + gIdxHover * barMsAxis : latest.time + (gIdxHover - (totalLen - 1)) * barMsAxis);
      ctx.setLineDash([]);
      drawPill(ctx, formatBDTime(hoverTs, false), Math.max(28, Math.min(W - PAD_R - 28, vx)), H - 11, '#1e293b', '#facc15', '#facc15', 'center', 5, 14);
      ctx.restore();
    }
  }

  const cv = document.getElementById('chartCanvas'), tt = document.getElementById('tt');
  cv.addEventListener('mousedown', e => {
    const rect = cv.getBoundingClientRect(); dragStartX = e.clientX; dragStartY = e.clientY; dragMoved = false; tt.style.display = 'none';
    if (e.clientX - rect.left >= rect.width - PAD_R) { isScalingPrice = true; dragStartPriceZoom = priceZoom; cv.classList.add('ns-resize'); }
    else { isDragging = true; dragStartOffset = viewOffset; dragStartPricePan = pricePan; cv.classList.add('dragging'); }
  });
  window.addEventListener('mousemove', e => {
    const rect = cv.getBoundingClientRect(), dx = e.clientX - dragStartX, dy = e.clientY - dragStartY;
    if (isScalingPrice) { if (Math.abs(dy) > 2) { priceZoom = Math.max(0.2, Math.min(8, dragStartPriceZoom * Math.exp(dy * 0.006))); scheduleDraw(); } return; }
    if (isDragging) {
      if (!dragMoved && Math.hypot(dx, dy) < 2) return;
      dragMoved = true;
      const mainH = Math.max(100, rect.height - PAD_T - PAD_B - SUB_H - GAP_H);
      viewOffset = dragStartOffset + Math.round(dx / Math.max(MIN_BAR_STEP, barStep));
      const effSpan = lastBaseSpan * priceZoom;
      pricePan = dragStartPricePan + (dy / mainH) * effSpan;
      scheduleDraw();
    }
  });
  window.addEventListener('mouseup', () => { isDragging = false; isScalingPrice = false; dragMoved = false; cv.classList.remove('dragging', 'ns-resize'); });

  cv.addEventListener('wheel', e => {
    e.preventDefault();
    const rect = cv.getBoundingClientRect();
    if (e.clientX - rect.left >= rect.width - PAD_R) {
      priceZoom = Math.max(0.2, Math.min(8, priceZoom * (e.deltaY > 0 ? 1.12 : 0.89)));
    } else if (e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) {
      const panStep = Math.max(2, Math.round(24 / Math.max(MIN_BAR_STEP, barStep)));
      viewOffset += ((Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY) > 0 ? -panStep : panStep);
    } else {
      const factor = e.deltaY < 0 ? 1.15 : 0.87;
      barStep = Math.max(MIN_BAR_STEP, Math.min(MAX_BAR_STEP, barStep * factor));
    }
    scheduleDraw();
  }, { passive: false });

  cv.addEventListener('dblclick', e => { const rect = cv.getBoundingClientRect(); if (e.clientX - rect.left >= rect.width - PAD_R) resetPriceScale(); else resetToLive(); });
  cv.addEventListener('mousemove', e => {
    const rect = cv.getBoundingClientRect(); mouseX = e.clientX - rect.left; mouseY = e.clientY - rect.top;
    if (!isDragging && !isScalingPrice) cv.classList.toggle('ns-resize', mouseX >= rect.width - PAD_R);
    scheduleDraw();
    if (isDragging || isScalingPrice || mouseX >= rect.width - PAD_R) { tt.style.display = 'none'; return; }
    const hit = [...plottedBubbles].reverse().find(b => Math.hypot(mouseX - b.x, mouseY - b.y) <= b.r + 5);
    if (hit) {
      const t = hit.trade; tt.style.display = 'block'; tt.style.left = Math.min(window.innerWidth-250, e.clientX+14)+'px'; tt.style.top = Math.min(window.innerHeight-140, e.clientY+14)+'px';
      const tsMs = parseOTLTs(t.timestamp), tsTxt = isNaN(tsMs) ? (t.timestamp||'') : formatBDDateTime(tsMs);
      tt.innerHTML = `<b style="color:${hit.textCol};font-size:11.5px">${hit.label} (${hit.code}) · ${t.symbol||'GC'}</b><br>Premium: <b>${fmtP(Number(t.premium)||0)}</b> · Lots: <b>${t.size||'-'}</b><br>Strike: <b>$${parseFloat(t.strike||0).toFixed(0)}</b><br>Spot Eq: <b style="color:#facc15">$${hit.spotEq.toFixed(2)}</b><br>GC: $${hit.futPr.toFixed(2)} · Basis: ${hit.basisUsed>=0?'+':''}$${hit.basisUsed.toFixed(2)}<br>${tsTxt}`;
      return;
    }
    const ch = plottedCandles.find(p => Math.abs(mouseX - p.cx) <= p.halfW);
    if (ch) {
      const c = ch.candle; tt.style.display = 'block'; tt.style.left = Math.min(window.innerWidth-220, e.clientX+14)+'px'; tt.style.top = Math.min(window.innerHeight-120, e.clientY+14)+'px';
      tt.innerHTML = `<b>${formatBDTime(c.time, false)} BDT (${currentTF.toUpperCase()})</b><br>O: $${c.open.toFixed(2)} · H: $${c.high.toFixed(2)}<br>L: $${c.low.toFixed(2)} · C: $${c.close.toFixed(2)}<br><span style="color:#00e600">Buy: ${c.buyVol.toFixed(2)}</span> · <span style="color:#ff4d4d">Sell: ${c.sellVol.toFixed(2)}</span><br><b style="color:${c.delta>=0?'#00e600':'#ff4d4d'}">Delta: ${c.delta>=0?'+':''}${c.delta.toFixed(2)}</b>`;
      return;
    }
    tt.style.display = 'none';
  });
  cv.addEventListener('mouseleave', () => { mouseX = null; mouseY = null; tt.style.display = 'none'; scheduleDraw(); });

  function buildTelegramCaption(side) {
    const now = Date.now(), spot = document.getElementById('kpiSpot').textContent, cme = document.getElementById('kpiCme').textContent;
    const entry = document.getElementById('entry').value.trim(), sl = document.getElementById('sl').value.trim(), tp1 = document.getElementById('tp1').value.trim(), tp2 = document.getElementById('tp2').value.trim(), note = document.getElementById('note').value.trim();
    let lines = [`📊 XAU/USD ${currentTF.toUpperCase()} — ${side==='UPDATE'?'MARKET UPDATE':side+' SIGNAL'}`, `━━━━━━━━━━━━━━━━━━`, `• Spot: ${spot} | CME: ${cme}`, `• Basis Used: ${getEffectiveBasis()>=0?'+':''}$${getEffectiveBasis().toFixed(2)}`, `• Gamma Flip (Spot): $${futuresToSpot(dynamicFlip).toFixed(2)}`, `• Walls (${activeContract}): ${document.getElementById('qWalls').textContent}`, `• ${document.getElementById('gateTitle').textContent}`];
    if (side !== 'UPDATE') { lines.push(`━━━━━━━━━━━━━━━━━━`); if (entry) lines.push(`🎯 Entry: ${entry}`); if (sl) lines.push(`🛑 SL: ${sl}`); if (tp1) lines.push(`✅ TP1: ${tp1}`); if (tp2) lines.push(`✅ TP2: ${tp2}`); }
    if (note) lines.push(`📝 Note: ${note}`);
    lines.push(`⏰ BD: ${formatBDTime(now, true)} | MT4: ${formatMT4Time(now, true)}`);
    return lines.join('\n');
  }

  async function sendSig(side) {
    const st = document.getElementById('sigStatus'); st.textContent = '📸 Capturing chart & sending to @GoldFXZbot...';
    let chartImage = null; try { chartImage = document.getElementById('chartCanvas').toDataURL('image/png'); } catch (e) { st.textContent = '❌ Chart error: ' + e.message; return; }
    const detailsText = buildTelegramCaption(side);
    try {
      const r = await fetchWithTimeout('/api/send-signal', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ side, entry: document.getElementById('entry').value.trim(), sl: document.getElementById('sl').value.trim(), tp1: document.getElementById('tp1').value.trim(), tp2: document.getElementById('tp2').value.trim(), note: detailsText, caption: detailsText, chart_image: chartImage, timeframe: currentTF, contract: activeContract }) }, 20000);
      const d = await r.json(); st.textContent = d.ok ? '✅ Chart ছবি ও ডিটেইলস @GoldFXZbot-এ পাঠানো হয়েছে!' : '❌ ' + (d.error || d.description);
    } catch (e) { st.textContent = '❌ Network error: ' + e.message; }
  }

  document.getElementById('manualOffsetInput').value = manualOffset;
  document.getElementById('manualBasisInput').value = manualBasisAdj;
  syncToggleUI(); renderLadder(); renderActiveTradeBadge(); tickClock();
  loadKlines(true); loadOTL(); loadClusterDelta(); loadCME(); loadContracts(); loadSnapshots(); loadQuantExtra();
  setInterval(tickClock, 1000);
  setInterval(() => loadKlines(false), 2000);
  setInterval(loadOTL, 5000);
  setInterval(loadClusterDelta, 3000);
  setInterval(loadSnapshots, 15000);
  setInterval(loadQuantExtra, 10000);
  setInterval(() => { if (!activeContractsList.length) loadContracts(); }, 30000);
  setInterval(() => loadContractProfile(activeContract), 30000);
  setInterval(loadCME, 60000);
  window.addEventListener('resize', scheduleDraw);
</script>
</body>
</html>
