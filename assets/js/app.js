import { svg, h, clear, lin, onResize, bindSeg, showTip, hideTip, arrowPath } from "./svg.js";

const IS_KO = document.documentElement.lang === "ko";

const L = IS_KO
  ? {
      themeLight: "라이트 모드",
      themeDark: "다크 모드",
      archSublayer: "선택 하위 층",
      archGate: "내부 곱셈 게이트",
      archReplay: "정확 리플레이 R²",
      archKl: "회로 KL (nats)",
      archRead: "단일 차트 읽기 집중도",
      archWrite: "단일 차트 쓰기 집중도",
      archDead: "사멸 차트 비율",
      archNameGdn: "GatedDeltaNet (선형 순환 믹서)",
      archNameAttn: "전체 어텐션 (교차 토큰 융합)",
      archNameMlp: "SwiGLU MLP (채널 게이트 변환)",
      archResIn: "입력 잔차 스트림 x_t",
      archSlowBox: "느린 대역 SASA (512 × 8차원, EMA α=1/32, 상위 4개)",
      archFastBox: "빠른 대역 SASA (4,096 × 6차원 직교 차트, 상위 12개)",
      archMoltBox: "고정 앵커 6차원 MOLT (1,536개 연산자 중 상위 24개)",
      archDeltaBox: "출력 변화량 차트 Δy (빠른 대역 6차원 차트 집중 쓰기)",
      archRoleGdn: "1:1 단일 레지스터 정밀 갱신",
      archRoleAttn: "다중 문맥 차트 수집 → 단일 차트 융합",
      archRoleMlp: "국소·문맥 조건부 비선형 라우팅",
      archBarsSub: "4B 전 층 홀드아웃 측정 지표 (%)",
      archBarReplay: "리플레이 R²",
      archBarRead: "단일 읽기",
      archBarWrite: "단일 쓰기",
      archHistX: "0.8B 288개 GDN 헤드 고유 반감기 분포 (토큰)",
      lcWidth: "줄바꿈 폭",
      lcCross: "-2 logit 교차점",
      lcTrigEnd: "줄 끝 촉발 게이트",
      lcSuppEnd: "줄 끝 억제 게이트",
      lcSteerC44: "차트 #3731 편집 변화 (44글자)",
      lcAxisCount: "줄에 들어간 글자 수 c",
      lcAxisGate: "연산자 평균 게이트 활성값",
      lcAxisMargin: "평균 개행 마진 (logit)",
      lcClean100: "원본 실행 (폭 100)",
      lcEdit1x: "차트 #3731 편집 (1×)",
      lcEdit2x: "차트 #3731 편집 (2×)",
      lcRand2x: "무작위 6방향 대조 (2×)",
      lcChars: "글자",
      polyGroup: "런타임 차트 구성",
      polyPlane: "주 평면 분산 비율",
      polyK1: "기본파(k=1) 원형 순도",
      polyHarm: "SV3–4 배음 비중",
      polyCos: "반지름·접선 코사인",
      polySwap: "연산자 2개 교체 이동",
      polyAcc: "교체 후 +1 정확도",
      polyAxis1: "차트 내 첫째 주성분",
      polyAxis2: "차트 내 둘째 주성분",
      polyAxisQuot: "MOLT 몫공간 축 1 (비순환 섬유 영공간 소거)",
      polyAxisPca: "단일 차트 제1주성분 (PC1)",
      polyAxisHarm: "연산자 #414 SV3–4 고주파 배음 평면 (720° 2회전)",
      polyAxisDecomp: "연산자 #414·#1368 공통 읽기 평면 P12 (2차원)",
      polyPlay: "▶ 3단계 변환 재생",
      polyPause: "⏸ 일시정지",
      polyStage1: "① 단일 차트 PCA",
      polyStage12: "①→② 영공간 소거",
      polyStage2: "② MOLT 몫공간",
      polyStage23: "②→③ 접선 회전",
      polyStage3P: "③ +1 회전 완료",
      polyStage3M: "③ −1 회전 완료",
      polyStageHarm: "SV3–4 고주파 배음",
      polyStageDecomp: "도메인 × 서수 (P12)",
      polyTitleQuot: "MOLT 원형 몫공간 작업 평면과 직교 접선 쓰기 벡터",
      polyTitlePca: "단일 SASA 차트 선형 주성분 평면 (PC1 × PC2)",
      polyTitleRot: "MOLT 몫공간 위에서의 리 대수 접선 회전 결과",
      polyTitleHarm: "보조 특이 평면 SV3–4: 2회전 고주파 배음 (내적 빔 샤프닝)",
      polyTitleDecomp: "Top-12 희소 코드의 P12 분해: 도메인 오프셋 + 공유 서수 바늘",
      polyNullWeek: "차트 #1911 단독 투영: 토·일(8/28) 주말·'S' 편향 축",
      polyNullMonth: "비순환 계절·어휘 편차 (MOLT 영공간 소거)",
      polyBadgeHarm: "k=2 배음: 인접 원소 코사인 간섭 상쇄",
      polyBadgeDecompM: "도메인 #3933 오프셋 + 공유 서수 바늘(2.1~4.1×)",
      polyBadgeDecompW: "요일 #1272(28/28) 오프셋 + 동일 서수 바늘(2.3~5.4×)",
      polyDoseX: "접선 연산자 배수 α",
      polyDoseY: "실측 logit 위상 회전 (°)",
      polyDose: "배수",
      polyPhase: "위상 이동",
      polyAccP1: "+1 정확도",
      polyAccM1: "-1 정확도",
      ctxSlot: "선택 유닛",
      ctxSublayer: "하위 층",
      ctxRank: "유효 차원 / 정원",
      ctxRun: "평균 연속 활성",
      ctxKlRatio: "무작위 대조 대비 KL",
      ctxPath: "인과 경로",
      ctxToks: "토큰",
      ctxScatterX: "평균 연속 활성 길이 (토큰, 로그 눈금)",
      ctxScatterY: "유효 활성 부분공간 차원 (D)",
      ctxSpanY: "인과 logit 마진 점유율 (%)",
      ctxSpanLast: "단일 끝 토큰 [-1]",
      ctxSpanRand: "무작위 8차원 구간",
      ctxSpan1x: "느린 차트 구간 (1×)",
      ctxSpan2x: "느린 차트 구간 (2×)",
      ctxRecoilX: "주제 급전환 경계 기준 상대 토큰 위치 (Δt)",
      ctxRecoilY: "8차원 차트 내 투영 크기",
      ctxCosY: "느린 대역 · 빠른 대역 8차원 코사인",
      ctxRaw: "원시 잔차 투영",
      ctxSlow: "느린 대역 (잔류 이력)",
      ctxFast: "빠른 대역 (반평행 반동)",
      ctxReset: "경계 리셋 빠른 대역",
      ctxStackTok: "선택 토큰",
      ctxStackDepth: "괄호 중첩 깊이",
      ctxStackR2: "교차 검증 R²",
      ctxStackPush: "깊이 0→2 조향 (대 무작위)",
      ctxStackPop: "깊이 2→0 조향 (대 무작위)",
      ctxStackX: "차트 #333 첫째 주성분",
      ctxStackY: "차트 #333 둘째 주성분",
      ctxDepthProfileY: "중첩 깊이 d(t)",
      b4Layer: "선택 층",
      b4Type: "아키텍처",
      b4Replay: "리플레이 R²",
      b4Kl: "회로 KL",
      b4RW: "단일 차트 읽기 / 쓰기",
      b4Months: "달력 입력 / 변화량 R²",
      b4Iso: "부분 등거리 (실제 / 셔플)",
      b4AxisX: "Qwen3.5-4B 층 번호 (음영 기둥 = 전체 어텐션 8개 층)",
      b4YReplay: "정확 리플레이 R² (실선) · 1 − 회로 KL (점선)",
      b4YRW: "단일 차트 에너지 집중도 (%)",
      b4YMonths: "교차 검증 원형 R² 및 단일 (g→h) 인과 비율",
      b4YIso: "검출된 도메인 부분 등거리 사상 수",
      bmSelected: "선택 비교 지표",
      bmS5: "StateScope S5 (6차원 차트 + 랭크-6 연산자)",
      bmNeuron: "오라클 매칭 상위 6개 네이티브 뉴런 묶음",
      bmAdvantage: "구조적 격차",
      rvfSlot: "선택 가상 필드",
      rvfSublayer: "하위 층 · 발견 모드",
      rvfMerge: "병합 샤드 · 연산자 길드",
      rvfGate: "L+1 게이트 선택도",
      rvfPeak: "최대 인과 선택도",
      rvfPath: "서킷 요약",
      rvfAxisX: "Qwen3.5-2B 층 깊이 (음영 = 전체 어텐션 6개 층)",
      rvfAxisY: "최대 인과 선택도 (무작위 대비 ×, 로그 눈금)",
      rvfTitleChan: "선택 가상 필드의 개입 채널별 노름 매칭 무작위 대비 선택도 (×)",
      rvfTitle3D: "3차원 가상 필드 대 최강 단일 1차원 축 양방향 로짓 스윙 (nats)",
      rvfTitleFib: "추상 서수 차트 #2454('3')의 6차원 내부 에너지 분해 (%)",
      rvfChanAxis: "노름 매칭 무작위 부분공간 대비 선택도 배수 (점선 = 1.0×)",
      rvfFibAxis: "6차원 차트 내부 분산 점유율 (%)",
    }
  : {
      themeLight: "Light",
      themeDark: "Dark",
      archSublayer: "Active sublayer",
      archGate: "Inner multiplicative gate",
      archReplay: "Exact replay R²",
      archKl: "Circuit KL (nats)",
      archRead: "1-chart read share",
      archWrite: "1-chart write share",
      archDead: "Dead charts",
      archNameGdn: "GatedDeltaNet (Recurrent Linear Mixer)",
      archNameAttn: "Full-Attention (Cross-Token Softmax Mixer)",
      archNameMlp: "SwiGLU MLP (Channel-Gated Feedforward)",
      archResIn: "Input residual stream x_t",
      archSlowBox: "Slow-Band SASA (512 × 8-D, EMA α=1/32, top-4)",
      archFastBox: "Fast-Band SASA (4,096 × 6-D Stiefel charts, top-12)",
      archMoltBox: "Anchored 6-D MOLT (top-24 of 1,536 rank-6 operators)",
      archDeltaBox: "Output delta charts Δy (anchored fast-band 6-D writes)",
      archRoleGdn: "1-to-1 targeted single-register update",
      archRoleAttn: "Multi-chart context gather → anchored single-chart write",
      archRoleMlp: "Context-conditioned local nonlinear routing",
      archBarsSub: "4B held-out sublayer metrics (%)",
      archBarReplay: "Replay R²",
      archBarRead: "1-chart read",
      archBarWrite: "1-chart write",
      archHistX: "0.8B 288 native GDN head half-lives (tokens)",
      lcWidth: "Wrapping width",
      lcCross: "-2 logit crossing",
      lcTrigEnd: "Line-end trigger gate",
      lcSuppEnd: "Line-end suppressor gate",
      lcSteerC44: "Chart #3731 edit at c=44",
      lcAxisCount: "Characters on current line c",
      lcAxisGate: "Mean operator gate activation",
      lcAxisMargin: "Mean newline margin (logits)",
      lcClean100: "Clean run (W = 100)",
      lcEdit1x: "Chart #3731 edit (1×)",
      lcEdit2x: "Chart #3731 edit (2×)",
      lcRand2x: "Random 6-D control (2×)",
      lcChars: "chars",
      polyGroup: "Runtime chart code",
      polyPlane: "2-D plane variance share",
      polyK1: "Cyclic k=1 purity",
      polyHarm: "SV3–4 harmonic share",
      polyCos: "Radial–tangent cosine",
      polySwap: "2-operator swap shift",
      polyAcc: "Post-swap +1 acc.",
      polyAxis1: "First principal axis in chart",
      polyAxis2: "Second principal axis in chart",
      polyAxisQuot: "MOLT quotient axis 1 (nuisance fibers nulled)",
      polyAxisPca: "Single-chart principal axis 1 (PC1)",
      polyAxisHarm: "Op #414 SV3–4 harmonic plane (720° 2× winding)",
      polyAxisDecomp: "Shared Op #414/#1368 read plane P12 (2-D)",
      polyPlay: "▶ Play 3-Stage Morph",
      polyPause: "⏸ Pause",
      polyStage1: "① Single-Chart PCA",
      polyStage12: "①→② Nullspace",
      polyStage2: "② MOLT Quotient",
      polyStage23: "②→③ Rotating",
      polyStage3P: "③ +1 Rotated",
      polyStage3M: "③ −1 Rotated",
      polyStageHarm: "SV3–4 Harmonic",
      polyStageDecomp: "Domain × Ordinal (P12)",
      polyTitleQuot: "MOLT cyclic quotient workspace & orthogonal tangent writes",
      polyTitlePca: "Single-chart linear principal plane (PC1 × PC2)",
      polyTitleRot: "Lie-algebra tangent rotation on MOLT quotient ring",
      polyTitleHarm: "Secondary plane SV3–4: 2× winding k=2 harmonic (beam sharpener)",
      polyTitleDecomp: "Top-12 P12 decomposition: domain offset + shared ordinal needles",
      polyNullWeek: "Chart #1911 linear proj.: Sat/Sun (8/28) weekend/'S' axis",
      polyNullMonth: "Non-cyclic seasonal/lexical drift (nulled by MOLT)",
      polyBadgeHarm: "k=2 harmonic: sharpens dot-product lobe",
      polyBadgeDecompM: "Month #3933 offset + shared ordinal needles (2.1–4.1×)",
      polyBadgeDecompW: "Weekday #1272 (28/28) offset + same ordinal needles (2.3–5.4×)",
      polyDoseX: "Tangent operator multiplier α",
      polyDoseY: "Measured logit phase shift (°)",
      polyDose: "Multiplier",
      polyPhase: "Phase shift",
      polyAccP1: "+1 accuracy",
      polyAccM1: "-1 accuracy",
      ctxSlot: "Selected unit",
      ctxSublayer: "Sublayer",
      ctxRank: "Effective / nominal dim",
      ctxRun: "Mean active run",
      ctxKlRatio: "KL vs. random control",
      ctxPath: "Circuit path",
      ctxToks: "tokens",
      ctxScatterX: "Mean contiguous active run length (tokens, log scale)",
      ctxScatterY: "Effective active subspace rank (D)",
      ctxSpanY: "Causal logit-margin share (%)",
      ctxSpanLast: "Final token [-1] only",
      ctxSpanRand: "Random 8-D span",
      ctxSpan1x: "Slow 8-D span (1×)",
      ctxSpan2x: "Slow 8-D span (2×)",
      ctxRecoilX: "Tokens relative to abrupt topic switch (Δt)",
      ctxRecoilY: "8-D in-chart projection",
      ctxCosY: "8-D slow vs. fast cosine",
      ctxRaw: "Raw residual proj.",
      ctxSlow: "Slow bank (hysteresis)",
      ctxFast: "Fast bank (antiparallel recoil)",
      ctxReset: "Boundary-reset fast bank",
      ctxStackTok: "Selected token",
      ctxStackDepth: "Nesting depth",
      ctxStackR2: "Out-of-fold R²",
      ctxStackPush: "Push 0→2 shift (vs. rand)",
      ctxStackPop: "Pop 2→0 shift (vs. rand)",
      ctxStackX: "Chart #333 principal axis 1",
      ctxStackY: "Chart #333 principal axis 2",
      ctxDepthProfileY: "Nesting depth d(t)",
      b4Layer: "Selected layer",
      b4Type: "Architecture",
      b4Replay: "Exact replay R²",
      b4Kl: "Circuit KL",
      b4RW: "1-chart read / write",
      b4Months: "Months in / Δ R²",
      b4Iso: "Partial isos (real / shuf)",
      b4AxisX: "Qwen3.5-4B layer index (shaded bands = 8 Full-Attention layers)",
      b4YReplay: "Exact replay R² (solid) · 1 − Circuit KL (dashed)",
      b4YRW: "Single-chart energy concentration (%)",
      b4YMonths: "Cross-validated circular R² & single (g→h) share",
      b4YIso: "Out-of-fold domain partial isometries",
      bmSelected: "Selected benchmark",
      bmS5: "StateScope S5 (6-D chart + rank-6 op)",
      bmNeuron: "Oracle-matched top-6 native neurons",
      bmAdvantage: "Structural gap",
      rvfSlot: "Selected VF",
      rvfSublayer: "Sublayer · mode",
      rvfMerge: "Shards · op guild",
      rvfGate: "L+1 gate sel.",
      rvfPeak: "Peak selectivity",
      rvfPath: "Circuit summary",
      rvfAxisX: "Qwen3.5-2B layer depth (shaded = 6 Full-Attention layers)",
      rvfAxisY: "Peak causal selectivity (× vs. random, log scale)",
      rvfTitleChan: "Causal selectivity over norm-matched random subspaces across channels (×)",
      rvfTitle3D: "Full 3-D VF vs. strongest single 1-D axis half-swing (nats)",
      rvfTitleFib: "Ordinal shard #2454 ('3') 6-D internal variance breakdown (%)",
      rvfChanAxis: "Selectivity multiple vs. norm-matched random subspace (dashed = 1.0×)",
      rvfFibAxis: "Share of 6-D in-chart variance (%)",
    };

