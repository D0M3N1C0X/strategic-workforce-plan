// The page's charts, drawn as SVG from the figures on screen. Every value is also in a table on the same page.
const round = (x) => Math.round(x * 10) / 10;
export function ticks(lo, hi, n = 4) {
  const raw = (hi - lo) / n || 1, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map((k) => k * p).find((s) => s >= raw), out = [];
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + step * 1e-9; v += step) out.push(v);
  return out;
}
const L = 58, RIGHT = 8;
// Drawn at the width it is shown, so that the letters keep their size on a phone too.
const small = () => innerWidth < 600;
const grid = (lo, hi, y, W, fmt, esc) => ticks(lo, hi).map((v) => `<line x1="${L}" x2="${W - RIGHT}" y1="${round(y(v))}" y2="${round(y(v))}" stroke="var(--line-soft)"/><text x="${L - 8}" y="${round(y(v)) + 4}" text-anchor="end">${esc(fmt(v))}</text>`).join("");

// Each year as one column: today's staff still here at the bottom, hires on top; a dashed mark at the need and a thin
// bar for the 80% range of who is still here.
export function stack({ labels, here, hires, need, range, fmt, tip, title, esc }) {
  const W = small() ? 340 : 560, H = 310, T = 24, B = 30, hi = Math.max(...need, ...here.map((x, i) => x + hires[i]), 1) * 1.06, y = (v) => T + (1 - v / hi) * (H - T - B);
  const band = (W - L - RIGHT) / labels.length, w = Math.min(84, band * 0.62), x = (i) => L + band * i + band / 2;
  const bars = labels.map((_, i) => {
    const a = y(here[i]), b = y(here[i] + hires[i]), left = round(x(i) - w / 2);
    return `<rect x="${left}" y="${round(a)}" width="${round(w)}" height="${round(y(0) - a)}" fill="var(--here)"/>${hires[i] >= 0.05 ? `<rect x="${left}" y="${round(b)}" width="${round(w)}" height="${round(Math.max(0, a - b - 2))}" fill="var(--hire)"/>` : ""}
      ${range[i] >= 0.5 ? `<path d="M${round(x(i))},${round(y(here[i] + range[i]))}V${round(y(Math.max(0, here[i] - range[i])))}" stroke="var(--muted)" stroke-width="3"/>` : ""}
      ${i ? `<path d="M${round(x(i) - w / 2 - 8)},${round(y(need[i]))}h${round(w + 16)}" stroke="var(--need)" stroke-width="3" stroke-dasharray="7 4"/>` : ""}
      <text x="${round(x(i))}" y="${round(y(Math.max(need[i], here[i] + hires[i]))) - 8}" text-anchor="middle" class="lab">${esc(fmt(here[i] + hires[i]))}</text><text x="${round(x(i))}" y="${H - 8}" text-anchor="middle">${esc(labels[i])}</text>
      <rect data-tip="${esc(tip(i))}" x="${round(L + band * i)}" y="${T}" width="${round(band)}" height="${H - T - B}" fill="transparent"/>`;
  }).join("");
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}">${grid(0, hi, y, W, fmt, esc)}${bars}</svg>`;
}

// Plain columns, some of them marked.
export function columns({ labels, values, marked, fmt, tip, title, esc }) {
  const W = small() ? 340 : 560, H = 270, T = 22, B = 30, hi = Math.max(...values, 1) * 1.05, y = (v) => T + (1 - v / hi) * (H - T - B), band = (W - L - RIGHT) / values.length, w = Math.min(44, band - 5), x = (i) => L + band * i + band / 2;
  return `<svg class="chart is-narrow" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}">${grid(0, hi, y, W, fmt, esc)}${values.map((v, i) => `<rect x="${round(x(i) - w / 2)}" y="${round(y(v))}" width="${round(w)}" height="${round(y(0) - y(v))}" rx="2" fill="var(--${marked(i) ? "hire" : "here"})"/><text x="${round(x(i))}" y="${H - 8}" text-anchor="middle">${esc(small() && i % 2 ? "" : labels[i])}</text><rect data-tip="${esc(tip(i))}" x="${round(L + band * i)}" y="${T}" width="${round(band)}" height="${H - T - B}" fill="transparent"/>`).join("")}</svg>`;
}

// From today's staff to the last year: each step starts where the one before ends.
export function waterfall({ steps, fmt, signed, title, esc }) {
  const over = small(), rowH = over ? 54 : 38, lab = over ? 0 : 206, W = over ? 340 : 560, H = steps.length * rowH + 6;
  let at = 0;
  const spans = steps.map((s) => { const a = s.whole ? 0 : at, b = s.whole ? s.value : at + s.value; at = b; return { ...s, a, b }; });
  const top = Math.max(...spans.flatMap((s) => [s.a, s.b]), 1), x = (v) => lab + (v / top) * (W - lab - 70);
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}">${spans.map((s, i) => {
    const y = i * rowH + (over ? 24 : 7), x1 = Math.min(x(s.a), x(s.b)), x2 = Math.max(x(s.a), x(s.b)), text = s.whole ? fmt(s.value) : signed(s.value);
    return `<text x="0" y="${y + (over ? -6 : 16)}" class="${s.whole ? "lab" : ""}" style="font-size:14px">${esc(s.label)}</text><rect ${Math.abs(s.value) < 0.5 ? 'opacity="0"' : ""} data-tip="${esc(`${s.label}\n${text}`)}" x="${round(x1)}" y="${y}" width="${round(Math.max(2, x2 - x1))}" height="22" rx="3" fill="var(--${s.color})"/>${i + 1 < spans.length ? `<line x1="${round(x(s.b))}" x2="${round(x(s.b))}" y1="${y + 22}" y2="${y + rowH}" stroke="var(--line)"/>` : ""}<text x="${round(x2 + 8)}" y="${y + 16}" class="lab" style="font-size:14px">${esc(text)}</text>`;
  }).join("")}</svg>`;
}

// One line per scenario. The axis does not start at zero and says so by its labels: the point is the difference.
export function lines({ labels, series, fmt, title, esc }) {
  const W = small() ? 340 : 1040, H = 300, T = 14, B = 30, all = series.flatMap((s) => s.values), pad = (Math.max(...all) - Math.min(...all)) * 0.12 || Math.max(...all) * 0.03 || 1;
  const lo = Math.max(0, Math.min(...all) - pad), hi = Math.max(...all) + pad, band = (W - L - RIGHT) / labels.length, x = (i) => L + band * i + band / 2, y = (v) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B);
  const paths = series.map((s, k) => `<polyline fill="none" stroke="var(--s${k + 1})" stroke-width="${k ? 2 : 3}" ${["", 'stroke-dasharray="8 4"', 'stroke-dasharray="2 4"', 'stroke-dasharray="12 4 2 4"'][k]} stroke-linejoin="round" points="${s.values.map((v, i) => `${round(x(i))},${round(y(v))}`).join(" ")}"/>`).reverse().join("");
  const hit = labels.map((m, i) => `<text x="${round(x(i))}" y="${H - 8}" text-anchor="middle">${esc(m)}</text><rect data-tip="${esc([m, ...series.map((s) => `${s.name}: ${fmt(s.values[i])}`)].join("\n"))}" x="${round(L + band * i)}" y="${T}" width="${round(band)}" height="${H - T - B}" fill="transparent"/>`).join("");
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}">${grid(lo, hi, y, W, fmt, esc)}${paths}${hit}</svg>`;
}
