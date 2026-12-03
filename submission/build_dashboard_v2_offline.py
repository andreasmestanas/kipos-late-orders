"""Builds the offline copy of the v2 dashboard: one HTML file that opens with a double-click.

It reuses the v1 offline copy's page style and its built-in d3 chart library, and builds in the
14 summary tables from submission/dashboard_data_v2/ (counts only, no customer details).
Run from the project folder:  python3 -B -I submission/build_dashboard_v2_offline.py
"""
import json
import pathlib
import re

SUB = pathlib.Path("submission")
v1 = (SUB / "Kipos_Team3_Dashboard_v1.html").read_text(encoding="utf-8")
head = v1[: v1.index('<div class="k-page">')]
d3 = re.search(r"<script>(// https://d3js\.org.*?)</script>", v1, re.S).group(1)

names = ["facts", "periods", "weekly", "groups", "causes", "courier", "backlog", "whatif",
         "money", "options", "year1", "packages", "van", "addon"]
data = {n: json.loads((SUB / "dashboard_data_v2" / f"{n}.json").read_text(encoding="utf-8"))["rows"] for n in names}

head = head.replace("<title>Kipos Home late orders</title>", "<title>Kipos Home late orders (version 2)</title>")
# Chart colours checked with the dataviz palette validator (light and dark): blue = normal weeks, orange = sale.
head = head.replace("</style></head>", ":root{--k-normal:#2b6cb0;--k-sale:#c8590e}@media (prefers-color-scheme:dark){:root{--k-normal:#4f8fd6;--k-sale:#d8732f}}\n"
                    ".k-legend{display:flex;gap:14px;font-size:var(--cds-font-size-caption);color:var(--color-fg-muted)}.k-legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}\n"
                    "</style></head>", 1)