function initThemeToggle() {
  const btn = document.getElementById("theme-toggle");
  if (!btn) return;
  const root = document.documentElement;
  const isDarkNow = () => {
    const attr = root.getAttribute("data-theme");
    if (attr) return attr === "dark";
    return window.matchMedia("(prefers-color-scheme: dark)").matches;
  };
  const syncLabel = () => {
    btn.textContent = isDarkNow() ? L.themeLight : L.themeDark;
  };
  syncLabel();
  btn.addEventListener("click", () => {
    root.setAttribute("data-theme", isDarkNow() ? "light" : "dark");
    syncLabel();
  });
}

function setReadout(el, pairs) {
  if (!el) return;
  clear(el);
  for (const [k, v] of pairs) {
    el.append(h("span", {}, k, h("b", { text: v })));
  }
}

const VERDICT_LBL = IS_KO
  ? {
      strong: "강한 종단 인과",
      selective: "국면·선택적 인과",
      buffered: "하위층 강 · L23 완충",
      null: "귀무·중복 완충",
    }
  : {
      strong: "Strong causal",
      selective: "Regime-selective",
      buffered: "Sublayer-strong / L23 buffered",
      null: "Null / buffered",
    };

function renderSlotStrip(stripEl, units, selSlot, onPick) {
  if (!stripEl) return;
  clear(stripEl);
  for (const u of units) {
    const active = u.slot === selSlot;
    const btn = h(
      "button",
      {
        type: "button",
        class: "slot-chip",
        "aria-pressed": String(active),
        "data-slot": u.slot,
      },
      h("span", { class: `chip-dot ${u.verdict}` }),
      u.slot,
    );
    btn.addEventListener("click", () => onPick(u));
    stripEl.append(btn);
  }
}

function renderCircuitCard(cardEl, codeLabel, titleTxt, storyTxt, pathTxt, verdict) {
  if (!cardEl) return;
  cardEl.className = `circuit-card ${verdict}`;
  clear(cardEl);
  const head = h(
    "div",
    { class: "circuit-card-head" },
    h("code", { text: codeLabel }),
    h("span", { class: "circuit-card-title", text: titleTxt }),
    h("span", { class: `badge ${verdict}`, text: VERDICT_LBL[verdict] || verdict }),
  );
  const story = h("p", { class: "circuit-card-story", text: storyTxt || "" });
  const meta = h("div", { class: "circuit-card-meta", text: `${IS_KO ? "인과 배선 경로" : "Causal circuit path"}: ${pathTxt}` });
  cardEl.append(head, story, meta);
}

/* =========================================================================
   Figure 1: Coupled Architecture & Sublayer Modality Explorer
   ========================================================================= */
function initArchFigure(archData) {
  const fig = document.getElementById("fig-arch");
  if (!fig) return;
  const leftHost = document.getElementById("arch-diagram-plot");
  const rightHost = document.getElementById("arch-metrics-plot");
  const readout = document.getElementById("arch-readout");

  let mode = "gdn";
  let wLeft = 0;
  let wRight = 0;

  bindSeg(document.getElementById("arch-mode-seg"), (val) => {
    mode = val;
    drawAll();
  });

  function drawSchematic() {
    if (wLeft < 120) return;
    const width = wLeft;
    const height = 276;
    const m = archData.modalities[mode];
    const root = svg("svg", { width, height, viewBox: `0 0 ${width} ${height}`, role: "img", "aria-label": L.archSublayer });

    const pad = 12;
    const boxW = width - pad * 2;
    const halfW = Math.max(40, (boxW - 14) / 2);

    // Top: Residual stream x_t
    root.append(svg("rect", { x: pad, y: 8, width: boxW, height: 30, rx: 6, fill: "var(--surface-alt)", stroke: "var(--border)" }));
    root.append(svg("text", { x: width / 2, y: 27, "text-anchor": "middle", class: "strong-lbl" }, L.archResIn));

    // Split arrows to Slow & Fast SASA banks
    root.append(svg("path", { d: arrowPath(width * 0.3, 38, pad + halfW / 2, 56, 5), stroke: "var(--c-plum)", "stroke-width": 1.6, fill: "none" }));
    root.append(svg("path", { d: arrowPath(width * 0.7, 38, pad + halfW + 14 + halfW / 2, 56, 5), stroke: "var(--c-primary)", "stroke-width": 1.6, fill: "none" }));

    // Slow bank & Fast bank boxes
    root.append(svg("rect", { x: pad, y: 58, width: halfW, height: 46, rx: 6, fill: "var(--c-plum-soft)", stroke: "var(--c-plum)" }));
    root.append(svg("text", { x: pad + halfW / 2, y: 78, "text-anchor": "middle", class: "strong-lbl" }, IS_KO ? "느린 대역 SASA (512×8D)" : "Slow Bank (512×8-D)"));
    root.append(svg("text", { x: pad + halfW / 2, y: 94, "text-anchor": "middle", class: "mono-lbl" }, "EMA α=1/32 · k=4"));

    const fx = pad + halfW + 14;
    root.append(svg("rect", { x: fx, y: 58, width: halfW, height: 46, rx: 6, fill: "var(--c-primary-soft)", stroke: "var(--c-primary)" }));
    root.append(svg("text", { x: fx + halfW / 2, y: 78, "text-anchor": "middle", class: "strong-lbl" }, IS_KO ? "빠른 대역 SASA (4,096×6D)" : "Fast Bank (4,096×6-D)"));
    root.append(svg("text", { x: fx + halfW / 2, y: 94, "text-anchor": "middle", class: "mono-lbl" }, "x_t − ŝ_t · k=12"));

    // Read beams into MOLT sublayer (focused 1-chart for GDN vs multi-chart fan-in for Attn)
    if (mode === "attn") {
      for (const frac of [0.2, 0.38, 0.62, 0.82]) {
        root.append(svg("path", { d: arrowPath(pad + boxW * frac, 104, width / 2 + (frac - 0.5) * 70, 134, 4.5), stroke: "var(--c-amber)", "stroke-width": 1.5, fill: "none" }));
      }
    } else {
      root.append(svg("path", { d: arrowPath(pad + halfW * 0.55, 104, width * 0.42, 134, 5), stroke: "var(--c-plum)", "stroke-width": 1.5, "stroke-dasharray": "3 2", fill: "none" }));
      root.append(svg("path", { d: arrowPath(fx + halfW * 0.5, 104, width * 0.56, 134, 5.5), stroke: "var(--c-primary)", "stroke-width": 2.2, fill: "none" }));
    }

    // Center: Multiplicative-gated Sublayer + Anchored 6D MOLT
    const accent = mode === "gdn" ? "var(--c-teal)" : mode === "attn" ? "var(--c-amber)" : "var(--c-primary)";
    const soft = mode === "gdn" ? "var(--c-teal-soft)" : mode === "attn" ? "var(--c-amber-soft)" : "var(--c-primary-soft)";
    root.append(svg("rect", { x: pad, y: 136, width: boxW, height: 64, rx: 7, fill: soft, stroke: accent, "stroke-width": 1.6 }));
    root.append(svg("text", { x: width / 2, y: 155, "text-anchor": "middle", class: "strong-lbl" }, L.archMoltBox));
    root.append(svg("text", { x: width / 2, y: 173, "text-anchor": "middle", class: "mono-lbl" }, `${L.archGate}: ${m.gate_formula}`));
    const roleTxt = mode === "gdn" ? L.archRoleGdn : mode === "attn" ? L.archRoleAttn : L.archRoleMlp;
    root.append(svg("text", { x: width / 2, y: 190, "text-anchor": "middle" }, roleTxt));

    // Anchored write beam into Delta Fast Charts
    root.append(svg("path", { d: arrowPath(width / 2, 200, width / 2, 226, 5.5), stroke: accent, "stroke-width": 2.3, fill: "none" }));
    root.append(svg("rect", { x: pad, y: 228, width: boxW, height: 38, rx: 6, fill: "var(--surface-alt)", stroke: "var(--border)" }));
    root.append(svg("text", { x: width / 2, y: 251, "text-anchor": "middle", class: "strong-lbl" }, L.archDeltaBox));

    clear(leftHost).append(root);
  }

  function drawMetrics() {
    if (wRight < 120) return;
    const width = wRight;
    const height = 276;
    const M = { l: 42, r: 44, t: 22, b: 32 };
    const root = svg("svg", { width, height, role: "img", "aria-label": L.archBarsSub });

    // Upper half: 3-bar comparison for selected modality (Replay R2 %, 1-Chart Read %, 1-Chart Write %)
    const m = archData.modalities[mode];
    const topH = 108;
    const xBar = lin(0, 100, M.l + 58, width - M.r);
    root.append(svg("text", { x: M.l, y: 14, class: "axis-title" }, L.archBarsSub));
    const barSpecs = [
      [L.archBarReplay, m.write_r2_num, "var(--c-teal)", m.write_r2],
      [L.archBarRead, m.read_conc_num, "var(--c-primary)", m.read_conc],
      [L.archBarWrite, m.write_conc_num, "var(--c-amber)", m.write_conc],
    ];
    barSpecs.forEach(([lbl, val, col, txt], idx) => {
      const y = 26 + idx * 27;
      root.append(svg("text", { x: M.l + 52, y: y + 12, "text-anchor": "end" }, lbl));
      root.append(svg("rect", { x: xBar(0), y, width: xBar(100) - xBar(0), height: 15, rx: 3, fill: "var(--surface-alt)" }));
      root.append(svg("rect", { x: xBar(0), y, width: xBar(val) - xBar(0), height: 15, rx: 3, fill: col }));
      root.append(svg("text", { x: Math.min(width - 4, xBar(val) + 6), y: y + 12, class: "mono-lbl strong-lbl" }, txt));
    });

    // Lower half: 288 native GDN head half-lives histogram
    const hist = archData.gdn_native_heads.histogram;
    const bins = Object.entries(hist);
    const maxCnt = Math.max(...bins.map(([, c]) => Number(c)));
    const y0 = 242;
    const yTop = topH + 34;
    const yScale = lin(0, maxCnt * 1.12, y0, yTop);
    const step = (width - M.l - M.r) / bins.length;
    const bw = Math.max(8, step * 0.66);

    root.append(svg("path", { d: `M${M.l} ${y0}H${width - M.r}`, class: "zeroline" }));
    const binLabels = ["<2", "2–6", "6–24", "24–96", "≥96"];
    bins.forEach(([, cnt], i) => {
      const cx = M.l + (i + 0.5) * step;
      const v = Number(cnt);
      const yv = yScale(v);
      const shortLbl = binLabels[i] || String(i);
      root.append(svg("rect", { x: cx - bw / 2, y: yv, width: bw, height: y0 - yv, rx: 3, fill: mode === "gdn" ? "var(--c-teal)" : "var(--c-primary)", opacity: 0.85 }));
      root.append(svg("text", { x: cx, y: yv - 4, "text-anchor": "middle", class: "mono-lbl" }, String(v)));
      root.append(svg("text", { x: cx, y: y0 + 14, "text-anchor": "middle", class: "mono-lbl" }, shortLbl));
    });
    root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 3, "text-anchor": "middle", class: "axis-title" }, L.archHistX));

    clear(rightHost).append(root);
  }

  function drawAll() {
    const m = archData.modalities[mode];
    const name = mode === "gdn" ? L.archNameGdn : mode === "attn" ? L.archNameAttn : L.archNameMlp;
    setReadout(readout, [
      [L.archSublayer, name],
      [L.archReplay, m.write_r2],
      [L.archKl, m.kl_circuit],
      [L.archRead, m.read_conc],
      [L.archWrite, m.write_conc],
      [L.archDead, "0.0%"],
    ]);
    drawSchematic();
    drawMetrics();
  }

  onResize(leftHost, (w) => {
    wLeft = w;
    drawSchematic();
  });
  onResize(rightHost, (w) => {
    wRight = w;
    drawMetrics();
  });
  drawAll();
}

