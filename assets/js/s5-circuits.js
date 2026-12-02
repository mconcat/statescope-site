// Interactive SVG figures for unified SASA + sequence-mixer MOLT line-counting
// and generic polymorphic cyclic attention operators (data/s5-circuits.json).
import { svg, h, clear, onResize, showTip, hideTip, linear, niceTicks, tickText, segmented } from "./svg.js";

const korean = document.documentElement.lang === "ko";

function tipOn(node, buildLines) {
  node.addEventListener("pointermove", (event) =>
    showTip(event, (box) => {
      for (const line of buildLines()) box.append(h("div", {}, ...line));
    })
  );
  node.addEventListener("pointerleave", hideTip);
}

function smallArrow(group, x0, y0, x1, y1, cls) {
  const len = Math.hypot(x1 - x0, y1 - y0);
  if (len < 4) return;
  const ux = (x1 - x0) / len;
  const uy = (y1 - y0) / len;
  const head = Math.min(7.5, len * 0.42);
  const wing = head * 0.48;
  group.append(
    svg("path", { d: `M${x0.toFixed(1)} ${y0.toFixed(1)}L${(x1 - ux * (head * 0.7)).toFixed(1)} ${(y1 - uy * (head * 0.7)).toFixed(1)}`, class: `s5-tan-arrow ${cls}` }),
    svg("path", {
      d: `M${x1.toFixed(1)} ${y1.toFixed(1)}L${(x1 - ux * head - uy * wing).toFixed(1)} ${(y1 - uy * head + ux * wing).toFixed(1)}L${(x1 - ux * head + uy * wing).toFixed(1)} ${(y1 - uy * head - ux * wing).toFixed(1)}z`,
      class: `s5-tan-head ${cls}`,
    })
  );
}

