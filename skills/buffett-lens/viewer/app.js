// buffett-lens viewer. Data comes from window.BL_DATA, written by scripts/buffett_lens/viewer.py.
const D = window.BL_DATA;
const LANG = D.language === 'en' ? 'en' : 'zh';

const STR = {
  zh: {
    nav: { home: '离买点多远', holdings: '我的持仓', screen: '观察池', berkshire: '伯克希尔', letters: '股东信', business: '我的生意' },
    rate: '机会成本', verdict: { buy: '可以买', wait: '等更好的价格', hard: '太难', avoid: '不碰' },
    homeTitle: '离买点有多远', homeSub: '按离买点的距离排序 · 拖右上角的机会成本，所有刻度尺一起动',
    noCompanies: '公司库还是空的。对 AI 说：', example: '用巴菲特 skill 评估可口可乐',
    atBuy: '已到买点', toFall: '还要跌', notValued: '不估值', back: '← 全部',
    price: '现价', value: '内在价值', margin: '安全边际', implied: '现价隐含增长', growth: '未来 10 年增速',
    buy: '买点', sens: '敏感度：增速 × 机会成本 → 安全边际（点格子直接套用）', rateGrowth: '机会成本 \\ 增速',
    quick: '快筛', competence: '能力圈', moat: '护城河', moatTrend: { widening: '变宽', stable: '持平', narrowing: '变窄', unclear: '看不清' },
    roicChart: 'ROIC、毛利率、营业利润率（%）', oe: '所有者盈余（最近财年，每股美元）', oeUsed: '估值采用',
    oeSteps: ['净利润', '折旧摊销', '维持性资本开支', '股票报酬', '默认值'],
    mgmt: '管理层与资本配置', dollar: '1 美元测试', retained: '留存利润', mcapGain: '市值增加',
    perDollar: (x) => `每留存 1 美元，市值增加 ${x} 美元`, noHistory: '没有历史价格（需要 IBKR），只列留存利润',
    assumptions: '关键假设', wrong: '出现这些说明看错了', sell: '卖出检查', redFlags: '财报红旗', sources: '资料来源',
    letters: '相关股东信', status: { ok: '否', warn: '留意', bad: '是' }, analyzed: '分析于',
    holdingsTitle: '我的持仓', holdingsSub: '来自 IBKR · 每只一条刻度尺，右边是卖出检查的建议', notAnalyzed: '还没分析',
    sayAnalyze: (t) => `对 AI 说「用巴菲特 skill 评估 ${t}」`, weight: '仓位', gain: '浮盈',
    action: { hold: '持有', review: '复核', trim: '考虑减仓', none: '—' }, noHoldings: '还没读取持仓。对 AI 说：', holdingsCmd: '用巴菲特 skill 看看我的持仓',
    adviceOnly: '只给建议，下单由你自己来。',
    screenTitle: '观察池', screenSub: '只看数字的快筛：越靠右生意越好，越靠下价格越便宜。点气泡看详情', noScreen: '还没筛过。对 AI 说：', screenCmd: '用巴菲特 skill 筛一下 KO PEP COST',
    quality: '生意质量', cheaper: '现价隐含增长（越低越便宜）', roic5: '5 年平均 ROIC', gmStd: '毛利率波动', de: '负债/权益',
    berkTitle: '伯克希尔 13F', berkSub: '每季度持仓和变化，来自 SEC EDGAR', noBerk: '还没取过 13F。对 AI 说：', berkCmd: '伯克希尔最近买了什么',
    top: '前 15 大持仓', changes: '这一季的变化', chg: { new: '新买入', added: '加仓', reduced: '减仓', sold: '清仓' }, period: '报告期', filed: '提交于',
    lettersTitle: '股东信', lettersSub: '按主题看巴菲特怎么说（大意，点链接看原文）；右边是公司库里用到这条的公司',
    paraphrase: '大意', usedBy: '用到这条：',
    bizTitle: '我的生意', bizSub: '用同一套问题看你自己的生意，只存在你自己的电脑上', noBiz: '还没有。对 AI 说：', bizCmd: '用巴菲特 skill 看看我的生意',
    weakest: '最弱的三处', answers: '问答',
    scoreNames: { competence: '说得清 10 年后', moat: '护城河', pricing_power: '定价权', capital_light: '轻资本', durability: '经得起变化' },
    alertsBanner: (n) => `今天有 ${n} 家进了买点区间`, built: '生成于', disclaimer: '研究工具，不是投资建议。数据来自 SEC 和 IBKR，判断来自 AI 和你。',
  },
  en: {
    nav: { home: 'Distance to buy', holdings: 'Holdings', screen: 'Watchlist', berkshire: 'Berkshire', letters: 'Letters', business: 'My business' },
    rate: 'Opportunity cost', verdict: { buy: 'Buy', wait: 'Wait for a better price', hard: 'Too hard', avoid: 'Avoid' },
    homeTitle: 'How far from the buy point', homeSub: 'Sorted by distance to the buy point · drag the opportunity cost and every ruler moves',
    noCompanies: 'The library is empty. Tell your AI:', example: 'Use the Buffett skill to evaluate Coca-Cola',
    atBuy: 'In buy zone', toFall: 'Needs to fall', notValued: 'Not valued', back: '← All',
    price: 'Price', value: 'Intrinsic value', margin: 'Margin of safety', implied: 'Implied growth', growth: '10-year growth',
    buy: 'Buy', sens: 'Sensitivity: growth × opportunity cost → margin of safety (click a cell to apply)', rateGrowth: 'Rate \\ growth',
    quick: 'Quick filter', competence: 'Circle of competence', moat: 'Moat', moatTrend: { widening: 'widening', stable: 'stable', narrowing: 'narrowing', unclear: 'unclear' },
    roicChart: 'ROIC, gross margin, operating margin (%)', oe: 'Owner earnings (last fiscal year, $/share)', oeUsed: 'Used in valuation',
    oeSteps: ['Net income', 'D&A', 'Maintenance capex', 'Stock comp', 'Default'],
    mgmt: 'Management and capital allocation', dollar: '$1 test', retained: 'Retained earnings', mcapGain: 'Market value added',
    perDollar: (x) => `Each retained dollar became $${x} of market value`, noHistory: 'No price history (needs IBKR); retained earnings only',
    assumptions: 'Key assumptions', wrong: 'Signs the thesis is wrong', sell: 'Sell checks', redFlags: 'Accounting red flags', sources: 'Sources',
    letters: 'From the letters', status: { ok: 'No', warn: 'Watch', bad: 'Yes' }, analyzed: 'Analyzed',
    holdingsTitle: 'Holdings', holdingsSub: 'From IBKR · one ruler per position, sell-check advice on the right', notAnalyzed: 'Not analyzed',
    sayAnalyze: (t) => `Tell your AI "Use the Buffett skill to evaluate ${t}"`, weight: 'Weight', gain: 'Gain',
    action: { hold: 'Hold', review: 'Review', trim: 'Consider trimming', none: '—' }, noHoldings: 'No holdings yet. Tell your AI:', holdingsCmd: 'Use the Buffett skill to check my holdings',
    adviceOnly: 'Advice only. You place any order yourself.',
    screenTitle: 'Watchlist', screenSub: 'Numbers-only screen: right = better business, lower = cheaper. Click a bubble for details', noScreen: 'Nothing screened yet. Tell your AI:', screenCmd: 'Use the Buffett skill to screen KO PEP COST',
    quality: 'Business quality', cheaper: 'Implied growth (lower = cheaper)', roic5: '5y avg ROIC', gmStd: 'Gross margin stdev', de: 'Debt/equity',
    berkTitle: 'Berkshire 13F', berkSub: 'Quarterly holdings and changes from SEC EDGAR', noBerk: 'No 13F data yet. Tell your AI:', berkCmd: 'What has Berkshire been buying?',
    top: 'Top 15 holdings', changes: 'Changes this quarter', chg: { new: 'New', added: 'Added', reduced: 'Reduced', sold: 'Sold' }, period: 'Period', filed: 'Filed',
    lettersTitle: 'Shareholder letters', lettersSub: 'What Buffett wrote, by topic (paraphrased; follow the link for the original). Companies in your library that use each idea are listed.',
    paraphrase: 'Paraphrase', usedBy: 'Used by:',
    bizTitle: 'My business', bizSub: 'The same questions, applied to your own business. Stored only on your computer.', noBiz: 'Nothing yet. Tell your AI:', bizCmd: 'Use the Buffett skill to look at my business',
    weakest: 'Three weakest points', answers: 'Answers',
    scoreNames: { competence: 'Clear 10 years out', moat: 'Moat', pricing_power: 'Pricing power', capital_light: 'Capital light', durability: 'Durability' },
    alertsBanner: (n) => `${n} companies are in the buy zone today`, built: 'Built', disclaimer: 'A research tool, not investment advice. Data from SEC and IBKR; judgments from the AI and you.',
  },
}[LANG];