/* =========================================================================
   Figure 2: Dynamic Line-Counting Circuit (L8 -> L9 -> L12 -> L21)
   ========================================================================= */
function initLinecountFigure(lcData) {
  const fig = document.getElementById("fig-linecount");
  if (!fig) return;
  const gatesHost = document.getElementById("lc-gates-plot");
  const rightHost = document.getElementById("lc-right-plot");
  const readout = document.getElementById("lc-readout");

  let curW = "80";
  let curStage = "l21";
  let rightMode = "steer";
  let wLeft = 0;
  let wRight = 0;

  bindSeg(document.getElementById("lc-width-seg"), (v) => {
    curW = v;
    drawAll();
  });
  bindSeg(document.getElementById("lc-stage-seg"), (v) => {
    curStage = v;
    drawAll();
  });
  bindSeg(document.getElementById("lc-right-seg"), (v) => {
    rightMode = v;
    drawRight();
  });

  function drawGates() {
    if (wLeft < 120) return;
    const width = wLeft;
    const height = 252;
    const M = { l: 42, r: 14, t: 16, b: 36 };
    const x = lin(8, 102, M.l, width - M.r);
    const y = lin(0, 1.02, height - M.b, M.t);
    const root = svg("svg", { width, height, role: "img", "aria-label": L.lcAxisGate });

    for (const t of [0, 0.25, 0.5, 0.75, 1.0]) {
      root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: t === 0 ? "zeroline" : "gridline" }));
      root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, t.toFixed(2)));
    }
    for (const c of [10, 25, 40, 60, 80, 100]) {
      root.append(svg("text", { x: x(c), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, String(c)));
    }
    root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.lcAxisCount));

    const trigKey = curStage === "l21" ? "l21_trig" : "l12_trig";
    const suppKey = curStage === "l21" ? "l21_supp" : "l12_supp";

    // Ghost trigger curves at other 3 widths
    for (const ow of lcData.widths) {
      if (ow === curW) continue;
      const obw = lcData.by_width[ow];
      const pts = obw.gate_counts.map((c, i) => `${x(c).toFixed(1)} ${y(obw[trigKey][i]).toFixed(1)}`);
      root.append(svg("path", { d: `M${pts.join("L")}`, class: "ghost-curve" }));
    }

    const bw = lcData.by_width[curW];
    root.append(svg("path", { d: `M${x(bw.crossing)} ${M.t}V${height - M.b}`, class: "dash-ref" }));
    root.append(svg("path", { d: `M${x(Number(curW))} ${M.t}V${height - M.b}`, class: "dot-ref" }));

    const drawCurve = (vals, cls, col, opLabel) => {
      const pts = bw.gate_counts.map((c, i) => `${x(c).toFixed(1)} ${y(vals[i]).toFixed(1)}`);
      root.append(svg("path", { d: `M${pts.join("L")}`, class: cls }));
      bw.gate_counts.forEach((c, i) => {
        const dot = svg("circle", { cx: x(c), cy: y(vals[i]), r: 3.4, fill: col, stroke: "var(--surface)", "stroke-width": 1.1, class: "pt-hit" });
        dot.addEventListener("pointermove", (ev) =>
          showTip(ev, (node) => {
            node.append(h("div", {}, h("b", { text: opLabel })));
            node.append(h("div", {}, `${L.lcWidth}: `, h("b", { text: curW }), ` · c = `, h("b", { text: String(c) })));
            node.append(h("div", {}, `Gate: `, h("b", { text: vals[i].toFixed(3) })));
          }),
        );
        dot.addEventListener("pointerleave", hideTip);
        root.append(dot);
      });
    };

    if (curStage === "l21") {
      drawCurve(bw.l21_aux, "line-neutral", "var(--c-neutral)", "L21 Op #1499");
      drawCurve(bw.l21_supp, "line-plum", "var(--c-plum)", "L21 Op #418");
      drawCurve(bw.l21_trig, "line-amber", "var(--c-amber)", "L21 Op #994");
    } else {
      drawCurve(bw.l12_supp, "line-plum", "var(--c-plum)", "L12 Op #412");
      drawCurve(bw.l12_trig, "line-amber", "var(--c-amber)", "L12 Op #375");
    }

    clear(gatesHost).append(root);
  }

  function drawRight() {
    if (wRight < 120) return;
    const width = wRight;
    const height = 252;
    const M = { l: 42, r: 14, t: 16, b: 36 };
    const root = svg("svg", { width, height, role: "img", "aria-label": L.lcAxisMargin });

    if (rightMode === "steer") {
      const st = lcData.steering;
      const x = lin(10, 102, M.l, width - M.r);
      const y = lin(-8, 0.5, height - M.b, M.t);
      for (const t of [-8, -6, -4, -2, 0]) {
        root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: t === 0 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, String(t)));
      }
      for (const c of [12, 28, 44, 60, 76, 100]) {
        root.append(svg("text", { x: x(c), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, String(c)));
      }
      root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.lcAxisCount));
      root.append(svg("path", { d: `M${M.l} ${y(-2)}H${width - M.r}`, class: "dash-ref" }));
      root.append(svg("path", { d: `M${x(44)} ${M.t}V${height - M.b}`, class: "dot-ref" }));

      const specs = [
        [st.random_2x, "line-neutral", "var(--c-neutral)", L.lcRand2x],
        [st.clean_w100, "line-primary", "var(--c-primary)", L.lcClean100],
        [st.edit_1x, "line-plum", "var(--c-plum)", L.lcEdit1x],
        [st.edit_2x, "line-amber", "var(--c-amber)", L.lcEdit2x],
      ];
      for (const [vals, cls, col, lbl] of specs) {
        const pts = st.counts.map((c, i) => `${x(c).toFixed(1)} ${y(vals[i]).toFixed(1)}`);
        root.append(svg("path", { d: `M${pts.join("L")}`, class: cls }));
        st.counts.forEach((c, i) => {
          const dot = svg("circle", { cx: x(c), cy: y(vals[i]), r: c === 44 ? 4.4 : 2.8, fill: col, stroke: "var(--surface)", "stroke-width": 1.1, class: "pt-hit" });
          dot.addEventListener("pointermove", (ev) =>
            showTip(ev, (node) => {
              node.append(h("div", {}, h("b", { text: lbl })));
              node.append(h("div", {}, `c = `, h("b", { text: String(c) }), ` · Margin: `, h("b", { text: vals[i].toFixed(2) })));
            }),
          );
          dot.addEventListener("pointerleave", hideTip);
          root.append(dot);
        });
      }
    } else {
      // Model newline margin curves across all 4 wrapping widths
      const x = lin(6, 102, M.l, width - M.r);
      const y = lin(-7.5, 1.5, height - M.b, M.t);
      for (const t of [-6, -4, -2, 0]) {
        root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: t === -2 ? "dash-ref" : t === 0 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, String(t)));
      }
      for (const c of [10, 30, 50, 70, 90]) {
        root.append(svg("text", { x: x(c), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, String(c)));
      }
      root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.lcAxisCount));
      const wCols = { "40": ["line-teal", "var(--c-teal)"], "60": ["line-primary", "var(--c-primary)"], "80": ["line-amber", "var(--c-amber)"], "100": ["line-plum", "var(--c-plum)"] };
      for (const w of lcData.widths) {
        const bw = lcData.by_width[w];
        const [cls, col] = wCols[w];
        const pts = bw.margin_counts.map((c, i) => `${x(c).toFixed(1)} ${y(bw.margin[i]).toFixed(1)}`);
        root.append(svg("path", { d: `M${pts.join("L")}`, class: cls, opacity: w === curW ? 1 : 0.45 }));
        const lastIdx = bw.margin_counts.length - 1;
        root.append(svg("text", { x: x(bw.margin_counts[lastIdx]) - 2, y: y(bw.margin[lastIdx]) - 6, "text-anchor": "end", class: "mono-lbl strong-lbl", fill: col }, `W=${w}`));
      }
    }

    clear(rightHost).append(root);
  }

  function drawAll() {
    const bw = lcData.by_width[curW];
    const trigArr = curStage === "l21" ? bw.l21_trig : bw.l12_trig;
    const suppArr = curStage === "l21" ? bw.l21_supp : bw.l12_supp;
    const idx = Math.max(0, trigArr.length - 2);
    setReadout(readout, [
      [L.lcWidth, `${curW} ${L.lcChars}`],
      [L.lcCross, `${bw.crossing.toFixed(1)} ${L.lcChars}`],
      [L.lcTrigEnd, trigArr[idx].toFixed(3)],
      [L.lcSuppEnd, suppArr[idx].toFixed(3)],
      [L.lcSteerC44, `${lcData.steering.c44_delta_2x} logits`],
    ]);
    drawGates();
    drawRight();
  }

  onResize(gatesHost, (w) => {
    wLeft = w;
    drawGates();
  });
  onResize(rightHost, (w) => {
    wRight = w;
    drawRight();
  });
  drawAll();
}

/* =========================================================================
   Figure 3: Generic Polymorphic Cyclic Attention Operators (L19 / 4B L23)
   ========================================================================= */