BODY = r"""
<div class="k-page">
  <header class="k-head" id="summary">
    <h1 class="k-title">Kipos Home late orders</h1>
    <p class="k-lead">In normal weeks about 1 in 5 orders breaks the 1–2 working day promise. Three low-cost changes would cut October's 19.9% to 14.4%. In the Black Week sale, more than half of all orders were late, mostly because the couriers could not keep up.</p>
    <p class="k-meta">Team 3, ΔΕΔ347 · Version 2 (final), 4 December 2026 · Data: 1 Sep to 2 Dec 2026, taken 3 Dec · Offline copy</p>
  </header>

  <section class="k-cards" aria-label="Headline figures">
    <article class="k-card"><p class="k-label">Late share, October</p><p class="k-big">19.9%</p><p class="k-note">239 of 1,203 delivered orders. Normal weeks overall: 21.7% late or overdue</p></article>
    <article class="k-card"><p class="k-label">Black Week sale, late or overdue</p><p class="k-big k-bad">52.1%</p><p class="k-note">579 of 1,111 orders that were due. About 53% counting split orders by their last box</p></article>
    <article class="k-card"><p class="k-label">Fewer late orders a month with Stage 1</p><p class="k-big">about 65</p><p class="k-note">Likely 47 to 85, in normal weeks</p></article>
    <article class="k-card"><p class="k-label">Stage 1 gain, year 1</p><p class="k-big">+€924</p><p class="k-note">Likely €248 to €1,686. Costs about €27.50 a month</p></article>
  </section>

  <section class="k-panel">
    <h2>Late or overdue share by week the order was placed</h2>
    <div class="k-legend"><span><i style="background:var(--k-normal)"></i>Normal week</span><span><i style="background:var(--k-sale)"></i>Sale week</span></div>
    <div class="k-chart" id="c-weekly"></div>
    <p class="k-note">Weeks start on Monday; the first week starts on 1 September. Overdue = past the due date and still not delivered on 3 December. The last bar is the week of 23–29 Nov; the whole sale (23–30 Nov) is 52.1%.</p>
  </section>

  <section class="k-panel">
    <h2>Every period</h2>
    <div class="k-scroll"><table class="k-table" id="t-periods"></table></div>
  </section>

  <div class="k-grid">
    <section class="k-panel">
      <h2>Late or overdue share by order type</h2>
      <div class="k-legend"><span><i style="background:var(--k-normal)"></i>Normal weeks (1 Sep–18 Nov)</span><span><i style="background:var(--k-sale)"></i>Sale (23–30 Nov)</span></div>
      <div class="k-chart" id="c-groups"></div>
      <p class="k-note">Orders with a big item are counted under Big item, whatever the payment method.</p>
    </section>
    <section class="k-panel">
      <h2>Why October's orders were late</h2>
      <div class="k-chart" id="c-causes"></div>
      <p class="k-note">Share of late orders. When an order had several causes, its credit is split between them.</p>
    </section>
  </div>

  <div class="k-grid">
    <section class="k-panel">
      <h2>Parcels out for delivery the working day after pickup</h2>
      <div class="k-legend"><span><i style="background:var(--k-normal)"></i>Before the sale</span><span><i style="background:var(--k-sale)"></i>Sale and after</span></div>
      <div class="k-chart" id="c-courier"></div>
      <p class="k-note">No big items. 1 December was still partial when the data was taken.</p>
    </section>
    <section class="k-panel">
      <h2>Akti's extra pile of waiting parcels</h2>
      <div class="k-legend"><span><i style="background:var(--k-normal)"></i>Normal day</span><span><i style="background:var(--k-sale)"></i>Sale and after</span></div>
      <div class="k-chart" id="c-backlog"></div>
      <p class="k-note">Parcels waiting at the end of each working day, minus that day's own pickups. It peaked after the sale ended.</p>
    </section>
  </div>

  <div class="k-grid">
    <section class="k-panel">
      <h2>Sale card orders still late: what if?</h2>
      <div class="k-chart" id="c-whatif"></div>
      <p class="k-note">729 card orders placed 23–30 Nov, no big items. The two fixes overlap, so they can't be added.</p>
    </section>
    <section class="k-panel">
      <h2>Stage 1, year 1</h2>
      <div class="k-chart" id="c-year1"></div>
      <p class="k-note">Net gain about +€924 (likely €248 to €1,686), about €1,014 a year after that. Sales kept is the least certain part.</p>
    </section>
  </div>

  <section class="k-panel">
    <h2>Each change on its own (normal weeks)</h2>
    <div class="k-scroll"><table class="k-table" id="t-options"></table></div>
  </section>

  <section class="k-panel">
      <h2>Monthly net for each package</h2>
      <div class="k-scroll"><table class="k-table" id="t-packages"></table></div>
      <p class="k-note">Columns are future orders lost per late order; 0.055 is our best estimate. A kept order is worth €15.80.</p>
  </section>
  <section class="k-panel">
      <h2>Delivery van, monthly net</h2>
      <div class="k-scroll"><table class="k-table" id="t-van"></table></div>
      <p class="k-note">The van costs €2,550 a month and saves €4.50 per parcel carried. It breaks even at 567 parcels a month.</p>
  </section>

  <section class="k-panel">
    <h2>Recommendation</h2>
    <p class="k-note"><b>Now: Stage 1.</b> 1. Check the bank at 14:00 (today about 16:20, after the 15:09 pickup; none of 764 transfers confirmed before 15:00). 2. Read phone numbers back on phone and Viber orders (all 38 fixes were on those). 3. Show 3–7 working days on the 9 big products. Wait on the 17:00 pickup and the van.</p>
    <p class="k-note"><b>Before the next sale: the sale-week plan.</b></p>
    <div class="k-scroll"><table class="k-table" id="t-addon"></table></div>
  </section>

  <details class="k-details">
    <summary>Method and assumptions</summary>
    <ul>
      <li>An order is late if it is delivered after the end of the 2nd working day following the order date, in Cyprus time. Working days are Monday to Friday, except 1 and 28 October. The test customer is excluded.</li>
      <li>Normal weeks are 1 September to 18 November. The sale ran 23 to 30 November.</li>
      <li>Cost and benefit figures come from the 21 Nov model, built on September and October, which the final data did not change.</li>
      <li>Assumptions: the 14:00 check fits existing hours with no extra pay; 3 minutes of staff time per complaint chat at €10 an hour; €15.80 profit per kept order; 0.055 future orders lost per late order; 1 in 5 Limassol customers would collect from the shop in a sale.</li>
      <li>Kipos Home, its staff and its couriers are fictional and can't be asked, so anything only they could answer is an assumption.</li>
      <li>Online version: https://claude.ai/artifact/HBFfFyUrt9MBmy3VRVHtJL</li>
    </ul>
  </details>
</div>
"""