const VTONE = { buy: 'good', wait: 'warn', hard: 'muted', avoid: 'bad' };
let rate = D.rate;
let rerender = () => {};
const app = document.getElementById('app');
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const pct = (x, d = 0) => (x == null || !isFinite(x) ? '—' : (x * 100).toFixed(d) + '%');
const money = (x) => (x == null || !isFinite(x) ? '—' : '$' + Number(x).toLocaleString('en-US', { maximumFractionDigits: x < 100 ? 2 : 0 }));
const big = (x) => (x == null ? '—' : Math.abs(x) >= 1e9 ? '$' + (x / 1e9).toFixed(1) + 'B' : '$' + (x / 1e6).toFixed(0) + 'M');
const byTicker = Object.fromEntries(D.companies.map((c) => [c.ticker, c]));
const lettersById = Object.fromEntries(D.letters.map((l) => [l.id, l]));

// Same formula as scripts/buffett_lens/valuation.py: 10 years of growth, then none.
function intrinsicValue(oe, g, r, years = 10) {
  let v = 0, cash = oe;
  for (let t = 1; t <= years; t++) { cash *= 1 + g; v += cash / Math.pow(1 + r, t); }
  return v + cash / r / Math.pow(1 + r, years);
}
function impliedGrowth(oe, price, r) {
  if (!(oe > 0) || !price) return null;
  let lo = -0.3, hi = 0.6;
  for (let i = 0; i < 80; i++) { const m = (lo + hi) / 2; intrinsicValue(oe, m, r) > price ? (hi = m) : (lo = m); }
  return (lo + hi) / 2;
}
const priceOf = (c) => c.price?.close ?? c.facts?.price?.close;
const valued = (c) => (c.verdict === 'buy' || c.verdict === 'wait') && c.valuation && priceOf(c);
const reqMargin = (c) => c.valuation?.required_margin ?? D.requiredMargin;
function buyDistance(c, g = c.valuation.growth, r = rate) {
  const buy = intrinsicValue(c.valuation.owner_earnings_per_share, g, r) * (1 - reqMargin(c));
  return priceOf(c) / buy - 1;
}