function initPolymorphicFigure(polyData) {
  const fig = document.getElementById("fig-polymorphic");
  if (!fig) return;
  const circleHost = document.getElementById("poly-circle-plot");
  const doseHost = document.getElementById("poly-dose-plot");
  const readout = document.getElementById("poly-readout");
  const leftTitle = document.getElementById("poly-left-title");
  const projSeg = document.getElementById("poly-proj-seg");
  const stageSeg = document.getElementById("poly-stage-seg");
  const stageSlider = document.getElementById("poly-stage-slider");
  const stageOut = document.getElementById("poly-stage-out");
  const playBtn = document.getElementById("poly-play-btn");

  let curDom = "months";
  let curProj = "quotient";
  let curOp = "both";
  let morphT = 50; // 0 = Raw PCA, 50 = MOLT Quotient (Default), 100 = Tangent-Rotated
  let rafId = 0;
  let wCircle = 0;
  let wDose = 0;

  const easeInOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

  function setPressed(segEl, val) {
    if (!segEl) return;
    for (const b of segEl.querySelectorAll("button[data-value]")) {
      b.setAttribute("aria-pressed", String(b.dataset.value === val));
    }
  }

  function stopAnim() {
    if (rafId) {
      cancelAnimationFrame(rafId);
      rafId = 0;
    }
    if (playBtn) {
      playBtn.setAttribute("aria-pressed", "false");
      playBtn.textContent = L.polyPlay;
    }
  }

  function syncControls() {
    if (stageSlider) stageSlider.value = String(Math.round(morphT));
    if (curProj === "harmonic") {
      setPressed(projSeg, "harmonic");
      setPressed(stageSeg, "__none__");
      if (stageOut) stageOut.textContent = L.polyStageHarm;
      if (leftTitle) leftTitle.textContent = L.polyTitleHarm;
      return;
    }
    if (curProj === "decomp") {
      setPressed(projSeg, "decomp");
      setPressed(stageSeg, "__none__");
      if (stageOut) stageOut.textContent = L.polyStageDecomp;
      if (leftTitle) leftTitle.textContent = L.polyTitleDecomp;
      return;
    }
    setPressed(projSeg, morphT < 25 ? "pca" : "quotient");
    if (morphT <= 6) {
      setPressed(stageSeg, "0");
      if (stageOut) stageOut.textContent = L.polyStage1;
      if (leftTitle) leftTitle.textContent = L.polyTitlePca;
    } else if (morphT < 44) {
      setPressed(stageSeg, "__none__");
      if (stageOut) stageOut.textContent = L.polyStage12;
      if (leftTitle) leftTitle.textContent = L.polyTitleQuot;
    } else if (morphT <= 56) {
      setPressed(stageSeg, "50");
      if (stageOut) stageOut.textContent = L.polyStage2;
      if (leftTitle) leftTitle.textContent = L.polyTitleQuot;
    } else if (morphT < 94) {
      setPressed(stageSeg, "__none__");
      if (stageOut) stageOut.textContent = L.polyStage23;
      if (leftTitle) leftTitle.textContent = L.polyTitleRot;
    } else {
      setPressed(stageSeg, "100");
      if (stageOut) stageOut.textContent = curOp === "1368" ? L.polyStage3M : L.polyStage3P;
      if (leftTitle) leftTitle.textContent = L.polyTitleRot;
    }
  }

  function startAnim() {
    if (rafId) {
      stopAnim();
      return;
    }
    if (curProj === "harmonic" || curProj === "decomp") curProj = "quotient";
    morphT = 0;
    syncControls();
    drawAll();
    if (playBtn) {
      playBtn.setAttribute("aria-pressed", "true");
      playBtn.textContent = L.polyPause;
    }
    const t0 = performance.now();
    const tick = (now) => {
      const dt = now - t0;
      if (dt < 380) {
        morphT = 0;
      } else if (dt < 1900) {
        morphT = 50 * easeInOut((dt - 380) / 1520);
      } else if (dt < 2520) {
        morphT = 50;
      } else if (dt < 4040) {
        morphT = 50 + 50 * easeInOut((dt - 2520) / 1520);
      } else if (dt < 4450) {
        morphT = 100;
      } else {
        morphT = 100;
        stopAnim();
        syncControls();
        drawAll();
        return;
      }
      syncControls();
      drawCircle();
      drawDose();
      rafId = requestAnimationFrame(tick);
    };
    rafId = requestAnimationFrame(tick);
  }

  bindSeg(document.getElementById("poly-domain-seg"), (v) => {
    stopAnim();
    curDom = v;
    if (curProj !== "harmonic" && curProj !== "decomp" && morphT > 56) morphT = 50;
    syncControls();
    drawAll();
  });

  bindSeg(projSeg, (v) => {
    stopAnim();
    curProj = v;
    if (v === "pca") morphT = 0;
    else if (v === "quotient") morphT = 50;
    syncControls();
    drawAll();
  });

  bindSeg(document.getElementById("poly-op-seg"), (v) => {
    curOp = v;
    syncControls();
    drawCircle();
    drawDose();
  });

  bindSeg(stageSeg, (v) => {
    stopAnim();
    morphT = Number(v);
    curProj = morphT < 25 ? "pca" : "quotient";
    syncControls();
    drawAll();
  });

  if (stageSlider) {
    stageSlider.addEventListener("input", () => {
      stopAnim();
      morphT = Number(stageSlider.value);
      curProj = morphT < 25 ? "pca" : "quotient";
      syncControls();
      drawAll();
    });
  }

  if (playBtn) {
    playBtn.addEventListener("click", startAnim);
  }

  function rotPointSet(dom, u) {
    const stepArr = curOp === "1368" ? dom.step_minus_2d : dom.step_plus_2d;
    const raw = dom.quotient_2d.map((q, i) => [q[0] + u * stepArr[i][0], q[1] + u * stepArr[i][1]]);
    const rms = Math.sqrt(raw.reduce((acc, p) => acc + p[0] * p[0] + p[1] * p[1], 0) / Math.max(1, raw.length)) || 1;
    return raw.map((p) => [p[0] / rms, p[1] / rms]);
  }

  function drawCircle() {
    if (wCircle < 120) return;
    const dom = polyData.domains[curDom];
    const labels = IS_KO ? dom.labels_ko : dom.labels_en;
    const n = labels.length;
    const width = wCircle;
    const height = 294;
    const pad = 38;
    const cx = width / 2;
    const cy = (height - 14) / 2 + 4;

    const root = svg("svg", { width, height, role: "img", "aria-label": L.polyGroup });

    if (curProj === "decomp" && Array.isArray(dom.decomp_p12)) {
      const items = dom.decomp_p12;
      const allPts = [[0, 0]];
      for (const it of items) {
        const dv = it.p12_2d_vec_domain;
        const ov = it.p12_2d_vec_ordinal;
        allPts.push(dv, [dv[0] + ov[0], dv[1] + ov[1]], it.p12_2d_vec_total);
      }
      const minX = Math.min(...allPts.map((p) => p[0])) - 0.12;
      const maxX = Math.max(...allPts.map((p) => p[0])) + 0.16;
      const minY = Math.min(...allPts.map((p) => p[1])) - 0.14;
      const maxY = Math.max(...allPts.map((p) => p[1])) + 0.16;
      const padL = 34;
      const padR = width < 360 ? 74 : 92;
      const padT = 28;
      const padB = 30;
      const sc = Math.min((width - padL - padR) / Math.max(0.3, maxX - minX), (height - padT - padB) / Math.max(0.3, maxY - minY));
      const ox = padL + ((width - padL - padR) - (maxX - minX) * sc) / 2 - minX * sc;
      const oy = padT + ((height - padT - padB) - (maxY - minY) * sc) / 2 + maxY * sc;
      const X = (u) => ox + u * sc;
      const Y = (v) => oy - v * sc;

      root.append(svg("path", { d: `M${14} ${Y(0).toFixed(1)}H${width - 14}M${X(0).toFixed(1)} ${20}V${height - 24}`, class: "gridline" }));
      root.append(svg("text", { x: 10, y: 15, class: "mono-lbl", fill: "var(--c-plum)" }, curDom === "months" ? L.polyBadgeDecompM : L.polyBadgeDecompW));
      root.append(svg("text", { x: width - 8, y: height - 4, "text-anchor": "end", class: "axis-title" }, L.polyAxisDecomp));

      // Arc connecting total P12 tips across ordinal steps 2..5
      const totArc = items.map((it, idx) => `${idx === 0 ? "M" : "L"}${X(it.p12_2d_vec_total[0]).toFixed(1)} ${Y(it.p12_2d_vec_total[1]).toFixed(1)}`).join("");
      root.append(svg("path", { d: totArc, fill: "none", stroke: "var(--border)", "stroke-width": 1.3, "stroke-dasharray": "4 3" }));

      // Mean domain offset label
      const meanDx = items.reduce((s, it) => s + it.p12_2d_vec_domain[0], 0) / items.length;
      const meanDy = items.reduce((s, it) => s + it.p12_2d_vec_domain[1], 0) / items.length;
      const domAnchor = meanDx >= 0 ? "end" : "start";
      const domOffX = meanDx >= 0 ? -8 : -4;
      root.append(svg("text", { x: X(meanDx) + domOffX, y: Y(meanDy) - 9, "text-anchor": domAnchor, class: "mono-lbl strong-lbl", fill: "var(--c-plum)" }, `#${items[0].domain_chart}`));

      items.forEach((it, idx) => {
        const dv = it.p12_2d_vec_domain;
        const ov = it.p12_2d_vec_ordinal;
        const sv = [dv[0] + ov[0], dv[1] + ov[1]];
        const tv = it.p12_2d_vec_total;
        const shortName = labels[idx + 1] || it.val;
        const ratio = (it.p12_norm_ordinal / Math.max(0.01, it.p12_norm_domain)).toFixed(1);

        // 1. Domain offset arrow (origin -> dv) in plum
        root.append(svg("path", { d: arrowPath(X(0), Y(0), X(dv[0]), Y(dv[1]), 4.2), stroke: "var(--c-plum)", "stroke-width": 1.85, fill: "none", opacity: 0.9 }));
        // 2. Shared ordinal needle arrow (dv -> dv + ov) in amber
        root.append(svg("path", { d: arrowPath(X(dv[0]), Y(dv[1]), X(sv[0]), Y(sv[1]), 5.2), stroke: "var(--c-amber)", "stroke-width": 2.15, fill: "none" }));
        // 3. Subtle connector from 2-chart sum (dv + ov) to full Top-12 vector tv
        root.append(svg("path", { d: `M${X(sv[0]).toFixed(1)} ${Y(sv[1]).toFixed(1)}L${X(tv[0]).toFixed(1)} ${Y(tv[1]).toFixed(1)}`, stroke: "var(--muted)", "stroke-width": 1.2, "stroke-dasharray": "2 2" }));

        const dot = svg("circle", { cx: X(tv[0]), cy: Y(tv[1]), r: 4.5, fill: "var(--c-teal)", stroke: "var(--surface)", "stroke-width": 1.2, class: "pt-hit" });
        dot.addEventListener("pointermove", (ev) =>
          showTip(ev, (node) => {
            node.append(h("div", {}, h("b", { text: `${it.val}: #${it.domain_chart} + #${it.ordinal_chart}` })));
            node.append(
              h(
                "div",
                {},
                `1024-D share: Dom `,
                h("b", { text: `${(it.r1024_energy_share_domain_chart * 100).toFixed(1)}%` }),
                ` · Ord `,
                h("b", { text: `${(it.r1024_energy_share_ordinal_chart * 100).toFixed(1)}%` }),
              ),
            );
            node.append(
              h(
                "div",
                {},
                `P12 norm: Dom `,
                h("b", { text: it.p12_norm_domain.toFixed(3) }),
                ` · Ord `,
                h("b", { text: `${it.p12_norm_ordinal.toFixed(3)} (${ratio}×)` }),
              ),
            );
          }),
        );
        dot.addEventListener("pointerleave", hideTip);
        root.append(dot);

        const tipX = Math.max(X(sv[0]), X(tv[0]));
        const tipY = idx === 3 ? Math.max(Y(sv[1]), Y(tv[1])) + 12 : (Y(sv[1]) + Y(tv[1])) / 2 + 3.5;
        root.append(svg("text", { x: tipX + 7, y: tipY, "text-anchor": "start", class: "mono-lbl strong-lbl" }, `${shortName} (#${it.ordinal_chart})`));
      });

      clear(circleHost).append(root);
      return;
    }

    if (curProj === "harmonic") {
      const pts = dom.harmonic_2d;
      const maxR = Math.max(1.26, ...pts.map((p) => Math.hypot(p[0], p[1]))) || 1;
      const scale = (Math.min(width, height - 20) / 2 - pad) / maxR;
      const X = (u) => cx + u * scale;
      const Y = (v) => cy - v * scale;

      root.append(svg("path", { d: `M${pad - 10} ${cy}H${width - pad + 10}M${cx} ${18}V${height - 26}`, class: "gridline" }));
      root.append(svg("circle", { cx, cy, r: scale, fill: "none", class: "dot-ref" }));
      root.append(svg("text", { x: 10, y: 15, class: "mono-lbl", fill: "var(--c-teal)" }, L.polyBadgeHarm));
      root.append(svg("text", { x: width - 8, y: height - 4, "text-anchor": "end", class: "axis-title" }, L.polyAxisHarm));

      const star = pts.map((p, i) => `${i === 0 ? "M" : "L"}${X(p[0]).toFixed(1)} ${Y(p[1]).toFixed(1)}`).join("") + "Z";
      root.append(svg("path", { d: star, fill: "none", stroke: "var(--c-teal)", "stroke-width": 1.65, opacity: 0.78 }));

      pts.forEach((p, i) => {
        const nxt = pts[(i + 1) % n];
        const x0 = X(p[0]);
        const y0 = Y(p[1]);
        const xm = x0 + (X(nxt[0]) - x0) * 0.58;
        const ym = y0 + (Y(nxt[1]) - y0) * 0.58;
        root.append(svg("path", { d: arrowPath(x0, y0, xm, ym, 4.6), stroke: "var(--c-teal)", "stroke-width": 1.4, fill: "none", opacity: 0.75 }));
      });

      pts.forEach((p, i) => {
        const px = X(p[0]);
        const py = Y(p[1]);
        const rad = Math.hypot(p[0], p[1]) || 1;
        const lx = px + (p[0] / rad) * 16;
        const ly = py - (p[1] / rad) * 14 + 3.5;
        const dot = svg("circle", { cx: px, cy: py, r: 4.1, fill: "var(--c-teal)", stroke: "var(--surface)", "stroke-width": 1.2, class: "pt-hit" });
        dot.addEventListener("pointermove", (ev) =>
          showTip(ev, (node) => {
            node.append(h("div", {}, h("b", { text: labels[i] }), ` → `, h("b", { text: labels[(i + 1) % n] }), ` (SV3–4)`));
            node.append(h("div", {}, `${L.polyHarm}: `, h("b", { text: dom.k23_harmonic })));
          }),
        );
        dot.addEventListener("pointerleave", hideTip);
        root.append(dot);
        root.append(svg("text", { x: lx, y: ly, "text-anchor": "middle", class: "strong-lbl" }, labels[i]));
      });

      clear(circleHost).append(root);
      return;
    }

    // Morph mode: t in [0, 1], s = stage 1->2 (PCA -> Quotient), u = stage 2->3 (Quotient -> Rotated)
    const t = Math.min(1, Math.max(0, morphT / 100));
    const s = Math.min(1, Math.max(0, t / 0.5));
    const u = Math.min(1, Math.max(0, (t - 0.5) / 0.5));

    const maxPca = Math.max(1.28, ...dom.pca_2d.map((p) => Math.hypot(p[0], p[1])));
    const maxQuot = 1.24;
    const curMaxR = maxPca * (1 - s) + maxQuot * s;
    const scale = (Math.min(width, height - 20) / 2 - pad) / curMaxR;
    const X = (vx) => cx + vx * scale;
    const Y = (vy) => cy - vy * scale;

    root.append(svg("path", { d: `M${pad - 10} ${cy}H${width - pad + 10}M${cx} ${18}V${height - 26}`, class: "gridline" }));
    if (s > 0.04) {
      root.append(svg("circle", { cx, cy, r: scale, fill: "none", class: "dot-ref", opacity: (0.88 * s).toFixed(2) }));
    }
    root.append(svg("text", { x: width - 8, y: height - 4, "text-anchor": "end", class: "axis-title" }, s < 0.45 ? L.polyAxisPca : L.polyAxisQuot));

    // Nullspace fiber callout (visible in Raw PCA, collapses & fades out as s -> 1)
    if (s < 0.92) {
      const opNull = ((1 - s) * 0.92).toFixed(2);
      if (curDom === "weekdays") {
        const xL = X(-0.62 * (1 - s));
        const xR = X(1.48 * (1 - s));
        const yBar = Math.min(height - 32, cy + scale * 0.72);
        root.append(svg("path", { d: `M${xL.toFixed(1)} ${yBar.toFixed(1)}H${xR.toFixed(1)}`, stroke: "var(--c-plum)", "stroke-width": 1.35, "stroke-dasharray": "4 3", opacity: opNull }));
        root.append(svg("text", { x: ((xL + xR) / 2).toFixed(1), y: (yBar + 13).toFixed(1), "text-anchor": "middle", class: "mono-lbl", fill: "var(--c-plum)", opacity: opNull }, L.polyNullWeek));
      } else {
        root.append(svg("text", { x: 10, y: 15, class: "mono-lbl", opacity: opNull }, L.polyNullMonth));
      }
    }

    const basePts = dom.pca_2d.map((p, i) => [
      p[0] * (1 - s) + dom.quotient_2d[i][0] * s,
      p[1] * (1 - s) + dom.quotient_2d[i][1] * s,
    ]);
    const activePts = u > 0 ? rotPointSet(dom, u) : basePts;
    const rotCol = curOp === "1368" ? "var(--c-plum)" : "var(--c-amber)";

    // Stationary hollow reference slots & outer ring labels during rotation (u > 0.02)
    if (u > 0.02) {
      const refRing = dom.quotient_2d.map((p, i) => `${i === 0 ? "M" : "L"}${X(p[0]).toFixed(1)} ${Y(p[1]).toFixed(1)}`).join("") + "Z";
      root.append(svg("path", { d: refRing, fill: "none", stroke: "var(--border)", "stroke-width": 1.15, "stroke-dasharray": "3 3" }));
      dom.quotient_2d.forEach((p, i) => {
        const qx = X(p[0]);
        const qy = Y(p[1]);
        const rad = Math.hypot(p[0], p[1]) || 1;
        const lx = qx + (p[0] / rad) * 16.5;
        const ly = qy - (p[1] / rad) * 14.5 + 3.5;
        root.append(svg("circle", { cx: qx, cy: qy, r: 4.1, fill: "var(--surface)", stroke: "var(--muted)", "stroke-width": 1.35 }));
        root.append(svg("text", { x: lx, y: ly, "text-anchor": "middle", class: "strong-lbl" }, labels[i]));
      });
    }

    // Polygon connecting active points
    const ring = activePts.map((p, i) => `${i === 0 ? "M" : "L"}${X(p[0]).toFixed(1)} ${Y(p[1]).toFixed(1)}`).join("") + "Z";
    root.append(svg("path", { d: ring, fill: "none", stroke: u > 0.02 ? rotCol : "var(--border)", "stroke-width": 1.35, opacity: u > 0.02 ? 0.45 : 0.92 }));

    // In Raw PCA (s <= 0.15), show faint dashed +1/-1 transition chords to expose the zig-zag crossing
    if (s <= 0.15) {
      basePts.forEach((p, i) => {
        const next = basePts[(i + 1) % n];
        const prev = basePts[(i - 1 + n) % n];
        const x0 = X(p[0]);
        const y0 = Y(p[1]);
        if (curOp === "both" || curOp === "414") {
          const tx = x0 + (X(next[0]) - x0) * 0.52;
          const ty = y0 + (Y(next[1]) - y0) * 0.52;
          root.append(svg("path", { d: arrowPath(x0, y0, tx, ty, 4.8), stroke: "var(--c-amber)", "stroke-width": 1.5, "stroke-dasharray": "3 2", fill: "none", opacity: (1 - s * 5).toFixed(2) }));
        }
        if (curOp === "both" || curOp === "1368") {
          const tx = x0 + (X(prev[0]) - x0) * 0.42;
          const ty = y0 + (Y(prev[1]) - y0) * 0.42;
          root.append(svg("path", { d: arrowPath(x0, y0, tx, ty, 4.4), stroke: "var(--c-plum)", "stroke-width": 1.35, "stroke-dasharray": "3 2", fill: "none", opacity: (1 - s * 5).toFixed(2) }));
        }
      });
    }

    // Empirical 90-degree MOLT tangent vectors in Quotient Workspace
    if (s > 0.15 && u < 0.96) {
      const tanOp = (Math.min(1, (s - 0.15) / 0.45) * (1 - 0.68 * u)).toFixed(2);
      const vScale = curDom === "months" ? 0.31 : 0.58;
      basePts.forEach((p, i) => {
        const x0 = X(p[0]);
        const y0 = Y(p[1]);
        if (curOp === "both" || curOp === "414") {
          const v = dom.step_plus_2d[i];
          const tx = X(p[0] + v[0] * vScale);
          const ty = Y(p[1] + v[1] * vScale);
          root.append(svg("path", { d: arrowPath(x0, y0, tx, ty, 5.2), stroke: "var(--c-amber)", "stroke-width": 1.95, fill: "none", opacity: tanOp }));
        }
        if (curOp === "both" || curOp === "1368") {
          const v = dom.step_minus_2d[i];
          const tx = X(p[0] + v[0] * vScale);
          const ty = Y(p[1] + v[1] * vScale);
          root.append(svg("path", { d: arrowPath(x0, y0, tx, ty, 4.8), stroke: "var(--c-plum)", "stroke-width": 1.7, fill: "none", opacity: tanOp }));
        }
      });
    }

    // Curved Lie-group rotation trails along Quotient Ring during Stage 2 -> 3 (u > 0.03)
    if (u > 0.03) {
      const steps = 6;
      const samples = [];
      for (let k = 0; k <= steps; k++) {
        samples.push(rotPointSet(dom, (u * k) / steps));
      }
      for (let i = 0; i < n; i++) {
        const dArc = samples.map((sp, k) => `${k === 0 ? "M" : "L"}${X(sp[i][0]).toFixed(1)} ${Y(sp[i][1]).toFixed(1)}`).join("");
        root.append(svg("path", { d: dArc, fill: "none", stroke: rotCol, "stroke-width": 2.2, opacity: 0.86 }));
        const pPrev = samples[steps - 1][i];
        const pEnd = samples[steps][i];
        root.append(svg("path", { d: arrowPath(X(pPrev[0]), Y(pPrev[1]), X(pEnd[0]), Y(pEnd[1]), 5.0), stroke: rotCol, "stroke-width": 2.0, fill: "none" }));
      }
    }

    // Active vertex dots (and labels when not in rotated landmark mode)
    activePts.forEach((p, i) => {
      const px = X(p[0]);
      const py = Y(p[1]);
      const rad = Math.hypot(p[0], p[1]) || 1;
      const dot = svg("circle", {
        cx: px,
        cy: py,
        r: u > 0.02 && i === 0 ? 5.1 : 4.2,
        fill: u > 0.02 ? rotCol : "var(--ink)",
        stroke: "var(--surface)",
        "stroke-width": 1.25,
        class: "pt-hit",
      });
      dot.addEventListener("pointermove", (ev) =>
        showTip(ev, (node) => {
          node.append(h("div", {}, h("b", { text: labels[i] }), ` → (+1) `, h("b", { text: labels[(i + 1) % n] }), ` / (−1) `, h("b", { text: labels[(i - 1 + n) % n] })));
          node.append(h("div", {}, `${L.polyK1}: `, h("b", { text: s < 0.45 ? dom.k1_pca : dom.k1_quotient }), ` · cos(W,M₀): `, h("b", { text: dom.cos_m0 })));
        }),
      );
      dot.addEventListener("pointerleave", hideTip);
      root.append(dot);

      if (u <= 0.02) {
        let lx = px + (p[0] / rad) * 16.5;
        let ly = py - (p[1] / rad) * 14.5 + 3.5;
        // Disambiguate tight weekday PCA cluster (Mon..Fri) when s < 0.35
        if (curDom === "weekdays" && s < 0.35) {
          const wOff = [
            [11, -13],  // Mon (up-right)
            [15, 11],   // Tue (down-right)
            [-17, -4],  // Wed (left)
            [-14, 14],  // Thu (down-left)
            [-18, 4],   // Fri (mid-left)
            [16, -4],   // Sat
            [16, 8],    // Sun
          ][i];
          const w = 1 - s / 0.35;
          lx = lx * (1 - w) + (px + wOff[0]) * w;
          ly = ly * (1 - w) + (py + wOff[1]) * w;
        }
        root.append(svg("text", { x: lx, y: ly, "text-anchor": "middle", class: "strong-lbl" }, labels[i]));
      } else if (i === 0) {
        // Highlight tracked element 0 (Jan / Mon) gliding inside the ring toward slot 1 (Feb / Tue)
        const ix = px - (p[0] / rad) * 17;
        const iy = py + (p[1] / rad) * 14 + 3.5;
        root.append(svg("text", { x: ix, y: iy, "text-anchor": "middle", class: "mono-lbl strong-lbl", style: `fill:${rotCol}` }, `●${labels[0]}`));
      }
    });

    clear(circleHost).append(root);
  }

  function interpPhase(dom, alpha) {
    const ds = dom.doses;
    const ps = dom.phase_deg;
    if (alpha <= ds[0]) return ps[0];
    if (alpha >= ds[ds.length - 1]) return ps[ds.length - 1];
    for (let i = 0; i < ds.length - 1; i++) {
      if (alpha >= ds[i] && alpha <= ds[i + 1]) {
        const f = (alpha - ds[i]) / (ds[i + 1] - ds[i] || 1);
        return ps[i] + f * (ps[i + 1] - ps[i]);
      }
    }
    return 0;
  }

  function drawDose() {
    if (wDose < 120) return;
    const dom = polyData.domains[curDom];
    const width = wDose;
    const height = 294;
    const M = { l: 44, r: 14, t: 16, b: 36 };
    const x = lin(-4.2, 6.2, M.l, width - M.r);
    const y = lin(-95, 95, height - M.b, M.t);
    const root = svg("svg", { width, height, role: "img", "aria-label": L.polyDoseY });

    for (const t of [-90, -45, 0, 45, 90]) {
      const cls = Math.abs(t) === 90 ? "dash-ref" : t === 0 ? "zeroline" : "gridline";
      root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: cls }));
      root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, `${t > 0 ? "+" : ""}${t}°`));
    }
    for (const sgn of [1, -1]) {
      const st = sgn * dom.step_deg;
      root.append(svg("path", { d: `M${M.l} ${y(st)}H${width - M.r}`, class: "dot-ref" }));
      root.append(svg("text", { x: width - M.r - 3, y: y(st) - 4, "text-anchor": "end", class: "mono-lbl" }, `${st > 0 ? "+" : ""}${st.toFixed(1)}°`));
    }
    dom.doses.forEach((d, i) => {
      root.append(svg("text", { x: x(d), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, dom.dose_labels[i]));
    });
    root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.polyDoseX));
    root.append(svg("path", { d: `M${x(1)} ${M.t}V${height - M.b}`, class: "dot-ref" }));

    const pts = dom.doses.map((d, i) => `${x(d).toFixed(1)} ${y(dom.phase_deg[i]).toFixed(1)}`);
    root.append(svg("path", { d: `M${pts.join("L")}`, class: "line-amber" }));
    dom.doses.forEach((d, i) => {
      const dot = svg("circle", { cx: x(d), cy: y(dom.phase_deg[i]), r: d === 1 ? 4.8 : 3.3, fill: d === 1 ? "var(--surface)" : "var(--c-amber)", stroke: "var(--c-amber)", "stroke-width": d === 1 ? 2.2 : 1.1, class: "pt-hit" });
      dot.addEventListener("pointermove", (ev) =>
        showTip(ev, (node) => {
          node.append(h("div", {}, `${L.polyDose}: `, h("b", { text: dom.dose_labels[i] }), ` · ${L.polyPhase}: `, h("b", { text: `${dom.phase_deg[i] >= 0 ? "+" : ""}${dom.phase_deg[i].toFixed(1)}°` })));
          node.append(h("div", {}, `${L.polyAccP1}: `, h("b", { text: `${dom.acc_plus1[i]}%` }), ` · ${L.polyAccM1}: `, h("b", { text: `${dom.acc_minus1[i]}%` })));
        }),
      );
      dot.addEventListener("pointerleave", hideTip);
      root.append(dot);
    });

    // Live synchronized dose cursor during Stage 2 -> 3 tangent rotation
    const u = curProj === "harmonic" || curProj === "decomp" ? 0 : Math.min(1, Math.max(0, (morphT - 50) / 50));
    if (u > 0.01) {
      const sgn = curOp === "1368" ? -1 : 1;
      const alpha = sgn * u * dom.rot_dose;
      const ph = interpPhase(dom, alpha);
      const col = curOp === "1368" ? "var(--c-plum)" : "var(--c-primary)";
      root.append(svg("path", { d: `M${x(alpha).toFixed(1)} ${M.t}V${height - M.b}`, stroke: col, "stroke-width": 1.4, "stroke-dasharray": "3 3" }));
      root.append(svg("circle", { cx: x(alpha), cy: y(ph), r: 6.2, fill: "none", stroke: col, "stroke-width": 2.2 }));
      const lblX = alpha > 2.0 ? x(alpha) - 9 : x(alpha) + 9;
      const anchor = alpha > 2.0 ? "end" : "start";
      const lblY = ph > 52 ? y(ph) + 17 : Math.max(M.t + 14, y(ph) - 8);
      root.append(svg("text", { x: lblX, y: lblY, "text-anchor": anchor, class: "mono-lbl strong-lbl", style: `fill:${col}` }, `${alpha >= 0 ? "+" : ""}${alpha.toFixed(1)}× (${ph >= 0 ? "+" : ""}${ph.toFixed(1)}°)`));
    }

    clear(doseHost).append(root);
  }

  function drawAll() {
    const dom = polyData.domains[curDom];
    const isPca = curProj !== "harmonic" && curProj !== "decomp" && morphT < 25;
    const grpTxt =
      curDom === "weekdays"
        ? isPca
          ? `#1911 (8/28 PCA)`
          : `#1272 (28/28) + Ord`
        : curProj === "decomp"
          ? `#${dom.g0} + Ord (N=${dom.n})`
          : `#${dom.g0} (N=${dom.n})`;
    setReadout(readout, [
      [L.polyGroup, grpTxt],
      [L.polyK1, isPca ? `${dom.k1_pca} (PCA)` : `${dom.k1_quotient} (SV1–2)`],
      [L.polyHarm, curDom === "weekdays" ? `${dom.k2_harmonic} (k=2)` : `${dom.k23_harmonic} (k=2,3)`],
      [L.polyCos, dom.cos_m0],
      [L.polySwap, `${dom.swap_deg} (${dom.swap_acc})`],
    ]);
    drawCircle();
    drawDose();
  }

  onResize(circleHost, (w) => {
    wCircle = w;
    drawCircle();
  });
  onResize(doseHost, (w) => {
    wDose = w;
    drawDose();
  });
  syncControls();
  drawAll();
}