RENDER = r"""
const D = __data;
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const eur = v => (v < 0 ? '−€' : '€') + Math.abs(v).toLocaleString('en-GB', Number.isInteger(v) ? {} : {minimumFractionDigits: 2, maximumFractionDigits: 2});
const tip = d3.select('body').append('div').attr('class', 'k-tip').attr('hidden', true);
function hover(sel, text) {
  sel.on('mousemove', (e, d) => { tip.attr('hidden', null).html(text(d)).style('left', (e.pageX + 12) + 'px').style('top', (e.pageY - 10) + 'px'); })
     .on('mouseleave', () => tip.attr('hidden', true));
}
function hbar(id, rows, o) {
  const el = d3.select(id), W = el.node().clientWidth || 500, lw = o.lw || 190, rh = 26, H = rows.length * rh + 6;
  const max = o.max || d3.max(rows, o.v), x = d3.scaleLinear().domain([0, max]).range([0, W - lw - 70]);
  const svg = el.append('svg').attr('width', W).attr('height', H).attr('role', 'img').attr('aria-label', o.aria);
  const g = svg.selectAll('g').data(rows).join('g').attr('transform', (d, i) => `translate(0,${i * rh + 3})`);
  g.append('text').attr('x', lw - 8).attr('y', rh / 2 + 1).attr('text-anchor', 'end').attr('class', 'k-strong').text(o.label);
  g.append('rect').attr('x', lw).attr('y', 5).attr('height', rh - 12).attr('rx', 3)
   .attr('width', d => Math.max(x(o.v(d)), 2)).attr('fill', d => css(o.color ? o.color(d) : '--k-normal'));
  g.append('text').attr('x', d => lw + Math.max(x(o.v(d)), 2) + 6).attr('y', rh / 2 + 1).text(d => o.fmt(o.v(d)));
  g.append('rect').attr('x', 0).attr('width', W).attr('height', rh).attr('fill', 'transparent').call(hover, o.tip);
}
function vbar(id, rows, o) {
  const el = d3.select(id), W = el.node().clientWidth || 900, H = 230, m = {t: 18, r: 8, b: 34, l: 38};
  const x = d3.scaleBand().domain(rows.map(o.k)).range([m.l, W - m.r]).padding(0.25);
  const y = d3.scaleLinear().domain([0, o.max || d3.max(rows, o.v)]).nice().range([H - m.b, m.t]);
  const svg = el.append('svg').attr('width', W).attr('height', H).attr('role', 'img').attr('aria-label', o.aria);
  svg.append('g').attr('transform', `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5).tickSize(-(W - m.l - m.r)).tickFormat(o.yfmt))
     .call(a => { a.select('.domain').remove(); a.selectAll('line').attr('stroke', css('--cds-chart-grid')); });
  svg.append('g').attr('transform', `translate(0,${H - m.b})`).call(d3.axisBottom(x).tickFormat(o.xfmt).tickSize(0))
     .call(a => { a.select('.domain').attr('stroke', css('--cds-chart-grid')); a.selectAll('text').attr('dy', '1.2em'); });
  svg.selectAll('.b').data(rows).join('rect').attr('x', d => x(o.k(d))).attr('width', x.bandwidth())
     .attr('y', d => y(o.v(d))).attr('height', d => y(0) - y(o.v(d))).attr('rx', 3).attr('fill', d => css(o.color(d)));
  svg.selectAll('.l').data(rows.filter(o.labelIf)).join('text').attr('class', 'k-strong').attr('text-anchor', 'middle')
     .attr('x', d => x(o.k(d)) + x.bandwidth() / 2).attr('y', d => y(o.v(d)) - 5).text(d => o.fmt(o.v(d)));
  svg.selectAll('.h').data(rows).join('rect').attr('x', d => x(o.k(d))).attr('width', x.bandwidth())
     .attr('y', m.t).attr('height', H - m.b - m.t).attr('fill', 'transparent').call(hover, o.tip);
}
function table(id, cols, rows, first) {
  const t = d3.select(id);
  t.append('thead').append('tr').selectAll('th').data(cols).join('th').attr('class', c => c.num ? 'k-num' : null).text(c => c.h);
  t.append('tbody').selectAll('tr').data(rows).join('tr').attr('class', (d, i) => first && first(d, i) ? 'k-first' : null)
   .selectAll('td').data(d => cols.map(c => [c, d])).join('td').attr('class', ([c]) => c.num ? 'k-num' : null).html(([c, d]) => c.f(d));
}
const fmtDay = s => { const d = new Date((s < '2026-09-01' ? '2026-09-01' : s) + 'T12:00'); return d.getDate() + ' ' + d.toLocaleString('en-GB', {month: 'short'}); };
const pct = v => v + '%';

vbar('#c-weekly', D.weekly, {k: d => d.week, v: d => d.late_or_overdue_pct, max: 60, xfmt: fmtDay, yfmt: pct, fmt: pct,
  color: d => d.sale === 'yes' ? '--k-sale' : '--k-normal', labelIf: d => d.sale === 'yes' || d.week === '2026-08-31' || d.week === '2026-11-16',
  aria: 'Late or overdue share by week', tip: d => `<b>Week of ${fmtDay(d.week)}</b><br>${d.late_or_overdue_pct}% late or overdue<br>${d.late_or_overdue} of ${d.counted} orders due`});

table('#t-periods', [
  {h: 'Orders placed', f: d => d.period}, {h: 'Orders', num: 1, f: d => d.orders.toLocaleString('en-GB')}, {h: 'A working day', num: 1, f: d => d.per_working_day},
  {h: 'Late (delivered)', num: 1, f: d => d.late_pct.toFixed(1) + '%'}, {h: 'Late or overdue', num: 1, f: d => d.late_or_overdue_pct.toFixed(1) + '%'},
  {h: 'With Stage 1', num: 1, f: d => d.with_stage1_pct == null ? '–' : d.with_stage1_pct.toFixed(1) + '%'}, {h: 'Average order', num: 1, f: d => '€' + d.avg_order.toFixed(1)}],
  D.periods, d => d.kind === 'Sale');

const groups = D.groups.flatMap(d => [{g: d.group, s: 'Normal weeks', v: d.normal_pct, n: d.normal_n}, {g: d.group, s: 'Sale', v: d.sale_pct, n: d.sale_n}]);
hbar('#c-groups', groups, {label: d => d.s === 'Sale' ? '' : d.g, v: d => d.v, max: 100, fmt: pct, lw: 120,
  color: d => d.s === 'Sale' ? '--k-sale' : '--k-normal', aria: 'Late share by order type, normal weeks and sale',
  tip: d => `<b>${d.g}, ${d.s.toLowerCase()}</b><br>${d.v}% late or overdue (${d.n} orders)`});

hbar('#c-causes', D.causes, {label: d => d.cause, v: d => d.share_pct, fmt: v => v.toFixed(1) + '%', lw: 170,
  aria: "Causes of October's late orders", tip: d => `<b>${d.cause}</b><br>${d.share_pct}% (likely ${d.low}–${d.high}%)`});

hbar('#c-courier', D.courier, {label: d => `${d.courier}, ${d.pickup}`, v: d => d.next_day_pct, max: 100, fmt: pct, lw: 190,
  color: d => /Sale|Dec/.test(d.pickup) ? '--k-sale' : '--k-normal', aria: 'Parcels out for delivery the next working day',
  tip: d => `<b>${d.courier}, ${d.pickup}</b><br>${d.next_day} of ${d.parcels} parcels (${d.next_day_pct}%)`});

vbar('#c-backlog', D.backlog, {k: d => d.day, v: d => d.extra_pile, xfmt: (s, i) => i % 3 === 0 ? fmtDay(s) : '', yfmt: d => d, fmt: d => d,
  color: d => d.day >= '2026-11-24' ? '--k-sale' : '--k-normal', labelIf: d => d.extra_pile >= 60, aria: "Akti's extra pile by day",
  tip: d => `<b>${fmtDay(d.day)}</b><br>Extra pile: ${d.extra_pile}<br>Waiting ${d.waiting}, collected ${d.collected}`});

hbar('#c-whatif', D.whatif, {label: d => d.scenario, v: d => d.still_late, fmt: v => v + ' late', lw: 250,
  color: d => d.scenario === 'As it happened' ? '--k-sale' : '--k-normal', aria: 'What-if for sale card orders',
  tip: d => `<b>${d.scenario}</b><br>${d.still_late} of 729 still late or overdue`});

hbar('#c-year1', D.year1.map(d => ({...d, a: Math.abs(d.value)})), {label: d => d.item, v: d => d.a, fmt: (v) => '', lw: 170,
  color: d => d.value < 0 ? '--k-sale' : '--k-normal', aria: 'Stage 1 year 1 breakdown', tip: d => `<b>${d.item}</b><br>${eur(d.value)}`});
d3.selectAll('#c-year1 g').each(function (d) { d3.select(this).select('text:nth-of-type(2)').text((d.value > 0 ? '+' : '') + eur(d.value)); });

const pill = v => `<span class="k-pill ${v === 'Do now' ? 'k-do' : v === 'Backup' ? 'k-backup' : 'k-wait'}">${v}</span>`;
table('#t-options', [
  {h: 'Change', f: d => d.option}, {h: 'Late orders avoided a month', num: 1, f: d => d.avoided}, {h: 'Cost a month', num: 1, f: d => eur(d.cost_month)},
  {h: 'Pays back if', f: d => d.pays_back}, {h: 'Decision', f: d => pill(d.verdict)}, {h: 'Note', f: d => d.note}], D.options, d => d.verdict === 'Do now');

table('#t-packages', [
  {h: 'Package', f: d => d.package}, {h: 'Avoided', num: 1, f: d => d.avoided}, {h: 'Cost', num: 1, f: d => eur(d.cost)},
  {h: '0', num: 1, f: d => eur(d.net_0)}, {h: '0.055', num: 1, f: d => '<b>' + eur(d.net_0055) + '</b>'}, {h: '0.117', num: 1, f: d => eur(d.net_0117)}, {h: '0.25', num: 1, f: d => eur(d.net_025)}],
  D.packages, (d, i) => i === 0);

table('#t-van', [
  {h: 'Parcels a month', num: 1, f: d => d.parcels}, {h: 'A working day', num: 1, f: d => d.per_day},
  {h: 'Net, courier fees only', num: 1, f: d => eur(d.net_fee_only)}, {h: 'Net, with cash handling', num: 1, f: d => eur(d.net_with_cod)}], D.van);

table('#t-addon', [{h: 'Step', f: d => d.step}, {h: 'Detail', f: d => d.detail}, {h: 'Saving in the sale', num: 1, f: d => d.saving ? eur(d.saving) : '–'}], D.addon);
"""

html = (head + BODY + "<script>" + d3 + "</script>\n<script>const __data=" + json.dumps(data, ensure_ascii=False)
        + ";\n" + RENDER + "</script>\n</div></body></html>\n")
out = SUB / "Kipos_Team3_Dashboard_v2.html"
out.write_text(html, encoding="utf-8")
print(out, len(html))