// ---------- charts ----------
function ruler(price, value, margin, w = 640, h = 70) {
  const pad = 20, buy = value * (1 - margin), max = Math.max(price, value) * 1.35;
  const x = (v) => pad + (Math.max(0, v) / max) * (w - pad * 2);
  return `<svg viewBox="0 0 ${w} ${h}" class="chart ruler">
    <rect x="${pad}" y="30" width="${w - pad * 2}" height="10" class="track"/>
    <rect x="${pad}" y="30" width="${Math.max(0, x(buy) - pad)}" height="10" class="zone"/>
    <line x1="${x(value)}" x2="${x(value)}" y1="22" y2="48" class="mark-value"/>
    <line x1="${x(buy)}" x2="${x(buy)}" y1="24" y2="46" class="mark-buy" stroke-dasharray="2 2"/>
    <text x="${x(value) + 6}" y="16" class="tick">${STR.value} ${money(value)}</text>
    <text x="${x(buy) - 6}" y="16" class="tick" text-anchor="end">${STR.buy} ${money(buy)}</text>
    <circle cx="${x(price)}" cy="35" r="8" class="mark-price"/>
    <text x="${x(price)}" y="64" class="tick strong" text-anchor="middle">${STR.price} ${money(price)}</text></svg>`;
}

function lineChart(years, series, w = 520, h = 190) {
  const pad = 30, vals = series.flatMap((s) => s.values).filter((v) => v != null && isFinite(v));
  if (!vals.length) return `<div class="sub">—</div>`;
  const min = Math.min(0, ...vals), max = Math.max(...vals) * 1.12 || 1, n = years.length;
  const x = (i) => pad + (i * (w - pad * 2)) / Math.max(1, n - 1), y = (v) => h - pad - ((v - min) / (max - min)) * (h - pad * 2);
  let s = `<svg viewBox="0 0 ${w} ${h}" class="chart">`;
  if (min < 0) s += `<line x1="${pad}" x2="${w - pad}" y1="${y(0)}" y2="${y(0)}" class="axis"/>`;
  s += `<text x="${x(0)}" y="${h - 8}" class="tick" text-anchor="middle">${years[0]}</text><text x="${x(n - 1)}" y="${h - 8}" class="tick" text-anchor="middle">${years[n - 1]}</text>`;
  series.forEach((se, k) => {
    const pts = se.values.map((v, i) => (v == null ? null : [x(i), y(v)])).filter(Boolean);
    if (!pts.length) return;
    s += `<path d="${pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ',' + p[1]).join(' ')}" class="series s${k}" pathLength="1"/>`;
    const last = pts[pts.length - 1], lv = se.values.filter((v) => v != null).pop();
    s += `<circle cx="${last[0]}" cy="${last[1]}" r="3.5" class="dot s${k}"/><text x="${last[0] - 6}" y="${last[1] - 8 - k * 12}" class="tick" text-anchor="end">${esc(se.label)} ${lv.toFixed(0)}</text>`;
  });
  return s + '</svg>';
}

function waterfall(steps, used, w = 520, h = 210) {
  const pad = 30, total = steps.reduce((a, s) => a + s[1], 0), n = steps.length + (used != null ? 2 : 1);
  let run = 0, peak = 0; steps.forEach((s) => { run += s[1]; peak = Math.max(peak, run); });
  const max = Math.max(peak, total, used || 0) * 1.18 || 1, colW = (w - pad * 2) / n, y = (v) => h - pad - (v / max) * (h - pad * 2 - 10);
  let s = `<svg viewBox="0 0 ${w} ${h}" class="chart">`; run = 0;
  const col = (i, top, bottom, cls, label, text, strong) => {
    s += `<rect x="${pad + i * colW + 6}" y="${Math.min(top, bottom)}" width="${colW - 12}" height="${Math.max(2, Math.abs(bottom - top))}" class="bar ${cls}" style="animation-delay:${i * 80}ms"/>`;
    s += `<text x="${pad + i * colW + colW / 2}" y="${Math.min(top, bottom) - 6}" class="tick ${strong ? 'strong' : ''}" text-anchor="middle">${text}</text>`;
    s += `<text x="${pad + i * colW + colW / 2}" y="${h - 8}" class="tick ${strong ? 'strong' : ''}" text-anchor="middle">${label}</text>`;
  };
  steps.forEach(([label, v], i) => { col(i, y(Math.max(run, run + v)), y(Math.min(run, run + v)), i === 0 ? 'base' : v >= 0 ? 'up' : 'down', label, (i && v > 0 ? '+' : '') + v.toFixed(2)); run += v; });
  col(steps.length, y(total), y(0), 'total', STR.oeSteps[4], total.toFixed(2), true);
  if (used != null) col(steps.length + 1, y(used), y(0), 'alt', STR.oeUsed, used.toFixed(2), true);
  return s + '</svg>';
}