/* =========================================================================
   Figure 4: Slow Contextual Manifolds, Boundary Recoil & Bracket Stack
   ========================================================================= */
function initContextualFigure(ctxData) {
  const fig = document.getElementById("fig-contextual");
  if (!fig) return;
  const leftHost = document.getElementById("ctx-left-plot");
  const rightHost = document.getElementById("ctx-right-plot");
  const readout = document.getElementById("ctx-readout");
  const waveCtrl = document.getElementById("ctx-wave-ctrl");
  const slotStrip = document.getElementById("ctx-slot-strip");
  const circuitCard = document.getElementById("ctx-circuit-card");
  const stackCtrl = document.getElementById("ctx-stack-ctrl");
  const stackSlider = document.getElementById("ctx-stack-slider");
  const stackOut = document.getElementById("ctx-stack-out");

  let curTab = "audit";
  let curWave = "w1";
  let selUnit = ctxData.units[9]; // default U10 (9.05x math router!)
  let tokIdx = 16; // deep inside nested parens (t3 + t4)
  let wLeft = 0;
  let wRight = 0;

  const getActiveUnits = () => (curWave === "w2" && Array.isArray(ctxData.units_wave2) ? ctxData.units_wave2 : ctxData.units);

  if (stackSlider) {
    stackSlider.max = String(ctxData.stack_l12.tokens.length - 1);
    stackSlider.value = String(tokIdx);
    stackSlider.addEventListener("input", () => {
      tokIdx = Number(stackSlider.value);
      drawAll();
    });
  }

  bindSeg(document.getElementById("ctx-tab-seg"), (v) => {
    curTab = v;
    if (stackCtrl) stackCtrl.hidden = curTab !== "stack";
    if (waveCtrl) waveCtrl.hidden = curTab !== "audit";
    if (slotStrip) slotStrip.hidden = curTab !== "audit";
    if (circuitCard) circuitCard.hidden = curTab !== "audit";
    drawAll();
  });

  bindSeg(document.getElementById("ctx-wave-seg"), (v) => {
    curWave = v;
    const list = getActiveUnits();
    selUnit = curWave === "w2" ? list[1] || list[0] : list[9] || list[0];
    drawAll();
  });

  function drawAudit() {
    if (wLeft >= 120) {
      const width = wLeft;
      const height = 264;
      const M = { l: 42, r: 16, t: 18, b: 38 };
      // Log10 scale for run_len (1.0 .. 100.0)
      const xLog = (rl) => lin(0, 2.02, M.l, width - M.r)(Math.log10(Math.max(1, rl)));
      const y = lin(0.8, 5.55, height - M.b, M.t);
      const root = svg("svg", { width, height, role: "img", "aria-label": L.ctxScatterY });

      for (const r of [1, 2, 3, 4, 5]) {
        root.append(svg("path", { d: `M${M.l} ${y(r)}H${width - M.r}`, class: r === 1 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(r) + 3.5, "text-anchor": "end", class: "mono-lbl" }, `${r}D`));
      }
      for (const tk of [1, 2, 5, 10, 20, 50, 100]) {
        root.append(svg("text", { x: xLog(tk), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, String(tk)));
      }
      root.append(svg("path", { d: `M${xLog(2.2)} ${M.t}V${height - M.b}`, class: "dash-ref" }));
      root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.ctxScatterX));

      const catCol = {
        slow_chart: "var(--c-plum)",
        fast_chart: "var(--c-primary)",
        slow_op: "var(--c-amber)",
        fast_op: "var(--c-teal)",
      };
      for (const u of getActiveUnits()) {
        const cx = xLog(u.run_len);
        const cy = y(u.eff_rank);
        const chosen = u.slot === selUnit.slot;
        const dot = svg("circle", {
          cx,
          cy,
          r: chosen ? 6.5 : 4.6,
          fill: catCol[u.cat],
          stroke: chosen ? "var(--ink)" : "var(--surface)",
          "stroke-width": chosen ? 2.1 : 1.1,
          class: "pt-hit",
        });
        dot.addEventListener("click", () => {
          selUnit = u;
          drawAll();
        });
        dot.addEventListener("pointermove", (ev) =>
          showTip(ev, (node) => {
            node.append(h("div", {}, h("b", { text: `${u.slot} (${u.node} #${u.unit_id})` })));
            node.append(h("div", { text: IS_KO ? u.title_ko : u.title_en }));
            node.append(h("div", {}, `Rank: `, h("b", { text: `${u.eff_rank}D` }), ` · Run: `, h("b", { text: `${u.run_len}t` }), ` · KL: `, h("b", { text: `${u.kl_ratio}×` })));
          }),
        );
        dot.addEventListener("pointerleave", hideTip);
        root.append(dot);
        let dx = u.run_len > 30 ? -8 : 7;
        let dy = 3;
        if (u.slot === "U08") { dx = -2; dy = -8; }
        else if (u.slot === "U16") { dx = 8; dy = 2; }
        else if (u.slot === "U13") dy = 11;
        else if (u.slot === "U05") dy = -4;
        else if (u.slot === "U07") dy = 5;
        else if (u.slot === "U21") { dx = 8; dy = 11; }
        else if (u.slot === "U24") { dx = 8; dy = 4; }
        else if (u.slot === "U19") { dx = -8; dy = 12; }
        else if (u.slot === "U17") { dx = -8; dy = -5; }
        root.append(svg("text", { x: cx + dx, y: cy + dy, "text-anchor": u.run_len > 30 ? "end" : "start", class: chosen ? "mono-lbl strong-lbl" : "mono-lbl" }, u.slot));
      }
      clear(leftHost).append(root);
    }

    if (wRight >= 120) {
      const sv = ctxData.span_vs_last;
      const width = wRight;
      const height = 264;
      const M = { l: 42, r: 14, t: 18, b: 38 };
      const y = lin(-4, 52, height - M.b, M.t);
      const step = (width - M.l - M.r) / sv.slots.length;
      const bw = Math.max(6, Math.min(18, step * 0.18));
      const root = svg("svg", { width, height, role: "img", "aria-label": L.ctxSpanY });

      for (const t of [0, 15, 30, 45]) {
        root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: t === 0 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, `${t}%`));
      }
      sv.slots.forEach((lbl, i) => {
        const cx = M.l + (i + 0.5) * step;
        const series = [
          [sv.last_token[i], "var(--c-neutral)", L.ctxSpanLast],
          [sv.random_span[i], "var(--border)", L.ctxSpanRand],
          [sv.span_1x[i], "var(--c-plum)", L.ctxSpan1x],
          [sv.span_2x[i], "var(--c-amber)", L.ctxSpan2x],
        ];
        series.forEach(([val, col, sName], j) => {
          const x0 = cx + (j - 2) * (bw + 2);
          const yTop = y(Math.max(0, val));
          const yBot = y(Math.min(0, val));
          const bar = svg("rect", { x: x0, y: yTop, width: bw, height: Math.max(1.5, yBot - yTop), rx: 2, fill: col, class: "pt-hit" });
          bar.addEventListener("pointermove", (ev) =>
            showTip(ev, (node) => {
              node.append(h("div", {}, h("b", { text: lbl })));
              node.append(h("div", {}, `${sName}: `, h("b", { text: `${val.toFixed(1)}%` })));
            }),
          );
          bar.addEventListener("pointerleave", hideTip);
          root.append(bar);
        });
        root.append(svg("text", { x: cx + 1.5 * (bw + 2), y: y(sv.span_2x[i]) - 5, "text-anchor": "middle", class: "mono-lbl strong-lbl" }, `${sv.span_2x[i]}%`));
        root.append(svg("text", { x: cx, y: height - M.b + 16, "text-anchor": "middle", class: "mono-lbl" }, lbl.split(" ")[0]));
      });
      root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.ctxSpanY));
      clear(rightHost).append(root);
    }
  }

  function drawRecoil() {
    const rc = ctxData.recoil_l16;
    if (wLeft >= 120) {
      const width = wLeft;
      const height = 264;
      const M = { l: 42, r: 14, t: 18, b: 38 };
      const x = lin(rc.dt[0], rc.dt[rc.dt.length - 1], M.l, width - M.r);
      const y = lin(-0.7, 1.25, height - M.b, M.t);
      const root = svg("svg", { width, height, role: "img", "aria-label": L.ctxRecoilY });

      for (const t of [-0.5, 0, 0.5, 1.0]) {
        root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: t === 0 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, t.toFixed(1)));
      }
      for (const dt of [-20, -10, 0, 10, 20]) {
        root.append(svg("text", { x: x(dt), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, String(dt)));
      }
      root.append(svg("path", { d: `M${x(0)} ${M.t}V${height - M.b}`, class: "dash-ref" }));
      root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.ctxRecoilX));

      const curves = [
        [rc.raw, "line-neutral"],
        [rc.slow, "line-plum"],
        [rc.fast, "line-amber"],
        [rc.rst_fast, "line-teal"],
      ];
      for (const [arr, cls] of curves) {
        const pts = rc.dt.map((d, i) => `${x(d).toFixed(1)} ${y(arr[i]).toFixed(1)}`);
        root.append(svg("path", { d: `M${pts.join("L")}`, class: cls }));
      }
      clear(leftHost).append(root);
    }

    if (wRight >= 120) {
      const width = wRight;
      const height = 264;
      const M = { l: 42, r: 14, t: 18, b: 38 };
      const x = lin(rc.dt[0], rc.dt[rc.dt.length - 1], M.l, width - M.r);
      const y = lin(-0.7, 0.85, height - M.b, M.t);
      const root = svg("svg", { width, height, role: "img", "aria-label": L.ctxCosY });

      for (const t of [-0.5, 0, 0.5]) {
        root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: t === 0 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, t.toFixed(1)));
      }
      for (const dt of [-20, -10, 0, 10, 20]) {
        root.append(svg("text", { x: x(dt), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, String(dt)));
      }
      root.append(svg("path", { d: `M${x(0)} ${M.t}V${height - M.b}`, class: "dash-ref" }));
      root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.ctxCosY));

      const pts = rc.dt.map((d, i) => `${x(d).toFixed(1)} ${y(rc.cos_sf[i]).toFixed(1)}`);
      root.append(svg("path", { d: `M${pts.join("L")}`, class: "line-primary" }));
      clear(rightHost).append(root);
    }
  }

  function drawStack() {
    const stk = ctxData.stack_l12;
    const depthCol = ["var(--c-neutral)", "var(--c-primary)", "var(--c-plum)", "var(--c-amber)"];
    if (stackOut) stackOut.textContent = `[${tokIdx}] "${stk.tokens[tokIdx].trim() || stk.tokens[tokIdx]}" (d=${stk.depths[tokIdx]})`;

    if (wLeft >= 120) {
      const width = wLeft;
      const height = 264;
      const M = { l: 42, r: 16, t: 18, b: 38 };
      const xs = stk.loop_2d.map((p) => p[0]);
      const ys = stk.loop_2d.map((p) => p[1]);
      const x = lin(Math.min(...xs) - 0.06, Math.max(...xs) + 0.06, M.l, width - M.r);
      const y = lin(Math.min(...ys) - 0.05, Math.max(...ys) + 0.05, height - M.b, M.t);
      const root = svg("svg", { width, height, role: "img", "aria-label": L.ctxStackX });

      root.append(svg("path", { d: `M${M.l} ${y(0)}H${width - M.r}M${x(0)} ${M.t}V${height - M.b}`, class: "gridline" }));
      const pathPts = stk.loop_2d.slice(0, tokIdx + 1).map((p) => `${x(p[0]).toFixed(1)} ${y(p[1]).toFixed(1)}`);
      const fullPts = stk.loop_2d.map((p) => `${x(p[0]).toFixed(1)} ${y(p[1]).toFixed(1)}`);
      root.append(svg("path", { d: `M${fullPts.join("L")}`, class: "ghost-curve" }));
      if (pathPts.length > 1) root.append(svg("path", { d: `M${pathPts.join("L")}`, class: "line-teal" }));

      stk.loop_2d.forEach((p, i) => {
        const dot = svg("circle", {
          cx: x(p[0]),
          cy: y(p[1]),
          r: i === tokIdx ? 6.2 : 3.4,
          fill: depthCol[stk.depths[i]],
          stroke: i === tokIdx ? "var(--ink)" : "var(--surface)",
          "stroke-width": i === tokIdx ? 2 : 1,
          class: "pt-hit",
        });
        dot.addEventListener("click", () => {
          tokIdx = i;
          if (stackSlider) stackSlider.value = String(i);
          drawAll();
        });
        root.append(dot);
      });
      root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, `${L.ctxStackX} × ${L.ctxStackY}`));
      clear(leftHost).append(root);
    }

    if (wRight >= 120) {
      const width = wRight;
      const height = 264;
      const M = { l: 38, r: 14, t: 18, b: 38 };
      const x = lin(0, stk.tokens.length - 1, M.l, width - M.r);
      const y = lin(-0.2, 3.4, height - M.b, M.t);
      const root = svg("svg", { width, height, role: "img", "aria-label": L.ctxDepthProfileY });

      for (const d of [0, 1, 2, 3]) {
        root.append(svg("path", { d: `M${M.l} ${y(d)}H${width - M.r}`, class: d === 0 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(d) + 3.5, "text-anchor": "end", class: "mono-lbl" }, `d=${d}`));
      }
      root.append(svg("path", { d: `M${x(tokIdx)} ${M.t}V${height - M.b}`, class: "dash-ref" }));
      const pts = stk.depths.map((d, i) => `${x(i).toFixed(1)} ${y(d).toFixed(1)}`);
      root.append(svg("path", { d: `M${pts.join("L")}`, class: "line-amber" }));
      stk.depths.forEach((d, i) => {
        const tok = stk.tokens[i].trim();
        if (tok === "(" || tok === ")" || i === tokIdx) {
          root.append(svg("circle", { cx: x(i), cy: y(d), r: i === tokIdx ? 5.2 : 3.2, fill: depthCol[d], stroke: "var(--surface)", "stroke-width": 1 }));
          root.append(svg("text", { x: x(i), y: y(d) - 7, "text-anchor": "middle", class: "mono-lbl strong-lbl" }, tok));
        }
      });
      root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, "tmp = t0 + (t1 * (t2 - (t3 + t4) * t5) + t6) - t7"));
      clear(rightHost).append(root);
    }
  }

  function drawAll() {
    if (curTab === "audit") {
      const list = getActiveUnits();
      renderSlotStrip(slotStrip, list, selUnit.slot, (picked) => {
        selUnit = picked;
        drawAll();
      });
      renderCircuitCard(
        circuitCard,
        `${selUnit.slot} · ${selUnit.node} #${selUnit.unit_id}`,
        IS_KO ? selUnit.title_ko : selUnit.title_en,
        IS_KO ? selUnit.story_ko : selUnit.story_en,
        IS_KO ? selUnit.path_ko : selUnit.path_en,
        selUnit.verdict,
      );
      setReadout(readout, [
        [L.ctxSlot, `${selUnit.slot} (${selUnit.node} #${selUnit.unit_id})`],
        [L.ctxRank, `${selUnit.eff_rank}D / ${selUnit.dim}D`],
        [L.ctxRun, `${selUnit.run_len} ${L.ctxToks}`],
        [L.ctxKlRatio, `${selUnit.kl_ratio}×`],
      ]);
      drawAudit();
    } else if (curTab === "recoil") {
      setReadout(readout, [
        [L.ctxSublayer, "L16 Two-Band SASA (8-D slow vs. 6-D fast)"],
        [IS_KO ? "최소 반평행 코사인" : "Peak antiparallel cos", "-0.520"],
        [IS_KO ? "12층 2-대역 평균 코사인" : "L12 2-band mean cos", "0.095"],
        [IS_KO ? "12층 4-대역 평균 코사인" : "L12 4-band mean cos", "0.007"],
      ]);
      drawRecoil();
    } else {
      const stk = ctxData.stack_l12;
      setReadout(readout, [
        [L.ctxSublayer, `L12 Chart #${stk.chart_id} (W=16)`],
        [L.ctxStackR2, stk.oof_r2.toFixed(3)],
        [L.ctxStackTok, `"${stk.tokens[tokIdx].trim() || stk.tokens[tokIdx]}" (d=${stk.depths[tokIdx]})`],
        [L.ctxStackPush, `+${stk.push_shift} (+${stk.push_rand})`],
        [L.ctxStackPop, `${stk.pop_shift} (${stk.pop_rand})`],
      ]);
      drawStack();
    }
  }

  onResize(leftHost, (w) => {
    wLeft = w;
    drawAll();
  });
  onResize(rightHost, (w) => {
    wRight = w;
    drawAll();
  });
  drawAll();
}