export function initS5Linecount(d) {
  const figure = document.getElementById("fig-s5-linecount");
  if (!figure || !d) return;
  const w = figure.dataset;
  const gatesBox = document.getElementById("s5lc-gates-plot");
  const steerBox = document.getElementById("s5lc-steer-plot");
  const readout = document.getElementById("s5lc-readout");

  let curW = "80";
  let curStage = "l21";
  let wGates = 0;
  let wSteer = 0;

  segmented(document.getElementById("s5lc-width"), (val) => {
    curW = val;
    drawAll();
  });
  segmented(document.getElementById("s5lc-stage"), (val) => {
    curStage = val;
    drawAll();
  });

  function updateReadout() {
    const bw = d.by_width[curW];
    const trigArr = curStage === "l21" ? bw.l21_trig : bw.l12_trig;
    const suppArr = curStage === "l21" ? bw.l21_supp : bw.l12_supp;
    const idx = Math.max(0, trigArr.length - 2);
    clear(readout).append(
      h("span", {}, `${w.readoutWidth} `, h("b", { text: curW })),
      h("span", {}, `${w.readoutCross} `, h("b", { text: bw.crossing })),
      h("span", {}, `${w.readoutTrig} `, h("b", { text: trigArr[idx] })),
      h("span", {}, `${w.readoutSupp} `, h("b", { text: suppArr[idx] })),
      h("span", {}, `${w.readoutSteer} `, h("b", { text: d.c44_delta_2x }))
    );
  }

  function drawGates() {
    if (!wGates) return;
    const height = Math.round(Math.min(275, Math.max(225, wGates * 0.56)));
    const M = { l: 38, r: 14, t: 22, b: 38 };
    const x = linear(10, 100, M.l, wGates - M.r);
    const y = linear(0, 1, height - M.b, M.t);
    const root = svg("svg", { width: wGates, height, role: "img", "aria-label": w.ariaGates });

    const axis = svg("g", { "data-axis": "", "aria-hidden": "true" });
    for (const tv of [0, 0.25, 0.5, 0.75, 1]) {
      axis.append(
        svg("path", { d: `M${M.l} ${y(tv).toFixed(1)}H${wGates - M.r}`, class: tv === 0 ? "zero" : "gridline" }),
        svg("text", { x: M.l - 6, y: y(tv) + 3.5, "text-anchor": "end" }, tv.toFixed(2))
      );
    }
    for (const xv of [10, 20, 40, 60, 80, 100]) {
      axis.append(svg("text", { x: x(xv).toFixed(1), y: height - M.b + 14, "text-anchor": "middle" }, String(xv)));
    }
    axis.append(
      svg("text", { x: (M.l + wGates - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-label" }, w.axisX),
      svg("text", { x: 0, y: 11, class: "axis-label" }, w.axisYGates)
    );
    root.append(axis);

    // Background trigger curves at the other three widths show the rightward X-crossing shift.
    const bg = svg("g", { "aria-hidden": "true" });
    for (const ow of d.widths) {
      if (ow === curW) continue;
      const obw = d.by_width[ow];
      const oArr = curStage === "l21" ? obw.l21_trig : obw.l12_trig;
      const pts = obw.gate_counts.map((c, i) => `${x(Number(c)).toFixed(1)} ${y(Number(oArr[i])).toFixed(1)}`);
      bg.append(svg("path", { d: `M${pts.join("L")}`, class: "series s5-bg-curve", "data-bg-width": ow }));
    }
    root.append(bg);

    const bw = d.by_width[curW];
    const crossX = x(Number(bw.crossing));
    const wrapX = x(Number(curW));
    root.append(
      svg("path", { d: `M${crossX.toFixed(1)} ${M.t}V${height - M.b}`, class: "level-instructed" }),
      svg("path", { d: `M${wrapX.toFixed(1)} ${M.t}V${height - M.b}`, class: "chosen-line" })
    );

    const trigArr = curStage === "l21" ? bw.l21_trig : bw.l12_trig;
    const suppArr = curStage === "l21" ? bw.l21_supp : bw.l12_supp;
    const trigId = curStage === "l21" ? d.l21_op_trig : d.l12_op_trig;
    const suppId = curStage === "l21" ? d.l21_op_supp : d.l12_op_supp;

    if (curStage === "l21") {
      const auxPts = bw.gate_counts.map((c, i) => `${x(Number(c)).toFixed(1)} ${y(Number(bw.l21_aux[i])).toFixed(1)}`);
      root.append(svg("path", { d: `M${auxPts.join("L")}`, class: "series s-r recorded", "data-op": d.l21_op_aux }));
    }

    for (const [arr, opId, cls] of [
      [suppArr, suppId, "c-b"],
      [trigArr, trigId, "c-c"],
    ]) {
      const pts = bw.gate_counts.map((c, i) => [x(Number(c)), y(Number(arr[i])), c, arr[i]]);
      root.append(svg("path", { d: "M" + pts.map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join("L"), class: `series s-unit ${cls}`, "data-op": opId }));
      for (const [px, py, cStr, gStr] of pts) {
        const dot = svg("circle", { cx: px.toFixed(1), cy: py.toFixed(1), r: 3.3, class: `mark s-unit ${cls}`, "data-op": opId, "data-count": cStr });
        tipOn(dot, () => [
          [`${w.tipWidth} `, h("b", { text: curW }), ` · #`, h("b", { text: opId })],
          [`${w.tipCount} `, h("b", { text: cStr })],
          [`${w.tipGate} `, h("b", { text: gStr })],
        ]);
        root.append(dot);
      }
    }

    clear(gatesBox).append(root);
  }

  function drawSteer() {
    if (!wSteer) return;
    const height = Math.round(Math.min(275, Math.max(225, wSteer * 0.56)));
    const M = { l: 38, r: 14, t: 22, b: 38 };
    const counts = d.steer.counts.map(Number);
    const x = linear(counts[0], counts[counts.length - 1], M.l, wSteer - M.r);
    const yt = niceTicks(-7.5, 0, 4);
    const y = linear(yt.lo, yt.hi, height - M.b, M.t);
    const root = svg("svg", { width: wSteer, height, role: "img", "aria-label": w.ariaSteer });

    const axis = svg("g", { "data-axis": "", "aria-hidden": "true" });
    for (const tv of yt.ticks) {
      axis.append(
        svg("path", { d: `M${M.l} ${y(tv).toFixed(1)}H${wSteer - M.r}`, class: tv === 0 ? "zero" : "gridline" }),
        svg("text", { x: M.l - 6, y: y(tv) + 3.5, "text-anchor": "end" }, tickText(tv, yt.step))
      );
    }
    for (const xv of [12, 28, 44, 60, 76, 100]) {
      axis.append(svg("text", { x: x(xv).toFixed(1), y: height - M.b + 14, "text-anchor": "middle" }, String(xv)));
    }
    axis.append(
      svg("text", { x: (M.l + wSteer - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-label" }, w.axisX),
      svg("text", { x: 0, y: 11, class: "axis-label" }, w.axisYSteer)
    );
    root.append(axis);

    root.append(
      svg("path", { d: `M${M.l} ${y(Number(d.level)).toFixed(1)}H${wSteer - M.r}`, class: "level-instructed" }),
      svg("path", { d: `M${x(44).toFixed(1)} ${M.t}V${height - M.b}`, class: "chosen-line" })
    );

    const seriesList = [
      ["rand2x", d.steer.rand2x, "series s-r recorded", "mark s-r recorded", w.labelRand],
      ["clean", d.steer.clean, "series s-n", "mark s-n", w.labelClean],
      ["edit1x", d.steer.edit1x, "series s-unit c-b", "mark s-unit c-b", w.label1x],
      ["edit2x", d.steer.edit2x, "series s-unit c-c", "mark s-unit c-c", w.label2x],
    ];
    for (const [key, vals, lineCls, markCls, name] of seriesList) {
      const pts = d.steer.counts.map((c, i) => [x(Number(c)), y(Number(vals[i])), c, vals[i]]);
      root.append(svg("path", { d: "M" + pts.map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join("L"), class: lineCls, "data-arm": key }));
      for (const [px, py, cStr, mStr] of pts) {
        const dot = svg("circle", { cx: px.toFixed(1), cy: py.toFixed(1), r: cStr === "44" ? 4.2 : 2.9, class: markCls, "data-arm": key, "data-count": cStr });
        tipOn(dot, () => [
          [name],
          [`${w.tipCount} `, h("b", { text: cStr })],
          [`${w.tipMargin} `, h("b", { text: mStr })],
        ]);
        root.append(dot);
      }
    }

    clear(steerBox).append(root);
  }

  function drawAll() {
    updateReadout();
    drawGates();
    drawSteer();
  }

  onResize(gatesBox, (v) => {
    wGates = v;
    drawGates();
  });
  onResize(steerBox, (v) => {
    wSteer = v;
    drawSteer();
  });
  updateReadout();
}

export function initPolymorphic(d) {
  const figure = document.getElementById("fig-polymorphic");
  if (!figure || !d) return;
  const w = figure.dataset;
  const circleBox = document.getElementById("poly-circle-plot");
  const doseBox = document.getElementById("poly-dose-plot");
  const readout = document.getElementById("poly-readout");

  let curDom = "months";
  let curOp = "both";
  let curDose = 1;
  let wCircle = 0;
  let wDose = 0;

  segmented(document.getElementById("poly-domain"), (val) => {
    curDom = val;
    drawAll();
  });
  segmented(document.getElementById("poly-op"), (val) => {
    curOp = val;
    drawAll();
  });

  function updateReadout() {
    const dom = d.domains[curDom];
    clear(readout).append(
      h("span", {}, `${w.readoutGroup} `, h("b", { text: dom.g0 })),
      h("span", {}, `${w.readoutPlane} `, h("b", { text: dom.plane_share })),
      h("span", {}, `${w.readoutCos} `, h("b", { text: dom.cos_414_m0 })),
      h("span", {}, `${w.readoutSwap} `, h("b", { text: `${dom.swap_deg}°` })),
      h("span", {}, `${w.readoutAcc} `, h("b", { text: dom.swap_acc }))
    );
  }

  function drawCircle() {
    if (!wCircle) return;
    const dom = d.domains[curDom];
    const height = Math.round(Math.min(340, Math.max(255, wCircle * 0.76)));
    const pad = 42;
    const xs = dom.points.flatMap((p) => [Number(p.x), Number(p.x) + Number(p.dx_plus), Number(p.x) + Number(p.dx_minus)]);
    const ys = dom.points.flatMap((p) => [Number(p.y), Number(p.y) + Number(p.dy_plus), Number(p.y) + Number(p.dy_minus)]);
    const x0 = Math.min(...xs, -0.2);
    const x1 = Math.max(...xs, 0.2);
    const y0 = Math.min(...ys, -0.2);
    const y1 = Math.max(...ys, 0.2);
    const k = Math.min((wCircle - 2 * pad) / (x1 - x0), (height - 2 * pad) / (y1 - y0));
    const ox = (wCircle - k * (x1 - x0)) / 2;
    const oy = (height - k * (y1 - y0)) / 2;
    const X = (v) => ox + (v - x0) * k;
    const Y = (v) => oy + (y1 - v) * k;

    const root = svg("svg", { width: wCircle, height, role: "img", "aria-label": w.ariaCircle });
    const axis = svg("g", { "data-axis": "", "aria-hidden": "true" });
    axis.append(
      svg("path", { d: `M${X(x0).toFixed(1)} ${Y(0).toFixed(1)}H${X(x1).toFixed(1)}`, class: "zero" }),
      svg("path", { d: `M${X(0).toFixed(1)} ${Y(y0).toFixed(1)}V${Y(y1).toFixed(1)}`, class: "zero" }),
      svg("text", { x: wCircle - 4, y: height - 5, "text-anchor": "end", class: "axis-label" }, w.axisCircleX),
      svg("text", { x: 4, y: 12, class: "axis-label" }, w.axisCircleY)
    );
    root.append(axis);

    const spokes = svg("g", { "aria-hidden": "true" });
    const cx0 = X(0);
    const cy0 = Y(0);
    for (const p of dom.points) {
      spokes.append(svg("path", { d: `M${cx0.toFixed(1)} ${cy0.toFixed(1)}L${X(Number(p.x)).toFixed(1)} ${Y(Number(p.y)).toFixed(1)}`, class: "s5-spoke" }));
    }
    const loopPts = dom.points.map((p) => `${X(Number(p.x)).toFixed(1)} ${Y(Number(p.y)).toFixed(1)}`);
    spokes.append(svg("path", { d: `M${loopPts.join("L")}Z`, class: "s5-loop" }));
    root.append(spokes);

    const arrows = svg("g", { "aria-hidden": "true" });
    for (const p of dom.points) {
      const px = X(Number(p.x));
      const py = Y(Number(p.y));
      if (curOp === "both" || curOp === "1368") {
        smallArrow(arrows, px, py, X(Number(p.x) + Number(p.dx_minus)), Y(Number(p.y) + Number(p.dy_minus)), "c-b");
      }
      if (curOp === "both" || curOp === "414") {
        smallArrow(arrows, px, py, X(Number(p.x) + Number(p.dx_plus)), Y(Number(p.y) + Number(p.dy_plus)), "c-c");
      }
    }
    root.append(arrows);

    const labels = svg("g", { "aria-hidden": "true" });
    for (const p of dom.points) {
      const px = X(Number(p.x));
      const py = Y(Number(p.y));
      const rx = px - cx0;
      const ry = py - cy0;
      const rlen = Math.hypot(rx, ry) || 1;
      const lx = px + (rx / rlen) * 14;
      const ly = py + (ry / rlen) * 13 + 3.5;
      const anchor = rx > 10 ? "start" : rx < -10 ? "end" : "middle";
      labels.append(svg("text", { x: lx.toFixed(1), y: ly.toFixed(1), "text-anchor": anchor, class: "on-plot strong" }, korean ? p.label_ko : p.label_en));

      const dot = svg("circle", { cx: px.toFixed(1), cy: py.toFixed(1), r: 4.1, class: "mark s-n", "data-index": p.index });
      tipOn(dot, () => [
        [h("span", { class: "t", text: `${p.name} → ${p.next_name}` })],
        [`(${p.x}, ${p.y})`],
        [`${w.tipWrite414} `, h("b", { text: p.out_414_norm })],
        [`${w.tipWrite1368} `, h("b", { text: p.out_1368_norm })],
      ]);
      root.append(dot);
    }
    root.append(labels);

    clear(circleBox).append(root);
  }

  function drawDose() {
    if (!wDose) return;
    const dom = d.domains[curDom];
    const height = Math.round(Math.min(340, Math.max(255, wDose * 0.76)));
    const M = { l: 42, r: 16, t: 22, b: 38 };
    const doseVals = dom.doses.map((p) => Number(p.dose));
    const x = linear(doseVals[0], doseVals[doseVals.length - 1], M.l, wDose - M.r);
    const y = linear(-95, 95, height - M.b, M.t);
    const stepDeg = Number(dom.step_deg);

    const root = svg("svg", { width: wDose, height, role: "img", "aria-label": w.ariaDose });
    const axis = svg("g", { "data-axis": "", "aria-hidden": "true" });
    for (const tv of [-90, -45, 0, 45, 90]) {
      const cls = tv === 0 ? "zero" : Math.abs(tv) === 90 ? "level-instructed" : "gridline";
      axis.append(
        svg("path", { d: `M${M.l} ${y(tv).toFixed(1)}H${wDose - M.r}`, class: cls }),
        svg("text", { x: M.l - 6, y: y(tv) + 3.5, "text-anchor": "end" }, `${tv > 0 ? "+" : ""}${tv}°`)
      );
    }
    for (const dv of doseVals) {
      axis.append(svg("text", { x: x(dv).toFixed(1), y: height - M.b + 14, "text-anchor": "middle" }, `${dv > 0 ? "+" : ""}${dv}×`));
    }
    axis.append(
      svg("text", { x: (M.l + wDose - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-label" }, w.axisDoseX),
      svg("text", { x: 0, y: 12, class: "axis-label" }, w.axisDoseY)
    );
    root.append(axis);

    // Theoretical +/- 1-step lattice angles (+30.0 / -30.0 on Z12, +51.4 / -51.4 on Z7)
    const guides = svg("g", { "aria-hidden": "true" });
    guides.append(
      svg("path", { d: `M${M.l} ${y(stepDeg).toFixed(1)}H${wDose - M.r}`, class: "s5-step-guide c-c" }),
      svg("path", { d: `M${M.l} ${y(-stepDeg).toFixed(1)}H${wDose - M.r}`, class: "s5-step-guide c-b" }),
      svg("text", { x: wDose - M.r - 2, y: y(stepDeg) - 4, "text-anchor": "end", class: "on-plot quiet" }, `+${dom.step_deg}°`),
      svg("text", { x: wDose - M.r - 2, y: y(-stepDeg) + 12, "text-anchor": "end", class: "on-plot quiet" }, `-${dom.step_deg}°`),
      svg("path", { d: `M${x(curDose).toFixed(1)} ${M.t}V${height - M.b}`, class: "chosen-line" })
    );
    root.append(guides);

    const pts = dom.doses.map((p) => [x(Number(p.dose)), y(Number(p.deg)), p]);
    root.append(svg("path", { d: "M" + pts.map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join("L"), class: "series s-unit c-c", "data-domain": curDom }));
    for (const [px, py, p] of pts) {
      const active = Number(p.dose) === curDose;
      const cls = Number(p.dose) < 0 ? "c-b" : "c-c";
      const dot = svg("circle", {
        cx: px.toFixed(1),
        cy: py.toFixed(1),
        r: active ? 4.6 : 3.2,
        class: `mark s-unit ${cls}${active ? " chosen" : ""}`,
        "data-dose": p.dose,
      });
      tipOn(dot, () => [
        [`${w.tipDose} `, h("b", { text: `${Number(p.dose) > 0 ? "+" : ""}${p.dose}×` })],
        [`${w.tipPhase} `, h("b", { text: `${p.deg}°` }), ` (${p.steps})`],
        [`${w.tipPlus1} `, h("b", { text: p.acc_plus1 }), ` · ${w.tipMinus1} `, h("b", { text: p.acc_minus1 })],
      ]);
      dot.addEventListener("click", () => {
        curDose = Number(p.dose);
        drawDose();
      });
      root.append(dot);
    }

    clear(doseBox).append(root);
  }

  function drawAll() {
    updateReadout();
    drawCircle();
    drawDose();
  }

  onResize(circleBox, (v) => {
    wCircle = v;
    drawCircle();
  });
  onResize(doseBox, (v) => {
    wDose = v;
    drawDose();
  });
  updateReadout();
}