function bubbles(points, xLabel, yLabel, w = 900, h = 420) {
  const pad = 46, ys = points.map((p) => p.y), yMin = Math.min(-0.05, ...ys), yMax = Math.max(0.15, ...ys);
  const x = (v) => pad + (v / 100) * (w - pad * 2), y = (v) => pad + ((v - yMin) / (yMax - yMin)) * (h - pad * 2);
  let s = `<svg viewBox="0 0 ${w} ${h}" class="chart matrix"><rect x="${x(60)}" y="${pad}" width="${x(100) - x(60)}" height="${y(Math.min(0.03, yMax)) - pad}" class="quad"/>
    <line x1="${pad}" x2="${w - pad}" y1="${h - pad}" y2="${h - pad}" class="axis"/><line x1="${pad}" x2="${pad}" y1="${pad}" y2="${h - pad}" class="axis"/>
    <text x="${w - pad}" y="${h - 14}" class="tick" text-anchor="end">${xLabel} →</text><text x="${pad}" y="${pad - 14}" class="tick">↓ ${yLabel}</text>
    <text x="${pad - 6}" y="${y(yMin) + 4}" class="tick" text-anchor="end">${pct(yMin)}</text><text x="${pad - 6}" y="${y(yMax) + 4}" class="tick" text-anchor="end">${pct(yMax)}</text>`;
  points.forEach((p, i) => {
    s += `<g class="pt tone-${p.tone}" data-t="${p.ticker}" style="animation-delay:${i * 50}ms"><circle cx="${x(p.x)}" cy="${y(p.y)}" r="${p.r || 16}"/><text x="${x(p.x)}" y="${y(p.y) + 4}" text-anchor="middle">${p.ticker}</text></g>`;
  });
  return s + '</svg>';
}

// ---------- shared pieces ----------
function empty(msg, cmd) { return `<div class="empty">${msg}<br><br><code>${esc(cmd)}</code></div>`; }

function rulerRow(c, extra = '', i = 0) {
  const name = `<div class="name"><b>${c.ticker}</b> <span class="sub">${esc(c.name || '')}</span>${extra}</div>`;
  if (!valued(c)) {
    return `<div class="row" data-t="${c.ticker}" style="animation-delay:${i * 50}ms">${name}<div class="sub">${c.verdict ? STR.verdict[c.verdict] + ' · ' + STR.notValued : STR.notAnalyzed}</div>
      <div class="dist"><span class="tone-${VTONE[c.verdict] || 'muted'}">${c.verdict ? STR.verdict[c.verdict] : '—'}</span></div></div>`;
  }
  const v = c.valuation, value = intrinsicValue(v.owner_earnings_per_share, v.growth, rate), d = buyDistance(c);
  return `<div class="row" data-t="${c.ticker}" style="animation-delay:${i * 50}ms">${name}<div>${ruler(priceOf(c), value, reqMargin(c))}</div>
    <div class="dist"><b class="${d <= 0 ? 'tone-good' : d < 0.25 ? 'tone-warn' : 'tone-bad'}">${d <= 0 ? STR.atBuy : STR.toFall + ' ' + pct(d / (1 + d))}</b>
    <span class="sub">${STR.verdict[c.verdict]}</span></div></div>`;
}

function bindRows() { app.querySelectorAll('[data-t]').forEach((el) => (el.onclick = () => { if (byTicker[el.dataset.t]) location.hash = 'company/' + el.dataset.t; })); }

// ---------- pages ----------
function pageHome() {
  if (!D.companies.length) { app.innerHTML = `<h1>${STR.homeTitle}</h1>` + empty(STR.noCompanies, STR.example); return; }
  rerender = () => {
    const list = [...D.companies].sort((a, b) => (valued(b) - valued(a)) || (valued(a) ? buyDistance(a) - buyDistance(b) : 0));
    const zone = list.filter((c) => valued(c) && buyDistance(c) <= 0);
    app.innerHTML = `<h1>${STR.homeTitle}</h1><div class="sub">${STR.homeSub}</div>
      ${zone.length ? `<div class="banner">${STR.alertsBanner(zone.length)}：${zone.map((c) => c.ticker).join('、')}</div>` : ''}
      <div style="margin-top:12px">${list.map((c, i) => rulerRow(c, '', i)).join('')}</div>`;
    bindRows();
  };
  rerender();
}