/* =========================================================================
   Figure 5: RowScope-VF Virtual Geometric Fields & Random-12 Audit (Qwen3.5-2B)
   ========================================================================= */
function initRvfFigure(rvfData) {
  const fig = document.getElementById("fig-rvf");
  if (!fig || !rvfData) return;
  const leftHost = document.getElementById("rvf-left-plot");
  const rightHost = document.getElementById("rvf-right-plot");
  const readout = document.getElementById("rvf-readout");
  const slotStrip = document.getElementById("rvf-slot-strip");
  const circuitCard = document.getElementById("rvf-circuit-card");
  const rightTitle = document.getElementById("rvf-right-title");

  let rightMode = "channels";
  let selUnit = rvfData.units[4] || rvfData.units[0]; // default RVF-05 (31.89x pure GDN read wrap quotient)
  let wLeft = 0;
  let wRight = 0;

  bindSeg(document.getElementById("rvf-right-seg"), (v) => {
    rightMode = v;
    drawAll();
  });

  const verdictCol = {
    strong: "var(--c-teal)",
    selective: "var(--c-amber)",
    buffered: "var(--c-plum)",
  };

  function drawLeft() {
    if (wLeft < 120) return;
    const width = wLeft;
    const height = 268;
    const M = { l: 44, r: 24, t: 18, b: 38 };
    const x = lin(0, 23, M.l, width - M.r);
    const step = (width - M.l - M.r) / 23;
    const yLog = (v) => lin(-0.04, 1.58, height - M.b, M.t)(Math.log10(Math.max(0.92, v)));
    const root = svg("svg", { width, height, role: "img", "aria-label": L.rvfAxisY });

    // Tinted vertical bands for Qwen3.5-2B Full-Attention layers (L3, L7, L11, L15, L19, L23)
    for (const attnL of [3, 7, 11, 15, 19, 23]) {
      root.append(svg("rect", { x: x(attnL) - step * 0.45, y: M.t, width: step * 0.9, height: height - M.t - M.b, fill: "var(--c-amber-soft)", opacity: 0.65 }));
    }

    for (const tk of [1, 2, 5, 10, 30]) {
      root.append(svg("path", { d: `M${M.l} ${yLog(tk).toFixed(1)}H${width - M.r}`, class: tk === 1 ? "dash-ref" : "gridline" }));
      root.append(svg("text", { x: M.l - 6, y: yLog(tk) + 3.5, "text-anchor": "end", class: "mono-lbl" }, `${tk}×`));
    }
    for (let l = 0; l <= 23; l += 4) {
      root.append(svg("text", { x: x(l), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, `L${l}`));
    }
    root.append(svg("text", { x: x(23), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, "L23"));
    root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.rvfAxisX));

    // Hand-tuned non-overlapping label offsets for all 12 RVF slots
    const lblOff = {
      "RVF-01": [0, 14, "start"],
      "RVF-02": [7, 4, "start"],
      "RVF-03": [7, 3, "start"],
      "RVF-04": [7, -4, "start"],
      "RVF-05": [8, 4, "start"],
      "RVF-06": [7, 11, "start"],
      "RVF-07": [7, 4, "start"],
      "RVF-08": [7, -5, "start"],
      "RVF-09": [7, 11, "start"],
      "RVF-10": [-8, -6, "end"],
      "RVF-11": [7, -5, "start"],
      "RVF-12": [2, 16, "middle"],
    };

    for (const u of rvfData.units) {
      const cx = x(u.layer);
      const cy = yLog(u.peak_x);
      const chosen = u.slot === selUnit.slot;
      const dot = svg("circle", {
        cx,
        cy,
        r: chosen ? 6.6 : 4.7,
        fill: verdictCol[u.verdict] || "var(--c-primary)",
        stroke: chosen ? "var(--ink)" : "var(--surface)",
        "stroke-width": chosen ? 2.2 : 1.15,
        class: "pt-hit",
      });
      dot.addEventListener("click", () => {
        selUnit = u;
        if (rightMode !== "channels") {
          rightMode = "channels";
          const seg = document.getElementById("rvf-right-seg");
          if (seg) {
            for (const b of seg.querySelectorAll("button[data-value]")) {
              b.setAttribute("aria-pressed", String(b.dataset.value === "channels"));
            }
          }
        }
        drawAll();
      });
      dot.addEventListener("pointermove", (ev) =>
        showTip(ev, (node) => {
          node.append(h("div", {}, h("b", { text: `${u.slot} (${u.uid})` })));
          node.append(h("div", { text: IS_KO ? u.title_ko : u.title_en }));
          node.append(
            h(
              "div",
              {},
              `Shards: `,
              h("b", { text: String(u.n_shards) }),
              ` · Ops: `,
              h("b", { text: String(u.n_ops) }),
              ` · Peak: `,
              h("b", { text: `${u.peak_x.toFixed(2)}×` }),
            ),
          );
        }),
      );
      dot.addEventListener("pointerleave", hideTip);
      root.append(dot);

      const [dx0, dy, anc] = lblOff[u.slot] || [7, 3, "start"];
      const dx = chosen ? (dx0 > 0 ? dx0 + 2.5 : dx0 < 0 ? dx0 - 2.5 : dx0) : dx0;
      root.append(svg("text", { x: cx + dx, y: cy + dy, "text-anchor": anc, class: chosen ? "mono-lbl strong-lbl" : "mono-lbl" }, u.slot));
    }

    clear(leftHost).append(root);
  }

  function drawRight() {
    if (wRight < 120) return;
    const width = wRight;
    const height = 268;
    const isNarrow = width < 380;

    if (rightMode === "channels") {
      if (rightTitle) rightTitle.textContent = L.rvfTitleChan;
      const u = selUnit;
      const star = u.supp_star ? "★" : "";
      const rows = [
        [IS_KO ? "L+1 게이트" : "L+1 Gate", u.gate_x, "var(--c-primary)"],
        [IS_KO ? `홀드아웃 전체${star}` : `Holdout Full${star}`, u.hold_full_x, "var(--c-teal)"],
        [IS_KO ? `홀드아웃 읽기${star}` : `Holdout Read${star}`, u.hold_read_x, "var(--c-teal)"],
        [IS_KO ? "최소 쌍 구간" : "Min-Pair Span", u.span_x, "var(--c-amber)"],
        [IS_KO ? "순수 믹서 읽기" : "Pure Mixer Read", u.read_span_x, "var(--c-amber)"],
        [IS_KO ? "끝 토큰 [-1]" : "Last Token [-1]", u.last_tok_x, "var(--c-plum)"],
      ];
      const maxV = Math.max(3.6, ...rows.map((r) => r[1])) * 1.18;
      const M = { l: isNarrow ? 102 : 118, r: 54, t: 16, b: 34 };
      const x = lin(0, maxV, M.l, Math.max(M.l + 40, width - M.r));
      const rowH = (height - M.t - M.b) / rows.length;
      const root = svg("svg", { width, height, role: "img", "aria-label": L.rvfTitleChan });

      root.append(svg("path", { d: `M${x(0)} ${M.t}V${height - M.b}`, class: "zeroline" }));
      root.append(svg("path", { d: `M${x(1)} ${M.t}V${height - M.b}`, class: "dash-ref" }));
      root.append(svg("text", { x: x(1), y: height - M.b + 14, "text-anchor": "middle", class: "mono-lbl" }, "1.0×"));

      rows.forEach(([lbl, val, col], i) => {
        const cy = M.t + (i + 0.5) * rowH;
        const bw = Math.max(2, x(val) - x(0));
        root.append(svg("text", { x: M.l - 8, y: cy + 4, "text-anchor": "end" }, lbl));
        root.append(svg("rect", { x: x(0), y: cy - 8, width: x(maxV) - x(0), height: 16, rx: 3, fill: "var(--surface-alt)" }));
        root.append(svg("rect", { x: x(0), y: cy - 8, width: bw, height: 16, rx: 3, fill: col, opacity: val >= 1.5 ? 0.92 : 0.45 }));
        root.append(svg("text", { x: x(val) + 6, y: cy + 4, class: val >= 2.0 ? "mono-lbl strong-lbl" : "mono-lbl" }, `${val.toFixed(2)}×`));
      });
      root.append(svg("text", { x: width / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.rvfChanAxis));
      clear(rightHost).append(root);
      return;
    }

    if (rightMode === "dim3d") {
      if (rightTitle) rightTitle.textContent = L.rvfTitle3D;
      const panels = [
        [rvfData.manifold_3d.rvf12, "var(--c-teal)", 8],
        [rvfData.manifold_3d.rvf10, "var(--c-amber)", 138],
      ];
      const M = { l: isNarrow ? 112 : 136, r: 86 };
      const root = svg("svg", { width, height, role: "img", "aria-label": L.rvfTitle3D });

      for (const [pan, accent, yTop] of panels) {
        const maxN = Math.max(0.05, ...pan.bars.map((b) => b.nats)) * 1.15;
        const x = lin(0, maxN, M.l, Math.max(M.l + 36, width - M.r));
        root.append(svg("text", { x: 8, y: yTop + 12, class: "strong-lbl" }, IS_KO ? pan.title_ko : pan.title_en));
        root.append(svg("text", { x: width - 8, y: yTop + 12, "text-anchor": "end", class: "mono-lbl strong-lbl", fill: accent }, pan.gain_pct));

        pan.bars.forEach((b, idx) => {
          const y = yTop + 21 + idx * 24;
          const lbl = IS_KO ? b.lbl_ko : b.lbl_en;
          root.append(svg("text", { x: M.l - 7, y: y + 11, "text-anchor": "end", class: idx === 0 ? "strong-lbl" : "" }, lbl));
          root.append(svg("rect", { x: x(0), y, width: x(maxN) - x(0), height: 14, rx: 3, fill: "var(--surface-alt)" }));
          root.append(svg("rect", { x: x(0), y, width: Math.max(2, x(b.nats) - x(0)), height: 14, rx: 3, fill: idx === 0 ? accent : "var(--c-neutral)" }));
          root.append(svg("text", { x: x(b.nats) + 5, y: y + 11, class: idx === 0 ? "mono-lbl strong-lbl" : "mono-lbl" }, `${b.nats.toFixed(2)}n (${b.sel.toFixed(1)}×)`));
        });
      }
      clear(rightHost).append(root);
      return;
    }

    // rightMode === "fibers": #2454 6-D internal fiber share breakdown
    if (rightTitle) rightTitle.textContent = L.rvfTitleFib;
    const fibs = rvfData.ordinal_fibers_2454;
    const M = { l: isNarrow ? 148 : 216, r: 48, t: 18, b: 34 };
    const x = lin(0, 100, M.l, Math.max(M.l + 36, width - M.r));
    const rowH = (height - M.t - M.b) / fibs.length;
    const root = svg("svg", { width, height, role: "img", "aria-label": L.rvfTitleFib });

    for (const t of [0, 25, 50, 75, 100]) {
      root.append(svg("path", { d: `M${x(t)} ${M.t}V${height - M.b}`, class: t === 0 ? "zeroline" : "gridline" }));
      root.append(svg("text", { x: x(t), y: height - M.b + 14, "text-anchor": "middle", class: "mono-lbl" }, `${t}%`));
    }
    fibs.forEach((f, i) => {
      const cy = M.t + (i + 0.5) * rowH;
      const lbl = IS_KO ? f.label_ko : f.label_en;
      const shortLbl = isNarrow && lbl.length > 16 ? lbl.slice(0, 15) + "…" : lbl;
      root.append(svg("text", { x: M.l - 8, y: cy + 4, "text-anchor": "end", class: i === 0 ? "strong-lbl" : "" }, shortLbl));
      root.append(svg("rect", { x: x(0), y: cy - 9, width: Math.max(2.5, x(f.share) - x(0)), height: 18, rx: 3, fill: i === 0 ? "var(--c-amber)" : "var(--c-plum)" }));
      root.append(svg("text", { x: x(f.share) + 6, y: cy + 4, class: i === 0 ? "mono-lbl strong-lbl" : "mono-lbl" }, `${f.share.toFixed(1)}%`));
    });
    root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.rvfFibAxis));
    clear(rightHost).append(root);
  }

  function drawAll() {
    const u = selUnit;
    renderSlotStrip(slotStrip, rvfData.units, u.slot, (picked) => {
      selUnit = picked;
      if (rightMode !== "channels") {
        rightMode = "channels";
        const seg = document.getElementById("rvf-right-seg");
        if (seg) {
          for (const b of seg.querySelectorAll("button[data-value]")) {
            b.setAttribute("aria-pressed", String(b.dataset.value === "channels"));
          }
        }
      }
      drawAll();
    });
    renderCircuitCard(
      circuitCard,
      `${u.slot} · ${u.uid} (L${u.layer} ${u.type === "attn" ? "Full-Attn" : "GDN"}, ${u.dim}D)`,
      IS_KO ? u.title_ko : u.title_en,
      IS_KO ? u.story_ko : u.story_en,
      IS_KO ? u.path_ko : u.path_en,
      u.verdict,
    );
    setReadout(readout, [
      [L.rvfSlot, `${u.slot} (${u.dim}D)`],
      [L.rvfSublayer, `L${u.layer} ${u.type === "attn" ? "Full-Attn" : "GDN"} · ${u.mode}`],
      [L.rvfMerge, `${u.n_shards} shards · ${u.n_ops} ops`],
      [L.rvfGate, `${u.gate_x.toFixed(2)}×`],
      [L.rvfPeak, `${u.peak_x.toFixed(2)}×`],
    ]);
    drawLeft();
    drawRight();
  }

  onResize(leftHost, (w) => {
    wLeft = w;
    drawLeft();
  });
  onResize(rightHost, (w) => {
    wRight = w;
    drawRight();
  });
  drawAll();
}

