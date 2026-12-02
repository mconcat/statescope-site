// Zero-dependency SVG, DOM, scale, resize, and tooltip helpers for StateScope.
const NS = "http://www.w3.org/2000/svg";

export function svg(tag, attrs = {}, ...children) {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if ((k === "width" || k === "height") && typeof v === "number") {
      el.setAttribute(k, String(Math.max(0, v)));
    } else {
      el.setAttribute(k, String(v));
    }
  }
  for (const c of children) {
    if (c !== null && c !== undefined && c !== false) {
      el.append(typeof c === "string" ? document.createTextNode(c) : c);
    }
  }
  return el;
}

export function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "text") el.textContent = String(v);
    else el.setAttribute(k, v === true ? "" : String(v));
  }
  for (const c of children) {
    if (c !== null && c !== undefined && c !== false) {
      el.append(typeof c === "string" ? document.createTextNode(c) : c);
    }
  }
  return el;
}

export function clear(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
  return node;
}

export function lin(d0, d1, r0, r1) {
  const span = d1 - d0 || 1;
  return (x) => r0 + ((x - d0) / span) * (r1 - r0);
}

export function onResize(host, cb) {
  if (!host) return () => {};
  let lastW = -1;
  const fire = () => {
    const w = Math.floor(host.clientWidth);
    if (w >= 80 && w !== lastW) {
      lastW = w;
      cb(w);
    }
  };
  new ResizeObserver(fire).observe(host);
  fire();
  return () => {
    lastW = -1;
    fire();
  };
}

export function bindSeg(container, onChange) {
  if (!container) return { set: () => {} };
  const buttons = () => [...container.querySelectorAll("button[data-value]")];
  const set = (val) => {
    for (const b of buttons()) {
      b.setAttribute("aria-pressed", String(b.dataset.value === String(val)));
    }
  };
  container.addEventListener("click", (ev) => {
    const btn = ev.target.closest("button[data-value]");
    if (!btn || !container.contains(btn)) return;
    set(btn.dataset.value);
    onChange(btn.dataset.value);
  });
  return { set };
}

export function showTip(ev, fillFn) {
  const tip = document.getElementById("viz-tip");
  if (!tip) return;
  clear(tip);
  fillFn(tip);
  tip.hidden = false;
  const pad = 14;
  const box = tip.getBoundingClientRect();
  let x = ev.pageX + pad;
  let y = ev.pageY + pad;
  const maxX = window.scrollX + document.documentElement.clientWidth - box.width - 10;
  if (x > maxX) x = Math.max(window.scrollX + 8, ev.pageX - box.width - pad);
  tip.style.left = `${x}px`;
  tip.style.top = `${y}px`;
}

export function hideTip() {
  const tip = document.getElementById("viz-tip");
  if (tip) tip.hidden = true;
}

export function arrowPath(x1, y1, x2, y2, head = 5.5) {
  const dx = x2 - x1;
  const dy = y2 - y1;
  const len = Math.hypot(dx, dy);
  if (len < 1.5) return "";
  const ux = dx / len;
  const uy = dy / len;
  const px = -uy;
  const py = ux;
  const bx = x2 - ux * head;
  const by = y2 - uy * head;
  const hw = head * 0.56;
  return `M${x1.toFixed(1)} ${y1.toFixed(1)}L${x2.toFixed(1)} ${y2.toFixed(1)}M${(bx + px * hw).toFixed(1)} ${(by + py * hw).toFixed(1)}L${x2.toFixed(1)} ${y2.toFixed(1)}L${(bx - px * hw).toFixed(1)} ${(by - py * hw).toFixed(1)}`;
}