function factsSeries(c, key) { const f = c.facts; return f ? f.years.map((y) => f.derived[y]?.[key]) : []; }

function dollarTest(c) {
  const f = c.facts; if (!f) return '<div class="sub">—</div>';
  const h = f.price_history, shares = f.series.shares || {};
  // Start from the first fiscal year that has both a share count and a price, so the two bars cover the same span.
  const pAt = (yr) => { const row = h?.find((r) => r[0].startsWith(yr)); return row ? row[1] : null; };
  const y0 = f.years.find((y) => shares[y] && pAt(y) != null) || f.years[0], y1 = f.years[f.years.length - 1];
  const retained = f.years.filter((y) => y >= y0).reduce((a, y) => a + (f.derived[y]?.retained || 0), 0);
  let gain = null;
  if (h && h.length > 2 && shares[y0] && shares[y1] && pAt(y0) != null) {
    gain = h[h.length - 1][1] * shares[y1] - pAt(y0) * shares[y0];
  }
  const w = 420, hh = 170, pad = 26, max = Math.max(retained, gain || 0, 1) * 1.15, yy = (v) => hh - pad - (Math.max(v, 0) / max) * (hh - pad * 2);
  let s = `<svg viewBox="0 0 ${w} ${hh}" class="chart"><rect x="80" y="${yy(retained)}" width="80" height="${hh - pad - yy(retained)}" class="bar base"/>
    <text x="120" y="${hh - 6}" class="tick" text-anchor="middle">${STR.retained} ${big(retained)}</text>`;
  if (gain != null) {
    s += `<rect x="250" y="${yy(gain)}" width="80" height="${Math.max(2, hh - pad - yy(gain))}" class="bar ${gain >= retained ? 'up' : 'down'}"/>
      <text x="290" y="${hh - 6}" class="tick" text-anchor="middle">${STR.mcapGain} ${big(gain)}</text>
      <text x="${w / 2}" y="14" class="tick strong" text-anchor="middle">${STR.perDollar(retained > 0 ? (gain / retained).toFixed(1) : '—')}（${y0}–${y1}）</text>`;
  } else s += `<text x="${w / 2}" y="14" class="tick" text-anchor="middle">${STR.noHistory}</text>`;
  return s + '</svg>';
}

function oeSteps(c) {
  const f = c.facts; if (!f) return null;
  const y = f.years[f.years.length - 1], s = f.series, sh = s.shares?.[y];
  if (!sh || s.net_income?.[y] == null) return null;
  const da = s.depreciation?.[y] || 0, capex = s.capex?.[y], maint = capex != null ? Math.min(capex, da || capex) : 0;
  return [[STR.oeSteps[0], s.net_income[y] / sh], [STR.oeSteps[1], da / sh], [STR.oeSteps[2], -maint / sh], [STR.oeSteps[3], -(s.sbc?.[y] || 0) / sh]];
}