/* =========================================================================
   Figure 6: Full 32-Layer Qwen3.5-4B Depth Atlas (24 GDN + 8 Full-Attention)
   ========================================================================= */
function initAtlas4bFigure(atlasData) {
  const fig = document.getElementById("fig-atlas4b");
  if (!fig) return;
  const plotHost = document.getElementById("b4-atlas-plot");
  const legendHost = document.getElementById("b4-legend");
  const readout = document.getElementById("b4-readout");
  const slider = document.getElementById("b4-layer-slider");
  const sliderOut = document.getElementById("b4-layer-out");

  let curMetric = "rw";
  let selLayer = 23;
  let width = 0;

  if (slider) {
    slider.value = String(selLayer);
    slider.addEventListener("input", () => {
      selLayer = Number(slider.value);
      drawAll();
    });
  }

  bindSeg(document.getElementById("b4-metric-seg"), (v) => {
    curMetric = v;
    drawAll();
  });

  function drawPlot() {
    if (width < 140) return;
    const rows = atlasData.layers;
    const height = 278;
    const M = { l: 44, r: 16, t: 18, b: 38 };
    const x = lin(0, 31, M.l, width - M.r);
    const step = (width - M.l - M.r) / 31;
    const root = svg("svg", { width, height, role: "img", "aria-label": L.b4AxisX });

    // Tinted vertical bands for the 8 Full-Attention layers (3, 7, 11, 15, 19, 23, 27, 31)
    for (const r of rows) {
      if (r.type === "attn") {
        root.append(svg("rect", { x: x(r.layer) - step * 0.45, y: M.t, width: step * 0.9, height: height - M.t - M.b, fill: "var(--c-amber-soft)", opacity: 0.7 }));
      }
    }

    for (let i = 0; i < 32; i += 2) {
      root.append(svg("text", { x: x(i), y: height - M.b + 15, "text-anchor": "middle", class: "mono-lbl" }, `L${i}`));
    }
    root.append(svg("text", { x: (M.l + width - M.r) / 2, y: height - 4, "text-anchor": "middle", class: "axis-title" }, L.b4AxisX));
    root.append(svg("path", { d: `M${x(selLayer)} ${M.t}V${height - M.b}`, class: "dash-ref" }));

    const plotSeries = (vals, yScale, cls, col) => {
      const pts = rows.map((r, i) => `${x(i).toFixed(1)} ${yScale(vals[i]).toFixed(1)}`);
      root.append(svg("path", { d: `M${pts.join("L")}`, class: cls }));
      rows.forEach((r, i) => {
        const dot = svg("circle", { cx: x(i), cy: yScale(vals[i]), r: i === selLayer ? 5.2 : 3.0, fill: col, stroke: "var(--surface)", "stroke-width": 1.1, class: "pt-hit" });
        dot.addEventListener("click", () => {
          selLayer = i;
          if (slider) slider.value = String(i);
          drawAll();
        });
        root.append(dot);
      });
    };

    if (curMetric === "rw") {
      const y = lin(0, 85, height - M.b, M.t);
      for (const t of [0, 20, 40, 60, 80]) {
        root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: t === 0 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, `${t}%`));
      }
      plotSeries(rows.map((r) => r.write_conc), y, "line-amber", "var(--c-amber)");
      plotSeries(rows.map((r) => r.read_conc), y, "line-primary", "var(--c-primary)");
    } else if (curMetric === "replay") {
      const y = lin(0.45, 1.02, height - M.b, M.t);
      for (const t of [0.5, 0.7, 0.85, 1.0]) {
        root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, t.toFixed(2)));
      }
      plotSeries(rows.map((r) => Math.max(0.45, 1 - r.kl_circuit)), y, "line-neutral", "var(--c-neutral)");
      plotSeries(rows.map((r) => r.write_r2), y, "line-teal", "var(--c-teal)");
    } else if (curMetric === "cyclic") {
      const y = lin(-0.4, 0.9, height - M.b, M.t);
      for (const t of [-0.2, 0, 0.3, 0.6, 0.85]) {
        root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: t === 0 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, t.toFixed(2)));
      }
      plotSeries(rows.map((r) => Math.max(-0.38, r.months_delta_r2)), y, "line-plum", "var(--c-plum)");
      plotSeries(rows.map((r) => Math.max(-0.38, r.months_in_r2)), y, "line-primary", "var(--c-primary)");
      plotSeries(rows.map((r) => Math.max(-0.38, Math.min(0.88, r.months_gh / 100))), y, "line-amber", "var(--c-amber)");
    } else {
      const y = lin(0, 32, height - M.b, M.t);
      for (const t of [0, 10, 20, 30]) {
        root.append(svg("path", { d: `M${M.l} ${y(t)}H${width - M.r}`, class: t === 0 ? "zeroline" : "gridline" }));
        root.append(svg("text", { x: M.l - 6, y: y(t) + 3.5, "text-anchor": "end", class: "mono-lbl" }, String(t)));
      }
      const bw = Math.max(4, step * 0.56);
      rows.forEach((r, i) => {
        const bar = svg("rect", { x: x(i) - bw / 2, y: y(r.iso_real), width: bw, height: y(0) - y(r.iso_real), rx: 2, fill: r.type === "attn" ? "var(--c-amber)" : "var(--c-teal)", class: "pt-hit" });
        bar.addEventListener("click", () => {
          selLayer = i;
          if (slider) slider.value = String(i);
          drawAll();
        });
        root.append(bar);
      });
      plotSeries(rows.map((r) => r.iso_shuf), y, "line-neutral", "var(--c-neutral)");
    }

    clear(plotHost).append(root);
  }

  function drawAll() {
    if (legendHost) {
      clear(legendHost);
      const items =
        curMetric === "rw"
          ? [
              ["var(--c-primary)", false, IS_KO ? "단일 입력 차트 읽기 집중도 (%)" : "Single-chart read concentration (%)"],
              ["var(--c-amber)", false, IS_KO ? "단일 변화량 차트 쓰기 집중도 (%)" : "Single-chart write concentration (%)"],
            ]
          : curMetric === "replay"
            ? [
                ["var(--c-teal)", false, IS_KO ? "정확 순환 리플레이 R²" : "Exact recurrent replay R²"],
                ["var(--c-neutral)", true, IS_KO ? "1 − 종단간 회로 KL" : "1 − Circuit KL (nats)"],
              ]
            : curMetric === "cyclic"
              ? [
                  ["var(--c-primary)", false, IS_KO ? "달력 입력 원형 R² (LOO)" : "Months input circular R² (LOO)"],
                  ["var(--c-plum)", false, IS_KO ? "달력 변화량 원형 R² (LOO)" : "Months output Δ circular R² (LOO)"],
                  ["var(--c-amber)", false, IS_KO ? "단일 (g→h) 차트 쌍 인과 비율" : "Single (g→h) chart-pair causal share"],
                ]
              : [
                  ["var(--c-teal)", false, IS_KO ? "실제 Pile 부분 등거리 사상 (GDN / 어텐션)" : "Held-out Pile partial isometries (GDN / Attn)"],
                  ["var(--c-neutral)", true, IS_KO ? "소스 셔플 귀무 대조군" : "Source-shuffled null baseline"],
                ];
      for (const [col, isDash, txt] of items) {
        const sw = isDash ? h("span", { class: "swatch dash" }) : h("span", { class: "swatch", style: `background:${col}` });
        legendHost.append(h("li", {}, sw, txt));
      }
    }
    const r = atlasData.layers[selLayer];
    if (sliderOut) sliderOut.textContent = `L${selLayer} (${r.type === "attn" ? "Full-Attn" : "GDN"})`;
    setReadout(readout, [
      [L.b4Layer, `L${r.layer}`],
      [L.b4Type, r.type === "attn" ? "Full-Attention" : "GatedDeltaNet"],
      [L.b4Replay, r.write_r2.toFixed(3)],
      [L.b4Kl, `${r.kl_circuit.toFixed(4)} nats`],
      [L.b4RW, `${r.read_conc.toFixed(1)}% / ${r.write_conc.toFixed(1)}%`],
      [L.b4Months, `${r.months_in_r2.toFixed(3)} / ${r.months_delta_r2.toFixed(3)}`],
      [L.b4Iso, `${r.iso_real} / ${r.iso_shuf}`],
    ]);
    drawPlot();
  }

  onResize(plotHost, (w) => {
    width = w;
    drawPlot();
  });
  drawAll();
}

