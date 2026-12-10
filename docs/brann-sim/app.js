const nb = d3.formatLocale({ decimal: ',', thousands: ' ', grouping: [3], currency: ['', ' kr'] });
const int = nb.format(',');
const pct1 = (v) => nb.format('.1f')(v * 100) + ' %';
const pct = (v) => (v >= 0.995 && v < 1 ? '>99' : v > 0 && v < 0.005 ? '<1' : nb.format('.1f')(v * 100).replace(/,0$/, '')) + ' %';
const dec = (v) => nb.format('.2~f')(v);
const sgn = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + nb.format('.2~f')(Math.abs(v));
const ZONE = { 'Round of 16': 'Åttedelsfinale', 'Play-off': 'Playoff', 'Out': 'Ute' };
const RES = { Win: 'Seier', Draw: 'Uavgjort', Loss: 'Tap' };
const FIX = { 'Brann vs Braga': 'Brann–Braga', 'Gent vs Brann': 'Gent–Brann' };
const NAMES = { Copenhagen: 'København', 'Red Star Belgrade': 'Røde Stjerne', 'Heart of Midlothian': 'Hearts' };
const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

let D;

function fillValues() {
  const sum = Object.fromEntries(D.summary.map((r) => [r.metric, r]));
  const cut = Object.fromEntries(D.cutline_summary.map((r) => [r.cut, r]));
  document.querySelectorAll('[data-v]').forEach((el) => {
    const [kind, key, field] = el.dataset.v.split('.');
    const r = kind === 'summary' ? sum[key] : cut[key];
    const v = r ? r[field] : null;
    if (v == null) return;
    el.textContent = field === 'share' ? pct1(v) : field === 'sims' ? int(v) : field.endsWith('gd') ? sgn(v) : dec(v);
  });
}

function bars(el, data, xKey, yKey, colorOf, lines, xLabel) {
  el.replaceChildren();
  const W = el.clientWidth || 300, H = 220, m = { t: 10, r: 8, b: 34, l: 42 };
  const x = d3.scaleBand().domain(data.map((d) => d[xKey])).range([m.l, W - m.r]).padding(0.15);
  const y = d3.scaleLinear().domain([0, d3.max(data, (d) => d[yKey]) || 1]).nice().range([H - m.b, m.t]);
  const svg = d3.select(el).append('svg').attr('width', W).attr('height', H).attr('aria-hidden', 'true');
  svg.append('g').attr('class', 'grid').attr('transform', `translate(${m.l},0)`)
    .call(d3.axisLeft(y).ticks(4).tickFormat((v) => nb.format('.0f')(v * 100) + ' %').tickSize(-(W - m.l - m.r)))
    .call((g) => g.select('.domain').remove());
  const every = Math.ceil(data.length / Math.max(1, Math.floor((W - m.l - m.r) / 22)));
  svg.append('g').attr('class', 'axis').attr('transform', `translate(0,${H - m.b})`)
    .call(d3.axisBottom(x).tickValues(x.domain().filter((_, i) => i % every === 0)).tickSizeOuter(0));
  svg.append('text').attr('x', (W + m.l) / 2).attr('y', H - 4).attr('text-anchor', 'middle').text(xLabel);
  const tip = document.createElement('div'); tip.className = 'tip'; tip.hidden = true; el.appendChild(tip);
  const show = (ev, d) => {
    tip.replaceChildren(...lines(d).map((l) => { const e = document.createElement('div'); e.textContent = l; return e; }));
    tip.hidden = false;
    const b = el.getBoundingClientRect(); let px = ev.clientX - b.left + 12;
    if (px + tip.offsetWidth > el.clientWidth) px = ev.clientX - b.left - tip.offsetWidth - 12;
    tip.style.left = Math.max(0, px) + 'px'; tip.style.top = Math.max(0, ev.clientY - b.top - 10) + 'px';
  };
  svg.append('g').selectAll('rect').data(data).join('rect')
    .attr('x', (d) => x(d[xKey])).attr('width', x.bandwidth())
    .attr('y', (d) => y(d[yKey])).attr('height', (d) => y(0) - y(d[yKey]))
    .attr('rx', 2).style('fill', colorOf)
    .on('pointermove pointerdown', show).on('pointerleave', () => { tip.hidden = true; });
}

function drawCharts() {
  for (const cut of [8, 24]) {
    const rows = D.cutlines.filter((d) => d.cut === cut);
    const all = d3.range(d3.min(rows, (d) => d.pts), d3.max(rows, (d) => d.pts) + 1)
      .map((p) => rows.find((d) => d.pts === p) || { pts: p, share: 0, sims: 0, avg_gd: null });
    bars(document.getElementById('cut' + cut), all, 'pts', 'share', () => css(cut === 8 ? '--c1' : '--c2'),
      (d) => [`${d.pts} poeng på ${cut}. plass`, `${int(d.sims)} simuleringer (${pct1(d.share)})`, d.avg_gd == null ? '' : `snitt målforskjell ${sgn(d.avg_gd)}`].filter(Boolean),
      `Poeng for laget på ${cut}. plass`);
  }
  const col = { 'Round of 16': css('--c1'), 'Play-off': css('--c2'), 'Out': css('--bad') };
  bars(document.getElementById('poschart'), D.positions, 'position', 'share', (d) => col[d.zone],
    (d) => [`Brann på ${d.position}. plass`, `${int(d.sims)} simuleringer (${pct1(d.share)})`, ZONE[d.zone]],
    'Sluttplassering');
}

function fillTable(id, rows, cols, cls) {
  const tb = document.getElementById(id);
  tb.replaceChildren();
  rows.forEach((d) => {
    const tr = tb.insertRow(); if (cls) tr.className = cls(d);
    cols.forEach(([f, fmt, num]) => { const td = tr.insertCell(); td.textContent = fmt ? fmt(d[f], d) : d[f]; if (num) td.className = 'n'; });
  });
}

function fillTables() {
  fillTable('combos', D.combos, [['vs_braga', (v) => RES[v]], ['at_gent', (v) => RES[v]], ['final_pts', null, 1], ['share', pct1, 1], ['top8_rate', pct, 1], ['top24_rate', pct, 1]]);
  const dato = (v) => d3.utcFormat('%-d. %b %Y')(new Date(v)).replace('Dec', 'des.');
  fillTable('model', D.model, [['fixture', (v) => FIX[v] || v], ['date', dato], ['home_rating', (v) => nb.format('.1f')(v), 1], ['away_rating', (v) => nb.format('.1f')(v), 1], ['home_xg', (v) => nb.format('.2f')(v), 1], ['away_xg', (v) => nb.format('.2f')(v), 1]]);
  fillTable('teams', D.teams, [['name', (v) => NAMES[v] || v], ['rating', (v) => nb.format('.1f')(v), 1], ['pts', null, 1], ['gd', sgn, 1], ['top8_rate', pct, 1], ['top24_rate', pct, 1]], (d) => (d.code === 'SKB' ? 'me' : ''));
}

fetch('data.json').then((r) => r.json()).then((data) => {
  D = data;
  fillValues(); fillTables(); drawCharts();
  let w = window.innerWidth;
  window.addEventListener('resize', () => { if (window.innerWidth !== w) { w = window.innerWidth; drawCharts(); } });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', drawCharts);
}).catch(() => {
  document.querySelectorAll('.chart').forEach((el) => { el.textContent = 'Kunne ikke laste data.'; });
});