function pageCompany(t) {
  const c = byTicker[t]; if (!c) return pageHome();
  const v = c.valuation, f = c.facts;
  let g = v?.growth ?? 0.05;
  const letterRefs = (c.letter_refs || []).map((id) => lettersById[id]).filter(Boolean);
  const steps = oeSteps(c);
  app.innerHTML = `<a href="#home" class="sub" style="text-decoration:none">${STR.back}</a>
    <h1 style="margin-top:8px">${esc(c.name || c.ticker)} ${c.ticker} <span class="badge tone-${VTONE[c.verdict]}">${STR.verdict[c.verdict]}</span></h1>
    <div class="sub">${esc(c.summary)} · ${STR.analyzed} ${c.analyzed}</div>
    ${valued(c) ? `<div class="hero"><div class="kpis"><div><small>${STR.price}</small><span>${money(priceOf(c))}</span></div><div><small>${STR.value}</small><span id="kv"></span></div>
      <div><small>${STR.margin}</small><span id="km"></span></div><div><small>${STR.implied}</small><span id="ki"></span></div></div>
      <div id="ruler"></div><div class="slider"><span>${STR.growth}</span><input id="g" type="range" min="-0.05" max="0.2" step="0.005" value="${g}"><b id="gv"></b></div>
      <div class="sub" style="margin-top:12px">${STR.sens}</div><table class="heat" id="heat"></table></div>` : ''}
    <details open><summary>${STR.quick} ${(c.quick_filter || []).filter((q) => q.pass).length}/8 · ${STR.competence}</summary><div>
      ${c.competence ? `<p>${esc(c.competence)}</p>` : ''}<ul class="qf">${(c.quick_filter || []).map((q) => `<li class="${q.pass ? 'yes' : 'no'}">${q.pass ? '✓' : '✗'} ${esc(q.q)}${q.note ? `<small>${esc(q.note)}</small>` : ''}</li>`).join('')}</ul></div></details>
    <details open><summary>${STR.moat}</summary><div class="two"><div>${f ? lineChart(f.years, [
      { label: 'ROIC', values: factsSeries(c, 'roic').map((x) => (x == null ? null : x * 100)) },
      { label: LANG === 'zh' ? '毛利率' : 'Gross', values: factsSeries(c, 'gross_margin').map((x) => (x == null ? null : x * 100)) },
      { label: LANG === 'zh' ? '营业利润率' : 'Operating', values: factsSeries(c, 'operating_margin').map((x) => (x == null ? null : x * 100)) }]) : ''}
      <div class="sub" style="text-align:center">${STR.roicChart}</div></div>
      <div>${(c.moats || []).map((m) => `<div class="card" style="margin-bottom:8px"><b>${esc(m.type)}</b> · ${esc(m.strength || '')} · <span class="${m.trend === 'narrowing' ? 'tone-bad' : m.trend === 'widening' ? 'tone-good' : 'tone-muted'}">${STR.moatTrend[m.trend] || ''}</span><div class="sub">${esc(m.evidence || '')}</div></div>`).join('')}</div></div></details>
    <details ${steps ? 'open' : ''}><summary>${STR.oe}</summary><div>${steps ? waterfall(steps, v?.owner_earnings_per_share) : '—'}
      ${v?.maintenance_capex_note ? `<p class="sub">${esc(v.maintenance_capex_note)}</p>` : ''}</div></details>
    <details open><summary>${STR.mgmt}</summary><div class="two"><div>${dollarTest(c)}<div class="sub" style="text-align:center">${STR.dollar}</div></div>
      <div>${['integrity', 'capital_allocation', 'buybacks', 'compensation'].filter((k) => c.management?.[k]).map((k) => `<p>${esc(c.management[k])}</p>`).join('')}</div></div></details>
    <details open><summary>${STR.assumptions} · ${STR.wrong} · ${STR.sell}</summary><div class="three">
      <div class="card"><h3>${STR.assumptions}</h3><ol>${(c.assumptions || []).map((a) => `<li>${esc(a)}</li>`).join('') || '<li>—</li>'}</ol></div>
      <div class="card"><h3>${STR.wrong}</h3><ol>${(c.wrong_signals || []).map((a) => `<li class="tone-bad">${esc(a)}</li>`).join('') || '<li>—</li>'}</ol></div>
      <div class="card"><h3>${STR.sell}</h3>${(c.sell_checks || []).map((s) => `<div>${esc(s.item)} <b class="tone-${s.status === 'ok' ? 'good' : s.status}">${STR.status[s.status]}</b>${s.note ? `<div class="sub">${esc(s.note)}</div>` : ''}</div>`).join('') || '—'}</div></div></details>
    ${(c.red_flags || []).length ? `<details><summary>${STR.redFlags}</summary><div><ul>${c.red_flags.map((r) => `<li>${esc(r)}</li>`).join('')}</ul></div></details>` : ''}
    ${letterRefs.length ? `<details><summary>${STR.letters}</summary><div>${letterRefs.map((l) => `<div class="quote"><b>${esc(l[LANG])}</b><br><a href="${l.url}" target="_blank" rel="noopener">${l.year} · ${STR.paraphrase} ↗</a></div>`).join('')}</div></details>` : ''}
    ${(c.sources || []).length ? `<details><summary>${STR.sources}</summary><div><ul>${c.sources.map((s) => `<li><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.label)}</a></li>`).join('')}</ul></div></details>` : ''}`;
  if (!valued(c)) { rerender = () => {}; return; }
  rerender = () => {
    const oe = v.owner_earnings_per_share, value = intrinsicValue(oe, g, rate), m = 1 - priceOf(c) / value;
    document.getElementById('kv').textContent = money(value);
    const km = document.getElementById('km'); km.textContent = pct(m); km.className = m > 0.25 ? 'tone-good' : m > 0 ? 'tone-warn' : 'tone-bad';
    document.getElementById('ki').textContent = pct(impliedGrowth(oe, priceOf(c), rate), 1);
    document.getElementById('ruler').innerHTML = ruler(priceOf(c), value, reqMargin(c), 900, 76);
    document.getElementById('gv').textContent = pct(g, 1);
    const gs = [-0.02, 0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.12], rs = [0.04, 0.05, 0.06, 0.08, 0.1];
    document.getElementById('heat').innerHTML = `<tr><th>${STR.rateGrowth}</th>${gs.map((x) => `<th>${pct(x)}</th>`).join('')}</tr>` + rs.map((rr) => `<tr><th>${pct(rr)}</th>${gs.map((gg) => {
      const mm = 1 - priceOf(c) / intrinsicValue(oe, gg, rr), a = Math.min(0.85, Math.abs(mm));
      const cur = Math.abs(gg - g) < 0.011 && Math.abs(rr - rate) < 0.006;
      return `<td data-g="${gg}" data-r="${rr}" class="${cur ? 'cur' : ''}" style="background:${mm > 0 ? `rgba(63,185,80,${a})` : `rgba(248,81,73,${a})`}">${pct(mm)}</td>`; }).join('')}</tr>`).join('');
    document.querySelectorAll('#heat td').forEach((td) => (td.onclick = () => { g = +td.dataset.g; setRate(+td.dataset.r); document.getElementById('g').value = g; }));
  };
  document.getElementById('g').oninput = (e) => { g = +e.target.value; rerender(); };
  rerender();
}