/* =========================================================================
   Figure 6: Fair 2x2x2 Tabula Rasa Benchmark (StateScope S5 vs Native Neurons)
   ========================================================================= */
function initBenchmarkFigure(bmData) {
  const fig = document.getElementById("fig-benchmark");
  if (!fig) return;
  const plotHost = document.getElementById("bm-bars-plot");
  const readout = document.getElementById("bm-readout");

  let selIdx = 0;
  let width = 0;

  function drawPlot() {
    if (width < 140) return;
    const bars = bmData.bars;
    const isNarrow = width < 580;
    const labelW = isNarrow ? 165 : 255;
    const M = { l: labelW, r: 92, t: 14, b: 28 };
    const rowH = 44;
    const height = M.t + M.b + bars.length * rowH;
    const x = lin(0, 100, M.l, Math.max(M.l + 40, width - M.r));
    const root = svg("svg", { width, height, role: "img", "aria-label": L.bmS5 });

    for (const t of [0, 25, 50, 75, 100]) {
      root.append(svg("path", { d: `M${x(t)} ${M.t}V${height - M.b}`, class: t === 0 ? "zeroline" : "gridline" }));
      root.append(svg("text", { x: x(t), y: height - 8, "text-anchor": "middle", class: "mono-lbl" }, `${t}`));
    }

    bars.forEach((b, i) => {
      const y0 = M.t + i * rowH;
      const lbl = IS_KO ? b.metric_ko : b.metric_en;
      const shortLbl = isNarrow && lbl.length > 22 ? lbl.slice(0, 21) + "…" : lbl;
      const g = svg("g", { class: "pt-hit" });
      g.append(svg("rect", { x: 4, y: y0, width: width - 8, height: rowH - 4, rx: 5, fill: i === selIdx ? "var(--surface-alt)" : "transparent" }));
      g.append(svg("text", { x: M.l - 10, y: y0 + 22, "text-anchor": "end", class: i === selIdx ? "strong-lbl" : "" }, shortLbl));

      // S5 bar
      g.append(svg("rect", { x: x(0), y: y0 + 6, width: x(b.s5_val) - x(0), height: 12, rx: 3, fill: "var(--c-primary)" }));
      g.append(svg("text", { x: x(b.s5_val) + 6, y: y0 + 16, class: "mono-lbl strong-lbl" }, b.s5_label));

      // Native Neuron bar
      g.append(svg("rect", { x: x(0), y: y0 + 21, width: Math.max(2, x(b.neuron_val) - x(0)), height: 12, rx: 3, fill: "var(--c-neutral)" }));
      g.append(svg("text", { x: x(b.neuron_val) + 6, y: y0 + 31, class: "mono-lbl" }, b.neuron_label.split(" ")[0]));

      g.addEventListener("click", () => {
        selIdx = i;
        drawAll();
      });
      root.append(g);
    });

    clear(plotHost).append(root);
  }

  function drawAll() {
    const b = bmData.bars[selIdx];
    const ratio = (b.s5_val / Math.max(0.5, b.neuron_val)).toFixed(1);
    setReadout(readout, [
      [L.bmSelected, IS_KO ? b.metric_ko : b.metric_en],
      ["StateScope S5", b.s5_label],
      [IS_KO ? "네이티브 6뉴런" : "Native 6-neuron", b.neuron_label],
      [L.bmAdvantage, `${ratio}×`],
    ]);
    drawPlot();
  }

  onResize(plotHost, (w) => {
    width = w;
    drawPlot();
  });
  drawAll();
}

async function boot() {
  initThemeToggle();
  const jsonVer = document.documentElement.dataset.jsonVer || "";
  const dataUrl = new URL(`../../data/statescope.json${jsonVer ? `?v=${jsonVer}` : ""}`, import.meta.url);
  const resp = await fetch(dataUrl);
  if (!resp.ok) throw new Error(`Failed to load statescope.json: ${resp.status}`);
  const data = await resp.json();

  initArchFigure(data.architecture);
  initLinecountFigure(data.linecount);
  initPolymorphicFigure(data.polymorphic);
  initContextualFigure(data.contextual);
  initRvfFigure(data.rvf);
  initAtlas4bFigure(data.atlas4b);
  initBenchmarkFigure(data.benchmark);
}

boot().catch((err) => {
  console.error(err);
});