function holdingAction(c) {
  if (!c || !c.sell_checks?.length) return 'none';
  const bad = c.sell_checks.filter((s) => s.status === 'bad').length, warn = c.sell_checks.filter((s) => s.status === 'warn').length;
  return bad ? 'trim' : warn >= 2 ? 'review' : 'hold';
}

function pageHoldings() {
  const H = D.holdings;
  if (!H?.positions?.length) { app.innerHTML = `<h1>${STR.holdingsTitle}</h1>` + empty(STR.noHoldings, STR.holdingsCmd); return; }
  const total = H.positions.reduce((a, p) => a + (p.price || p.avg_cost) * p.shares, 0);
  rerender = () => {
    app.innerHTML = `<h1>${STR.holdingsTitle}</h1><div class="sub">${STR.holdingsSub} · ${H.date}</div><div style="margin-top:12px">${H.positions.map((p, i) => {
      const c = byTicker[p.ticker], act = holdingAction(c), tone = { trim: 'bad', review: 'warn', hold: 'good', none: 'muted' }[act];
      const extra = `<div class="sub" style="font-size:12px">${STR.weight} ${pct(((p.price || p.avg_cost) * p.shares) / total)} · ${STR.gain} ${p.price ? pct(p.price / p.avg_cost - 1) : '—'}</div>
        <span class="badge tone-${tone}" style="margin-left:0">${STR.action[act]}</span>${c ? '' : `<div class="sub" style="font-size:12px">${STR.sayAnalyze(p.ticker)}</div>`}`;
      return rulerRow(c || { ticker: p.ticker, name: '', price: { close: p.price } }, extra, i); }).join('')}</div><p class="sub">${STR.adviceOnly}</p>`;
    bindRows();
  };
  rerender();
}

function pageScreen() {
  const S = D.screen; rerender = () => {};
  if (!S?.rows?.length) { app.innerHTML = `<h1>${STR.screenTitle}</h1>` + empty(STR.noScreen, STR.screenCmd); return; }
  const pts = S.rows.filter((r) => r.implied_growth != null).map((r) => ({ ticker: r.ticker, x: r.quality_score, y: r.implied_growth,
    tone: r.quality_score >= 60 && r.implied_growth < 0.05 ? 'good' : r.quality_score >= 60 ? 'warn' : 'muted', r: 18 }));
  app.innerHTML = `<h1>${STR.screenTitle}</h1><div class="sub">${STR.screenSub} · ${S.date}</div>
    ${pts.length ? `<div class="hero">${bubbles(pts, STR.quality, STR.cheaper)}</div>` : ''}
    <table class="list" style="margin-top:16px"><tr><th>Ticker</th><th class="num">${STR.quality}</th><th class="num">${STR.roic5}</th><th class="num">${STR.gmStd}</th><th class="num">${STR.de}</th><th class="num">${STR.price}</th><th class="num">${STR.implied}</th><th></th></tr>
    ${S.rows.map((r) => `<tr class="click" data-t="${r.ticker}"><td><b>${r.ticker}</b> <span class="sub">${esc(r.name)}</span></td><td class="num">${r.quality_score}</td><td class="num">${pct(r.roic_avg_5y)}</td>
      <td class="num">${pct(r.gross_margin_stdev_5y, 1)}</td><td class="num">${r.debt_to_equity ?? '—'}</td><td class="num">${money(r.price)}</td><td class="num">${pct(r.implied_growth, 1)}</td>
      <td>${byTicker[r.ticker] ? `<span class="badge tone-${VTONE[byTicker[r.ticker].verdict]}">${STR.verdict[byTicker[r.ticker].verdict]}</span>` : ''}</td></tr>`).join('')}</table>`;
  bindRows();
}

function pageBerkshire() {
  const B = D.berkshire; rerender = () => {};
  if (!B?.quarters?.length) { app.innerHTML = `<h1>${STR.berkTitle}</h1>` + empty(STR.noBerk, STR.berkCmd); return; }
  const qs = B.quarters, last = qs[qs.length - 1], top = last.holdings.slice(0, 15), max = top[0]?.value || 1;
  const sharesOver = (h) => qs.map((q) => q.holdings.find((x) => x.issuer === h.issuer && x.class === h.class)?.shares ?? 0);
  const spark = (vals) => { const m = Math.max(...vals) || 1; return `<svg viewBox="0 0 100 20" class="chart" style="width:100px;display:inline-block"><path d="${vals.map((v, i) => (i ? 'L' : 'M') + (i * 100) / Math.max(1, vals.length - 1) + ',' + (18 - (v / m) * 16)).join(' ')}" class="series s0" pathLength="1"/></svg>`; };
  app.innerHTML = `<h1>${STR.berkTitle}</h1><div class="sub">${STR.berkSub} · ${STR.period} ${last.period} · ${STR.filed} ${last.filed}</div>
    <h2>${STR.changes}</h2><div class="timeline">${qs.slice(1).reverse().map((q) => `<div class="card"><h3>${q.period}</h3>${(q.changes || []).map((ch) => `<div class="chg-${ch.change}">${STR.chg[ch.change]} · ${esc(ch.issuer)}${ch.pct ? ' ' + pct(ch.pct) : ''}</div>`).join('') || '<span class="sub">—</span>'}</div>`).join('')}</div>
    <h2>${STR.top}</h2>${top.map((h) => `<div class="hbar"><span>${esc(h.issuer)} <span class="sub">${esc(h.class)}</span></span><span><i style="width:${(h.value / max) * 100}%"></i></span><span class="num">${big(h.value)} ${spark(sharesOver(h))}</span></div>`).join('')}`;
}

function pageLetters(topic) {
  rerender = () => {};
  const topics = [...new Set(D.letters.map((l) => l.topic))];
  const cur = topic && topics.includes(topic) ? topic : null;
  const used = (id) => D.companies.filter((c) => (c.letter_refs || []).includes(id));
  app.innerHTML = `<h1>${STR.lettersTitle}</h1><div class="sub">${STR.lettersSub}</div>
    <div class="chips"><button data-topic="" class="${cur ? '' : 'on'}">${LANG === 'zh' ? '全部' : 'All'}</button>${topics.map((t) => `<button data-topic="${t}" class="${t === cur ? 'on' : ''}">${esc(D.letters.find((l) => l.topic === t)[`topic_${LANG}`] || t)}</button>`).join('')}</div>
    ${D.letters.filter((l) => !cur || l.topic === cur).map((l) => `<div class="quote"><b>${esc(l[LANG])}</b><br><a href="${l.url}" target="_blank" rel="noopener">${l.year} · ${STR.paraphrase} ↗</a>
      ${used(l.id).length ? ` · ${STR.usedBy} ${used(l.id).map((c) => `<a href="#company/${c.ticker}">${c.ticker}</a>`).join(' ')}` : ''}</div>`).join('')}`;
  app.querySelectorAll('[data-topic]').forEach((b) => (b.onclick = () => (location.hash = b.dataset.topic ? 'letters/' + b.dataset.topic : 'letters')));
}

function pageBusiness() {
  rerender = () => {};
  if (!D.businesses.length) { app.innerHTML = `<h1>${STR.bizTitle}</h1>` + empty(STR.noBiz, STR.bizCmd); return; }
  app.innerHTML = `<h1>${STR.bizTitle}</h1><div class="sub">${STR.bizSub}</div>${D.businesses.map((b) => `<div class="hero"><h2 style="margin-top:0">${esc(b.name)} <span class="sub">${b.analyzed}</span></h2>
    <div class="two"><div>${Object.entries(b.scores).map(([k, v]) => `<div class="score"><span>${STR.scoreNames[k] || esc(k)}</span><span><i style="width:${v * 20}%"></i></span><b>${v}</b></div>`).join('')}
      <h3>${STR.weakest}</h3><ol>${b.weakest.map((w) => `<li class="tone-warn">${esc(w)}</li>`).join('')}</ol></div>
    <div><h3>${STR.answers}</h3>${b.answers.map((a) => `<p><b>${esc(a.q)}</b><br><span class="sub">${esc(a.a)}</span></p>`).join('')}</div></div></div>`).join('')}`;
}

// ---------- chrome ----------
function setRate(r) {
  rate = r; document.getElementById('rate').value = r; document.getElementById('rateV').textContent = pct(r, 2); rerender();
}
document.getElementById('rateLabel').textContent = STR.rate;
document.getElementById('rate').oninput = (e) => setRate(+e.target.value);
document.getElementById('nav').innerHTML = Object.entries(STR.nav).map(([k, v]) => `<a href="#${k}" data-r="${k}">${v}</a>`).join('');
document.getElementById('foot').textContent = `${STR.disclaimer} ${STR.built} ${D.built}`;
document.documentElement.lang = LANG === 'zh' ? 'zh-CN' : 'en';

function route() {
  const [r, arg] = (location.hash.slice(1) || 'home').split('/');
  document.querySelectorAll('nav a').forEach((a) => a.classList.toggle('on', a.dataset.r === r || (r === 'company' && a.dataset.r === 'home')));
  document.querySelector('.global').style.visibility = ['home', 'company', 'holdings'].includes(r) ? 'visible' : 'hidden';
  app.style.animation = 'none'; void app.offsetHeight; app.style.animation = '';
  ({ home: pageHome, company: () => pageCompany(arg), holdings: pageHoldings, screen: pageScreen, berkshire: pageBerkshire, letters: () => pageLetters(arg), business: pageBusiness }[r] || pageHome)();
  window.scrollTo({ top: 0 });
}
window.addEventListener('hashchange', route);
setRate(rate);
route();
