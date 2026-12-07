// 발표 PPT 생성:  cd presentation && node build_deck.js  →  skiing_rl_발표.pptx
// 그래프 숫자는 make_data.py가 만든 data.json, 표 숫자는 results/analysis/table.csv·docs/STUDY.md에서 옮겨 적음.
// 동영상은 ../videos/ppt/*.mp4 (git 제외) — 없으면 그 자리에 표지 그림만 들어감.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const D = JSON.parse(fs.readFileSync(path.join(__dirname, "data.json")));
const OUT = path.join(__dirname, "skiing_rl_발표.pptx");

const THEME = {
  name: "Skiing",
  headFontFace: "Malgun Gothic",
  bodyFontFace: "Malgun Gothic",
  colors: {
    dk1: "1F2328", lt1: "FFFFFF", dk2: "5F6670", lt2: "F1F3F5",
    accent1: "2B5797", // 깃발 파랑 — DQN, 강조
    accent2: "C0392B", // 스키어 빨강 — 직진 기준선, 경고
    accent3: "3F7D4E", accent4: "9AA1A9", accent5: "D9DDE2", accent6: "C98A1B",
    hlink: "2B5797", folHlink: "6B4C9A",
  },
};
const HEX = THEME.colors;
const LINE = "C9CED6"; // 표 가로줄

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "지연 보상에서 MC와 TD 비교 — Atari Skiing";
const C = pres.SchemeColor;

// ---------- 레이아웃 ----------
const FOOT = { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 9, color: C.text2 };
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "label", type: "body", x: 0.6, y: 0.38, w: 10, h: 0.32, fontSize: 12, bold: true, color: C.accent1, margin: 0, valign: "top", align: "left" }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.7, w: 12.1, h: 0.7, fontSize: 26, bold: true, color: C.text1, margin: 0, valign: "top", align: "left" }, text: "" } },
    { text: { text: "강화학습 기말 프로젝트 · Atari Skiing", options: FOOT } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 9, color: C.text2, align: "right" },
});
pres.defineSlideMaster({ title: "PLAIN", background: { color: "FFFFFF" }, objects: [] });

// ---------- 도우미 ----------
function slideOf(label, title, section) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(label, { placeholder: "label", lang: "ko-KR" });
  s.addText(title, { placeholder: "title", lang: "ko-KR" });
  return s;
}
function text(s, t, o) {
  s.addText(t, { isTextBox: true, margin: 0, valign: "top", fontSize: 15, color: C.text1, lang: "ko-KR", ...o });
}
// 글머리표 목록: items = ["문장", ["굵게", " 나머지"], {sub:"하위 항목"}]
function bullets(s, items, o) {
  const runs = [];
  items.forEach((it, i) => {
    const last = i === items.length - 1;
    const sub = it && it.sub !== undefined;
    const parts = sub ? [it.sub] : Array.isArray(it) ? it : [it];
    parts.forEach((p, j) => {
      const isLastPart = j === parts.length - 1;
      const base = { breakLine: isLastPart && !last, fontSize: sub ? (o.fontSize || 15) - 1 : o.fontSize || 15 };
      if (j === 0) Object.assign(base, { bullet: { indent: 15 }, indentLevel: sub ? 1 : 0, paraSpaceAfter: o.gap ?? 8 });
      if (sub) base.color = C.text2;
      const run = typeof p === "string" ? { text: p, options: base } : { text: p.t, options: { ...base, ...p.o } };
      runs.push(run);
    });
  });
  const { gap, fontSize, ...box } = o;
  s.addText(runs, { isTextBox: true, margin: 0, valign: "top", lang: "ko-KR", ...box });
}
const B = (t) => ({ t, o: { bold: true } });
const BLUE = (t) => ({ t, o: { bold: true, color: C.accent1 } });
const RED = (t) => ({ t, o: { bold: true, color: C.accent2 } });
const ORANGE = (t) => ({ t, o: { bold: true, color: C.accent6 } });

// 가로줄만 있는 표 (논문식). rows[0] = 머리글
function table(s, rows, o) {
  const fs = o.fontSize || 13;
  const border = (top, bottom) => [
    top ? { type: "solid", pt: top, color: top > 1 ? "5F6670" : LINE } : { type: "none" },
    { type: "none" },
    bottom ? { type: "solid", pt: bottom, color: bottom > 1 ? "5F6670" : LINE } : { type: "none" },
    { type: "none" },
  ];
  const n = rows.length;
  const out = rows.map((r, i) =>
    r.map((c, j) => {
      const cell = typeof c === "object" && c !== null && !Array.isArray(c) && c.text !== undefined ? c : { text: c };
      const head = i < (o.headRows || 1);
      return {
        text: cell.text,
        options: {
          bold: head || cell.bold, color: cell.color || (head ? C.text1 : C.text1),
          fill: head ? { color: C.background2 } : cell.fill ? { color: cell.fill } : undefined,
          align: cell.align || (o.colAlign && !head ? o.colAlign[j] : j === 0 ? "left" : o.align || "center"), valign: "middle",
          fontSize: cell.fontSize || fs, lang: "ko-KR",
          border: border(i === 0 ? 1.5 : 0, i === n - 1 ? 1.5 : 0.75),
          colspan: cell.colspan, rowspan: cell.rowspan,
        },
      };
    })
  );
  s.addTable(out, { x: o.x, y: o.y, w: o.w, colW: o.colW, rowH: o.rowH, margin: o.margin ?? 0.06, autoPage: false });
}
const num = (v) => (v < 0 ? "−" : "") + Math.abs(v).toLocaleString("en-US");
const pct = (v) => `${v}%`;

// 차트 공통 모양 (모든 차트가 같은 글꼴·크기·색)
const AX = {
  catAxisLabelColor: "5F6670", valAxisLabelColor: "5F6670",
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 11,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  valGridLine: { color: "E3E6EA", size: 0.75 }, catGridLine: { style: "none" },
  catAxisLineColor: "9AA1A9", valAxisLineShow: false,
  legendFontSize: 11, legendFontFace: "+mn-lt", legendColor: "1F2328",
  titleFontSize: 13, titleFontFace: "+mn-lt", titleColor: "1F2328",
};
const ALGO = [
  ["reinforce", "REINFORCE", "C9A227"],
  ["reinforce_baseline", "REINFORCE+baseline", "D9822B"],
  ["actor_critic", "Actor-Critic", "6AA36F"],
  ["a2c", "A2C", "8E6BB0"],
  ["ppo", "PPO", "9AA1A9"],
  ["dqn", "DQN", HEX.accent1],
];
// 5만 step 구간 40개 → 축 글자는 0.5M마다만
const XLAB = D.x.map((_, i) => ((i + 1) % 10 === 0 ? `${(i + 1) / 20}M` : ""));
const fillNull = (arr) => { let prev = arr.find((v) => v !== null); return arr.map((v) => (v === null ? prev : (prev = v))); };

function videoOrCover(s, file, cover, x, y, w, h) {
  const vid = path.join(__dirname, "..", "videos", "ppt", file);
  const img = path.join(__dirname, "img", cover);
  if (fs.existsSync(vid)) {
    const b64 = "image/png;base64," + fs.readFileSync(img).toString("base64");
    s.addMedia({ type: "video", path: vid, x, y, w, h, cover: b64 });
  } else {
    s.addImage({ path: img, x, y, w, h });
  }
}

// =====================================================================
// 1. 표지
// =====================================================================
pres.addSection({ title: "표지" });
{
  const s = pres.addSlide({ masterName: "PLAIN", sectionTitle: "표지" });
  text(s, "강화학습 기말 프로젝트", { x: 0.8, y: 1.55, w: 7.4, h: 0.4, fontSize: 15, color: C.text2 });
  text(s, "지연 보상에서 MC와 TD는\n어떻게 다르게 배우는가", { x: 0.8, y: 2.05, w: 7.6, h: 1.6, fontSize: 36, bold: true, fontFace: THEME.headFontFace });
  text(s, "Atari Skiing에 정책 경사 5종과 DQN을 직접 구현해 비교", { x: 0.8, y: 3.85, w: 7.6, h: 0.5, fontSize: 18, color: C.text2 });
  text(s, "충북대학교 지능로봇공학과 「강화학습」   github.com/forwardprop", { x: 0.8, y: 5.55, w: 7.4, h: 0.35, fontSize: 14 });
  text(s, "2026. 12. 6.", { x: 0.8, y: 5.95, w: 7.4, h: 0.35, fontSize: 14, color: C.text2 });
  s.addImage({ path: path.join(__dirname, "img", "game.png"), x: 8.75, y: 1.0, w: 3.98, h: 5.22, altText: "Atari Skiing 게임 화면" });
  text(s, "ALE/Skiing-v5 — 학습된 DQN이 게이트를 통과하는 장면", { x: 8.75, y: 6.3, w: 3.98, h: 0.3, fontSize: 10, color: C.text2 });
  s.addNotes("인사 후 한 문장으로: 벌점이 경기 끝에 한꺼번에 오는 Skiing에서, 실제 수익으로 배우는 MC 방식과 추정치를 빌려 쓰는 TD 방식이 어떻게 다르게 학습하는지 비교했습니다.");
}

// 2. 목차
{
  const s = slideOf("", "목차", "표지");
  const items = [
    ["1", "문제 정의", "환경 · 상태 · 행동 · 보상, 왜 어려운가(지연 보상), 보상 재정의"],
    ["2", "적용 방법", "알고리즘 6개, 실험 설계, 하이퍼파라미터와 학습률 튜닝"],
    ["3", "결과", "학습 곡선, 최종 성능, 결과 동영상, 분석, 하이퍼파라미터(γ·타깃망) 비교"],
    ["4", "결론", "정리, 한계와 다음 단계 / 별첨: 프로그램 소스, 추가 실험"],
  ];
  items.forEach(([n, h, d], i) => {
    const x = i % 2 === 0 ? 0.8 : 6.9, y = i < 2 ? 2.1 : 4.3;
    text(s, n, { x, y, w: 0.6, h: 0.8, fontSize: 36, bold: true, color: C.accent1 });
    text(s, h, { x: x + 0.75, y: y + 0.05, w: 4.9, h: 0.45, fontSize: 21, bold: true });
    text(s, d, { x: x + 0.75, y: y + 0.6, w: 4.9, h: 0.9, fontSize: 14, color: C.text2 });
  });
  s.addNotes("과제 요구사항 순서 그대로 문제 정의, 적용 방법, 결과, 결론으로 진행합니다.");
}

// =====================================================================
// 1. 문제 정의
// =====================================================================
pres.addSection({ title: "1. 문제 정의" });
{
  const s = slideOf("1. 문제 정의", "환경: Atari Skiing", "1. 문제 정의");
  s.addImage({ path: path.join(__dirname, "img", "game.png"), x: 0.6, y: 1.65, w: 3.81, h: 5.0, altText: "Skiing 게임 화면" });
  bullets(s, [
    ["목표: 깃발 두 개 사이(", B("게이트"), ") 20개를 통과하며 결승선까지 최대한 빨리 내려가기"],
    ["게임 점수 = −(걸린 시간 + 놓친 게이트 수 × 5초)  → 0에 가까울수록 좋음"],
    ["Gymnasium ", B("ALE/Skiing-v5"), ", sticky action 끔 → 매 판 같은 코스(결정적 환경)"],
    ["고른 이유"],
    { sub: "수업에서 다룬 환경(CartPole, CarRacing 등)과 겹치지 않음" },
    { sub: "행동이 이산 3개 → 배운 알고리즘을 모두 그대로 적용 가능" },
    { sub: "벌점이 경기 끝에 몰리는 지연 보상 구조 → 분석 주제가 분명함" },
  ], { x: 4.9, y: 1.7, w: 7.8, h: 3.3, fontSize: 16 });
  table(s, [
    ["기준선 정책", "점수", "놓친 게이트 (/20)"],
    ["무작위 (10판 평균)", "−15,873", "16.1"],
    [{ text: "직진 (항상 NOOP)", bold: true }, { text: "−9,013", bold: true, color: C.accent2 }, "11"],
  ], { x: 4.9, y: 5.05, w: 7.8, colW: [3.4, 2.2, 2.2], fontSize: 14 });
  text(s, "아무것도 안 하는 직진(−9,013)을 넘어야 학습했다고 말할 수 있음", { x: 4.9, y: 6.4, w: 7.8, h: 0.3, fontSize: 12, color: C.text2 });
  s.addNotes("Skiing은 깃발 사이를 지나며 내려가는 게임입니다. 기준선이 중요한데, 무작위보다 가만히 직진하는 쪽이 훨씬 점수가 좋습니다. 그래서 '직진을 넘었는가'를 학습 성공의 기준으로 씁니다.");
}

{
  const s = slideOf("1. 문제 정의", "MDP 정의: 상태 · 행동 · 보상", "1. 문제 정의");
  table(s, [
    ["요소", "정의", "설명"],
    [{ text: "상태 S", bold: true }, "게임기 RAM 128바이트 (0~255 → /255)", "위치·속도·시간·게이트 정보가 모두 들어 있음 → 마르코프 성질 (화면 한 장은 속도를 모름)"],
    [{ text: "행동 A", bold: true }, "NOOP, RIGHT, LEFT (3개)", "1 step = 게임 4프레임 동안 같은 행동"],
    [{ text: "보상 R", bold: true }, "매 step −6 ~ −7 (경과 시간, 1/100초)\n마지막 step: 놓친 게이트 × −500", "보상의 합 = 게임 점수"],
    [{ text: "전이", bold: true }, "결정적 (sticky action 0)", "같은 행동열이면 항상 같은 결과"],
    [{ text: "종료", bold: true }, "결승선 통과 또는 시간 제한", "옆으로 서서 멈추면 시간 초과 −30,000 (이하 '멈춤')"],
    [{ text: "할인율 γ", bold: true }, "0.999 (비교: 0.99, 0.9999)", "에피소드 길이 약 500~1,000 step에 맞춤"],
  ], { x: 0.6, y: 1.65, w: 12.1, colW: [1.7, 4.6, 5.8], fontSize: 14, align: "left", rowH: [0.42, 0.62, 0.45, 0.75, 0.45, 0.45, 0.45] });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 5.6, w: 12.1, h: 0.95, fill: { color: C.background2 }, line: { type: "none" } });
  text(s, [
    { text: "RAM 주소는 직접 찾음  ", options: { bold: true } },
    { text: "RAM[25] = 스키어 x좌표,  RAM[107] = 남은 게이트 수(BCD)  →  행동을 고정한 실험으로 화면 숫자와 같이 변하는 바이트를 찾고, 마지막 벌점과 대조해 검증. 놓친 게이트 집계와 보상 재정의에 사용" },
  ], { x: 0.8, y: 5.72, w: 11.7, h: 0.75, fontSize: 13 });
  s.addNotes("상태는 RAM 128바이트입니다. 게임기 메모리 전체라 위치와 속도가 다 들어 있어 마르코프 성질을 만족합니다. 보상은 매 step 시간만큼 조금씩 깎이고, 놓친 게이트 벌점은 마지막 step에 한꺼번에 옵니다.");
}

{
  const s = slideOf("1. 문제 정의", "왜 어려운가: 벌점이 마지막에 한꺼번에 온다", "1. 문제 정의");
  const r = D.straight_rewards;
  let acc = 0;
  const cum = r.map((v) => (acc += v));
  s.addChart(pres.charts.LINE, [{ name: "누적 점수", labels: r.map((_, i) => ((i + 1) % 100 === 0 ? String(i + 1) : "")), values: cum }], {
    x: 0.6, y: 1.6, w: 7.5, h: 4.9, chartColors: ["5F6670"], lineSize: 2.5, lineDataSymbol: "none",
    valAxisMinVal: -10000, valAxisMaxVal: 0, valAxisMajorUnit: 2000, valAxisLabelFormatCode: "#,##0",
    showTitle: true, title: "직진 정책 한 판의 누적 점수 (step 528개)", showLegend: false,
    showCatAxisTitle: true, catAxisTitle: "step", catAxisTitleFontSize: 11, catAxisTitleColor: "5F6670",
    catAxisLabelPos: "low", catAxisMajorTickMark: "none", ...AX,
  });
  text(s, "527 step 동안 천천히: −3,508", { x: 2.6, y: 3.05, w: 3.6, h: 0.3, fontSize: 12, bold: true, color: C.text2 });
  text(s, "마지막 1 step: −5,505", { x: 5.0, y: 5.25, w: 2.6, h: 0.3, fontSize: 12, bold: true, color: C.accent2, align: "right" });
  bullets(s, [
    ["527 step 동안 매 step −6 ~ −7 (시간)"],
    ["마지막 step에 ", RED("−5,505"), " = 놓친 11개 × −500 + 시간"],
    ["게이트를 놓친 행동과 그 벌점 사이가 수백 step → 어느 행동이 잘못이었는지 알기 어려움 (", B("신용 할당"), ", 01강 희소·지연 보상)"],
  ], { x: 8.5, y: 1.7, w: 4.2, h: 2.9, fontSize: 15 });
  table(s, [
    ["γ", "500 step 뒤 보상의 가중치 γ⁵⁰⁰"],
    ["0.99", { text: "0.0066", color: C.accent2, bold: true }],
    ["0.999", "0.61"],
    ["0.9999", "0.95"],
  ], { x: 8.5, y: 4.75, w: 4.2, colW: [1.2, 3.0], fontSize: 13 });
  s.addNotes("직진 한 판의 보상을 그대로 그렸습니다. 거의 0에 붙어 있다가 마지막 한 step에 큰 벌점이 옵니다. 게다가 할인율 때문에 γ=0.99면 500 step 뒤 벌점은 0.0066배로 줄어 거의 보이지 않습니다.");
}

{
  const s = slideOf("1. 문제 정의", "보상 재정의: 벌점의 '시점'만 앞당긴다", "1. 문제 정의");
  // 시간축 그림 두 줄
  const X0 = 2.2, X1 = 8.2;
  const rowsY = [2.35, 4.15];
  text(s, "원래 보상", { x: 0.6, y: rowsY[0] - 0.2, w: 1.5, h: 0.4, fontSize: 15, bold: true });
  text(s, "재정의\n(redistribute)", { x: 0.6, y: rowsY[1] - 0.3, w: 1.5, h: 0.65, fontSize: 15, bold: true });
  rowsY.forEach((y) => s.addShape(pres.shapes.LINE, { x: X0, y, w: X1 - X0, h: 0, line: { color: "9AA1A9", width: 1.25, endArrowType: "triangle" } }));
  text(s, "시간 →", { x: X0, y: rowsY[0] + 0.12, w: 0.8, h: 0.25, fontSize: 10, color: C.text2 });
  // 원래: 마지막 큰 벌점
  s.addShape(pres.shapes.RECTANGLE, { x: X1 - 0.45, y: rowsY[0], w: 0.22, h: 1.05, fill: { color: C.accent2 }, line: { type: "none" } });
  text(s, "−500 × 놓친 수", { x: X1 - 2.55, y: rowsY[0] + 0.7, w: 2.0, h: 0.3, fontSize: 12, color: C.accent2, bold: true, align: "right" });
  // 재정의: 게이트마다 +500
  [2.9, 4.0, 5.1, 6.2].forEach((x) => s.addShape(pres.shapes.RECTANGLE, { x, y: rowsY[1] - 0.55, w: 0.18, h: 0.55, fill: { color: C.accent1 }, line: { type: "none" } }));
  text(s, "+500 (게이트를 통과하는 순간)", { x: 2.9, y: rowsY[1] - 1.0, w: 4.0, h: 0.3, fontSize: 12, color: C.accent1, bold: true });
  s.addShape(pres.shapes.RECTANGLE, { x: X1 - 0.45, y: rowsY[1] - 0.02, w: 0.22, h: 0.04, fill: { color: "9AA1A9" }, line: { type: "none" } });
  text(s, "마지막 벌점은 되돌림", { x: X1 - 2.55, y: rowsY[1] + 0.12, w: 2.0, h: 0.3, fontSize: 12, color: C.text2, align: "right" });

  text(s, [
    { text: "원래 점수", options: { bold: true, breakLine: true } },
    { text: "= −T − 500·M", options: { breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 8 } },
    { text: "재정의 보상의 합", options: { bold: true, breakLine: true } },
    { text: "= −T + 500·P", options: { breakLine: true } },
    { text: "= 원래 점수 + 10,000", options: { bold: true, color: C.accent1, breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 8 } },
    { text: "T: 걸린 시간, P: 통과, M: 놓침 (P + M = 20)", options: { fontSize: 12, color: C.text2 } },
  ], { x: 9.0, y: 1.75, w: 3.7, h: 3.0, fontSize: 16 });
  bullets(s, [
    ["합이 상수만큼만 달라서 ", B("어떤 정책이 더 좋은지의 순서는 원래 게임과 같음"), " — 받는 시점만 다름"],
    ["실험 장치: '지연'만 없앤 대조군 → 알고리즘(MC/TD) × 보상 시점(지연/즉시)으로 지연 보상의 영향을 직접 잼"],
    ["평가는 항상 원래 게임 점수. 근거: 07강 p.20 중간 보상 설계 예(\"진척 +\"), 원래 보상 결과도 함께 보고"],
  ], { x: 0.6, y: 5.15, w: 12.1, h: 1.6, fontSize: 14, gap: 5 });
  s.addNotes("보상을 바꾸면 반칙 아니냐는 질문에 대한 답이 여기 있습니다. 벌점의 총량은 그대로 두고, 받는 시점만 게이트를 지나는 순간으로 옮겼습니다. 합이 원래 점수와 상수 10,000만큼만 달라서 목표는 같습니다. 그래서 이건 '지연'만 없앤 대조군입니다. (처음엔 보너스를 더하기만 했는데, 그러면 게이트 가치가 2배가 되어 다른 게임이 된다는 걸 발견하고 고쳤습니다.)");
}

// =====================================================================
// 2. 적용 방법
// =====================================================================
pres.addSection({ title: "2. 적용 방법" });
{
  const s = slideOf("2. 적용 방법", "알고리즘 6개 — 모두 직접 구현 (밑시딥4 실습 코드 기반)", "2. 적용 방법");
  const mc = { text: "MC", bold: true, color: C.accent6 }, td = { text: "TD", bold: true, color: C.accent1 };
  table(s, [
    ["알고리즘", "정책·가치를 고치는 기준", "방식", "갱신 시점", "분류"],
    ["REINFORCE", "Gₜ  (끝까지 받은 실제 수익)", mc, "에피소드 끝", "정책 기반"],
    ["REINFORCE + baseline", "Gₜ − V(Sₜ)", mc, "에피소드 끝", "정책 기반"],
    ["Actor-Critic", "Rₜ + γV(Sₜ₊₁) − V(Sₜ)  (1-step TD 오차)", td, "매 step", "정책 기반"],
    ["A2C", "위와 같음, 환경 8개의 경험을 모아 배치로", td, "경험 128개마다", "정책 기반"],
    ["PPO", "위와 같음 + 정책 변화 폭 제한(clip 0.8~1.2)", td, "1,024개마다 4번 재사용", "정책 기반"],
    ["DQN", "Rₜ + γ maxₐ Q_target(Sₜ₊₁, a)", td, "매 step (경험 재생)", "가치 기반"],
  ], { x: 0.6, y: 1.65, w: 12.1, colW: [2.6, 4.6, 0.9, 2.5, 1.5], fontSize: 14, rowH: 0.5, colAlign: ["left", "left", "center", "center", "center"] });
  bullets(s, [
    [B("MC"), ": 에피소드가 끝난 뒤 실제 수익으로 → 마지막 벌점이 (γᵏ만큼 할인되어) 모든 행동에 바로 들어감, 대신 분산이 큼"],
    [B("TD"), ": 다음 상태의 추정치를 빌려 씀(부트스트랩) → 분산은 작지만 벌점 정보가 가치 함수를 거쳐 한 step씩 거꾸로 전달"],
    ["공통: PyTorch, 신경망 RAM 128 → 128 → 128 → 출력. A3C는 A2C와 갱신 식이 같아 A2C로 대표, DDPG는 연속 행동용이라 제외"],
  ], { x: 0.6, y: 5.35, w: 12.1, h: 1.5, fontSize: 14, gap: 5 });
  s.addNotes("수업에서 배운 정책 경사 계열 다섯 개와 DQN입니다. 다섯 개는 정책망이 행동 확률을 직접 내는 정책 기반이고(baseline·Actor-Critic 계열의 가치망은 정책을 고치는 기준을 계산하는 보조 역할), DQN은 Q값을 배워 가장 큰 행동을 고르는 가치 기반입니다. 핵심 구분은 MC와 TD입니다. MC는 끝까지 기다려 실제 수익을 쓰고, TD는 다음 상태의 추정치를 빌려 씁니다. 지연 보상에서 이 차이가 어떻게 나타나는지가 질문입니다.");
}

{
  const s = slideOf("2. 적용 방법", "실험 설계", "2. 적용 방법");
  const steps = [
    ["가능성 테스트", "50만 step, seed 0\nDQN이 직진을 넘음\n→ Skiing으로 진행"],
    ["학습률 튜닝", "알고리즘마다 lr 3개\nseed 0, 100만 step\n(같은 예산)"],
    ["본 실험", "6개 × 보상 2종\nseed 1~10\n200만 step"],
    ["γ 비교", "4개 × 보상 2종\nγ 0.99 / 0.999 / 0.9999\nseed 1~5"],
    ["원인 진단 · 일반화", "타깃망 동기화, ε,\n엔트로피, 코스 섞기,\n화면 입력"],
  ];
  const W = 2.18, G = 0.3;
  steps.forEach(([h, d], i) => {
    const x = 0.6 + i * (W + G);
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.75, w: W, h: 2.05, fill: { color: i === 2 ? "E3EBF6" : C.background2 }, line: { type: "none" } });
    text(s, `${i + 1}`, { x: x + 0.18, y: 1.88, w: 0.5, h: 0.4, fontSize: 18, bold: true, color: C.accent1 });
    text(s, h, { x: x + 0.18, y: 2.3, w: W - 0.3, h: 0.35, fontSize: 15, bold: true });
    text(s, d, { x: x + 0.18, y: 2.75, w: W - 0.3, h: 1.0, fontSize: 12, color: C.text2 });
    if (i < steps.length - 1) s.addShape(pres.shapes.LINE, { x: x + W + 0.04, y: 2.78, w: G - 0.08, h: 0, line: { color: "9AA1A9", width: 1.25, endArrowType: "triangle" } });
  });
  text(s, "평가 지표", { x: 0.6, y: 4.2, w: 5.8, h: 0.35, fontSize: 16, bold: true });
  bullets(s, [
    [B("후반 20% 점수"), ": 학습 마지막 20% 에피소드의 원래 게임 점수 평균 (seed 평균 ± 표준편차)"],
    ["놓친 게이트 수, 직진(−9,013)을 넘은 seed 수"],
    ["영상·강건성 평가는 학습이 끝난 시점(last) 체크포인트 — 가장 좋았던 순간만 고르지 않음"],
  ], { x: 0.6, y: 4.65, w: 5.9, h: 2.2, fontSize: 14, gap: 5 });
  text(s, "실행", { x: 6.9, y: 4.2, w: 5.8, h: 0.35, fontSize: 16, bold: true });
  bullets(s, [
    ["학습 약 310번 (1번 = 최대 200만 step, CPU 1코어로 약 1시간)"],
    ["Oracle Cloud 12 vCPU 서버에서 12개 동시 실행, 화면 입력만 Kaggle GPU"],
    ["seed 0은 튜닝에만, 본 실험은 seed 1~10 → 고를 때 쓴 seed로 평가하지 않음"],
  ], { x: 6.9, y: 4.65, w: 5.8, h: 2.2, fontSize: 14, gap: 5 });
  s.addNotes("모든 알고리즘에 같은 step 수, 같은 튜닝 예산을 줬습니다. 튜닝에 쓴 seed 0은 본 실험에서 빼서, 고를 때 쓴 데이터로 평가하지 않게 했습니다(08강의 검증/테스트 분리와 같은 이유).");
}

{
  const s = slideOf("2. 적용 방법", "하이퍼파라미터", "2. 적용 방법");
  table(s, [
    ["항목", "값"],
    ["신경망 (공통)", "MLP: RAM 128 → 128 → 128 → 출력, ReLU, Adam"],
    ["학습량", "200만 step (1 step = 4프레임). 에피소드 길이 528 ~ 4,507 step이라 에피소드 수 대신 step으로 맞춤"],
    ["할인율 γ", "0.999 (비교 실험: 0.99, 0.9999)"],
    ["보상 · 입력 스케일", "보상 × 0.01 (양수 상수배 → 최적 정책 불변), 입력 / 255"],
    ["학습률 (튜닝)", "REINFORCE 3e-3 · +baseline 3e-4 · Actor-Critic 3e-6 · A2C 3e-5 · PPO 1e-4 · DQN 1e-4\n가치망 학습률 = 정책 × 2.5 (교재 Actor-Critic 비율)"],
    ["DQN", "버퍼 10만, 배치 32, 학습 시작 1만 step, ε 1.0 → 0.05 (처음 20만 step), 타깃망 동기화 1만 step,\n매 step 갱신, Huber 손실"],
    ["A2C · PPO", "환경 8개 · A2C는 경험 128개마다 갱신 · PPO는 1,024개 × 4 epoch × 미니배치 256, clip 0.2 · 엔트로피 보너스 0"],
  ], { x: 0.6, y: 1.65, w: 12.1, colW: [2.5, 9.6], fontSize: 14, align: "left", rowH: [0.42, 0.45, 0.62, 0.45, 0.45, 0.75, 0.75, 0.62] });
  text(s, "강의 실습 코드의 값을 기본으로 두고, 학습률만 튜닝. 타깃망 동기화는 강의(20 에피소드마다) 대신 step 기준 — 에피소드 길이가 8배 넘게 달라서", { x: 0.6, y: 6.4, w: 12.1, h: 0.4, fontSize: 12, color: C.text2 });
  s.addNotes("대부분 강의 실습 코드 값을 그대로 썼고 학습률만 튜닝했습니다. DQN은 처음엔 4 step마다 갱신하려 했지만, 튜닝에서 매 step 갱신이 확실히 좋아서 바꿨습니다(다음 장).");
}

{
  const s = slideOf("2. 적용 방법 — 하이퍼파라미터 비교 ①", "학습률: 알고리즘마다 같은 예산(후보 3개)으로 고름", "2. 적용 방법");
  const pick = (t) => ({ text: t, bold: true, color: C.accent1, fill: "E3EBF6" });
  table(s, [
    ["알고리즘", "후보 1", "후보 2", "후보 3", "선택"],
    ["REINFORCE", "3e-4   −16,522", "1e-3   −19,468", pick("3e-3   −9,013"), "3e-3"],
    ["REINFORCE + baseline", pick("3e-4   −14,883"), "1e-3   −9,013", "3e-3   −13,922", "3e-4 *"],
    ["Actor-Critic", "1e-6   −24,035", pick("3e-6   −9,013"), "1e-5   −9,013", "3e-6"],
    ["A2C", pick("3e-5   −10,163"), "1e-4   −11,741", "3e-4   −11,995", "3e-5"],
    ["PPO", pick("1e-4   −9,013"), "3e-4   −9,013", "1e-3   −9,639", "1e-4 *"],
    ["DQN", "3e-5   −13,383", pick("1e-4   −3,967"), "3e-4   −9,347", "1e-4"],
  ], { x: 0.6, y: 1.65, w: 12.1, colW: [2.9, 2.55, 2.55, 2.55, 1.55], fontSize: 14, rowH: 0.48 });
  text(s, "값: 후반 20% 점수 (재정의 보상, seed 0, 100만 step). 기준 = 후반 20%, 동점이면 작은 lr.  * 두 기준(후반 20% · greedy 평가)이 다른 lr을 고른 baseline·PPO는 검증 seed 100~102로 다시 고름 → baseline 3e-4 (−14,821 vs −16,032), PPO 동점 → 1e-4", { x: 0.6, y: 5.15, w: 12.1, h: 0.65, fontSize: 12, color: C.text2 });
  bullets(s, [
    ["정책 경사 계열 15개 설정 중 학습 후반에 직진을 넘은 것 ", RED("0개"), ", DQN은 3개 중 2개 — −9,013이 반복되는 것은 '직진에 굳음'(분석 ③)"],
    ["DQN 갱신 주기: 같은 lr 1e-4에서 ", B("매 step −3,967 (놓침 0.2)"), " vs 4 step마다 −5,408 (놓침 1.3) → 매 step 채택 (강의 코드와 같음)"],
  ], { x: 0.6, y: 5.9, w: 12.1, h: 1.0, fontSize: 14, gap: 4 });
  s.addNotes("갱신 횟수가 알고리즘마다 천 배까지 달라서 같은 학습률을 쓰면 오히려 불공정합니다. 그래서 범위는 알고리즘마다 따로 잡고, 시도 횟수는 3개로 똑같이 맞췄습니다. 여기서 이미 정책 경사 계열이 −9,013, 즉 직진에 굳는 현상이 보였습니다.");
}

// =====================================================================
// 3. 결과
// =====================================================================
pres.addSection({ title: "3. 결과" });
{
  const s = slideOf("3. 결과 — 학습 그래프", "보상 시점을 옮기자 DQN만 직진을 크게 넘었다", "3. 결과");
  const straight = D.x.map(() => -9013);
  ["original", "redistribute"].forEach((rw, k) => {
    const series = ALGO.map(([key, name]) => ({ name, labels: XLAB, values: fillNull(D.curve[rw][key]) }));
    series.push({ name: "직진 (−9,013)", labels: XLAB, values: straight });
    s.addChart(pres.charts.LINE, series, {
      x: 0.6 + k * 6.15, y: 1.6, w: 5.95, h: 4.75,
      chartColors: [...ALGO.map((a) => a[2]), HEX.accent2], lineSize: 2, lineDataSymbol: "none",
      valAxisMinVal: -32000, valAxisMaxVal: 0, valAxisMajorUnit: 8000, valAxisLabelFormatCode: "#,##0",
      showTitle: true, title: rw === "original" ? "원래 보상 (벌점이 마지막에)" : "재정의 보상 (게이트 통과 즉시)",
      showLegend: true, legendPos: "b", catAxisLabelFrequency: 1, catAxisMajorTickMark: "none", ...AX,
    });
  });
  text(s, "y: 원래 게임 점수 (어느 보상으로 학습했든 평가는 원래 점수) · x: 학습 step · γ 0.999, seed 10개 평균, 5만 step 구간 평균 · 학습 중 정책(탐색 포함) 점수", { x: 0.6, y: 6.45, w: 12.1, h: 0.4, fontSize: 12, color: C.text2 });
  s.addNotes("왼쪽이 원래 보상, 오른쪽이 재정의 보상입니다. 빨간 점선이 직진입니다. 왼쪽에서는 아무도 직진을 못 넘고, 오른쪽에서는 파란 DQN만 50만 step 무렵 직진을 크게 넘어 −4,000 근처에 안정됩니다. 다른 정책 경사 계열은 직진선에 붙거나 그 아래에 머뭅니다.");
}

{
  const s = slideOf("3. 결과 — 알고리즘 비교", "최종 성능: 원래 보상에서는 전부 실패, 재정의하면 DQN 10/10 성공", "3. 결과");
  const R = [
    // 알고리즘, 방식, [원래 점수, 놓침, 멈춤%], [재정의 점수, 놓침, 멈춤%], 직진 넘음
    ["REINFORCE", "MC", [-25803, 18.2, 80], [-19639, 16.3, 40]],
    ["REINFORCE + baseline", "MC", [-28223, 19.4, 79], [-13245, 13.6, 6]],
    ["Actor-Critic", "TD", [-10322, 12.4, 0], [-9013, 11.0, 0]],
    ["A2C", "TD", [-9141, 11.2, 0], [-12700, 14.2, 0]],
    ["PPO", "TD", [-22064, 16.7, 61], [-9029, 11.0, 0]],
    ["DQN", "TD", [-28884, 16.8, 78], [-4018, 0.1, 0]],
  ];
  const rows = [
    [{ text: "알고리즘", rowspan: 2 }, { text: "방식", rowspan: 2 }, { text: "원래 보상 (지연)", colspan: 3 }, { text: "재정의 보상 (즉시)", colspan: 3 }, { text: "직진을 넘은 seed\n(원래 / 재정의)", rowspan: 2 }],
    ["점수", "놓침", "멈춤", "점수", "놓침", "멈춤"],
  ];
  R.forEach(([a, m, o, r]) => {
    const best = a === "DQN";
    rows.push([
      { text: a, bold: best }, m,
      num(o[0]), o[1].toFixed(1), pct(o[2]),
      best ? { text: num(r[0]), bold: true, color: C.accent1, fill: "E3EBF6" } : num(r[0]),
      best ? { text: r[1].toFixed(1), bold: true, color: C.accent1, fill: "E3EBF6" } : r[1].toFixed(1),
      pct(r[2]),
      best ? { text: "0/10 · 10/10", bold: true, color: C.accent1 } : "0/10 · 0/10",
    ]);
  });
  table(s, rows, { x: 0.6, y: 1.65, w: 12.1, colW: [2.5, 0.8, 1.35, 0.9, 0.95, 1.35, 0.9, 0.95, 2.4], fontSize: 14, headRows: 2, rowH: 0.42 });
  bullets(s, [
    ["세 가지 결과 모습: ", B("멈춤"), "(옆으로 서서 시간 초과 −30,000) · ", B("직진에 굳음"), "(−9,013) · ", BLUE("완주"), "(게이트 거의 전부 통과)"],
    ["원래 보상: MC(REINFORCE 계열)와 DQN은 대부분 멈춤으로 무너지고, AC·A2C는 직진 근처 → 지연 보상은 MC·TD 모두를 막음"],
    ["재정의: DQN은 seed 10개 모두 −4,018 ± 468, 놓침 0.1 → 직진보다 약 5,000점 높음. 정책 경사 계열은 직진에 굳거나 그 아래"],
  ], { x: 0.6, y: 5.85, w: 12.1, h: 1.0, fontSize: 13, gap: 3 });
  text(s, "γ 0.999, seed 10개 평균, 후반 20% 기준. 멈춤 = 후반 20% 에피소드 중 시간 초과 비율", { x: 0.6, y: 5.5, w: 12.1, h: 0.3, fontSize: 12, color: C.text2 });
  s.addNotes("숫자로 보면 더 분명합니다. 원래 보상에서는 여섯 개 모두 직진을 못 넘었습니다. 재정의 보상에서는 DQN만 열 개 seed 전부가 직진을 넘었고, 게이트를 거의 하나도 놓치지 않습니다. 실패에도 모양이 있는데, 멈춤과 직진 굳음 두 가지입니다. 이 두 가지를 다음 장들에서 하나씩 분석합니다.");
}

{
  const s = slideOf("3. 결과 — 결과 동영상", "결과 동영상", "3. 결과");
  const V = [
    ["1_dqn_init_15s.mp4", "cover_init.png", "① 학습 전 DQN", "출발하자마자 꺾어 나무에 걸림 → 시간 초과 −30,000 (앞 15초만)"],
    ["2_dqn_final.mp4", "cover_final.png", "② 학습 후 DQN (재정의 보상)", "게이트 20개 모두 통과, −3,510"],
    ["3_actor_critic_straight.mp4", "cover_ac.png", "③ Actor-Critic (재정의 보상)", "직진에 굳음: 11개 놓침, −9,013"],
  ];
  const W = 3.43, H = 4.5, G = 0.9, X0 = 0.6 + (12.1 - (3 * W + 2 * G)) / 2;
  V.forEach(([f, c, h, d], i) => {
    const x = X0 + i * (W + G);
    videoOrCover(s, f, c, x, 1.6, W, H);
    text(s, h, { x, y: 6.18, w: W, h: 0.3, fontSize: 14, bold: true });
    text(s, d, { x, y: 6.5, w: W, h: 0.45, fontSize: 12, color: C.text2 });
  });
  s.addNotes("영상은 학습이 끝난 시점(last) 체크포인트로 찍었고, 원래 보상으로 채점했습니다. ②는 seed 10개 중 마지막 체크포인트 점수가 가장 좋은 seed 9입니다(seed 평균은 −4,018). 재생 속도는 실제 게임의 2배입니다. ③은 처음부터 끝까지 아무것도 안 하고 직진만 합니다.");
}

{
  const s = slideOf("3. 결과 — 분석 ①", "원래 보상: 할인하면 '멈춤'이 덜 나빠 보인다", "3. 결과");
  const hl = (t) => ({ text: t, bold: true, color: C.accent2, fill: "F8E5E3" });
  table(s, [
    [{ text: "정책", rowspan: 2 }, { text: "실제 점수", rowspan: 2 }, { text: "원래 보상 — 할인 수익 G₀", colspan: 3 }, { text: "재정의 G₀", rowspan: 2 }],
    ["γ 0.99", "γ 0.999", "γ 0.9999"],
    ["직진 (11개 놓침)", "−9,013", "−6.9", "−59.8", "−86.4", "+7.9"],
    ["멈춤 (항상 왼쪽 → 시간 초과)", "−30,000", hl("−6.7"), hl("−65.8"), "−241.5", "−65.8"],
    ["무작위 (5판 평균)", "−16,392", "−6.7", "−70.2", "−149.1", "−35.3"],
  ], { x: 0.6, y: 1.65, w: 12.1, colW: [3.6, 1.7, 1.7, 1.7, 1.7, 1.7], fontSize: 14, headRows: 2, rowH: 0.48 });
  text(s, "G₀: 처음 상태에서 본 할인 수익 (보상 × 0.01). 재정의 열은 γ 0.999. 학습 없이 정책만 돌려 계산", { x: 0.6, y: 4.15, w: 12.1, h: 0.3, fontSize: 12, color: C.text2 });
  bullets(s, [
    ["멈춤으로 끝나면 게임이 게이트 벌점을 주지 않음 → −30,000이 전부 '시간'이라 작은 벌점으로 잘게 나뉘어 할인됨"],
    [B("γ 0.99"), ": 528 step 뒤 벌점은 0.005배 → 멈춤(−6.7)이 직진(−6.9)보다 좋아 보임 = ", RED("목표 자체가 틀림")],
    [B("γ 0.999"), ": 멈춤(−65.8)이 무작위(−70.2)보다 좋아 보임 → 무작위로 시작한 정책에게 '멈춤'이 개선 방향"],
    [B("재정의"), ": 모든 γ에서 G₀ 순위 = 실제 점수 순위 → 함정이 사라짐"],
  ], { x: 0.6, y: 4.6, w: 12.1, h: 2.3, fontSize: 15, gap: 6 });
  s.addNotes("원래 보상에서 왜 멈춤으로 무너지는지 학습 없이 계산해 봤습니다. 멈추면 게이트 벌점이 아예 안 붙고, 시간 벌점은 오래 걸쳐 나눠 오기 때문에 할인되면 덜 아프게 보입니다. 즉 알고리즘이 고장 난 게 아니라, 지연 보상에 할인이 겹친 목표를 충실히 따라간 결과입니다.");
}

{
  const s = slideOf("3. 결과 — 하이퍼파라미터 비교 ②", "할인율 γ: MC는 γ를 키우면 나아지고, DQN은 그대로", "3. 결과");
  const bl = (t) => ({ text: t, bold: true, color: C.accent1, fill: "E3EBF6" });
  const mc = (t) => ({ text: t, bold: true, color: C.accent6 });
  table(s, [
    [{ text: "알고리즘", rowspan: 2 }, { text: "원래 보상 (지연)", colspan: 3 }, { text: "재정의 보상 (즉시)", colspan: 3 }],
    ["γ 0.99", "γ 0.999", "γ 0.9999", "γ 0.99", "γ 0.999", "γ 0.9999"],
    ["REINFORCE", "−21,726", "−25,803", "−21,659", "−18,786", "−19,639", "−16,155"],
    [{ text: "REINFORCE + baseline", bold: true }, mc("−30,030"), mc("−28,223"), mc("−14,743"), "−16,952", "−13,245", "−13,340"],
    ["Actor-Critic", "−24,848", "−10,322", "−14,297", "−9,472", "−9,013", "−9,013"],
    [{ text: "DQN", bold: true }, "−28,613", "−28,884", "−29,513", bl("−3,875"), bl("−4,018"), bl("−3,866")],
  ], { x: 0.6, y: 1.65, w: 12.1, colW: [2.9, 1.53, 1.53, 1.54, 1.53, 1.53, 1.54], fontSize: 14, headRows: 2, rowH: 0.47 });
  text(s, "후반 20% 점수, seed 평균 (γ 0.999는 seed 10개, 나머지는 5개)", { x: 0.6, y: 4.55, w: 12.1, h: 0.3, fontSize: 12, color: C.text2 });
  bullets(s, [
    ["원래 보상에서는 γ를 키워도 아무도 직진(−9,013)을 넘지 못함"],
    [ORANGE("MC (REINFORCE + baseline)"), ": γ가 클수록 크게 나아짐 (−30,030 → −14,743) — 실제 수익 Gₜ에 마지막 벌점이 덜 할인되어 바로 들어감"],
    [BLUE("TD (DQN)"), ": γ를 0.9999로 키워도 그대로 멈춤 → γ는 '볼 수 있는 거리'의 상한일 뿐 (다음 장)"],
    ["재정의 + DQN: γ와 상관없이 성공 — 게이트 보상이 약 50 step마다 와서 짧은 시야로 충분"],
  ], { x: 0.6, y: 4.95, w: 12.1, h: 1.95, fontSize: 14, gap: 5 });
  s.addNotes("MC와 TD의 차이가 가장 잘 보이는 표입니다. MC인 REINFORCE+baseline은 γ를 0.9999로 키우자 −30,000에서 −14,700으로 좋아졌습니다. 실제 수익을 쓰니 마지막 벌점이 바로 전달되기 때문입니다. 반면 TD인 DQN은 γ를 키워도 전혀 변하지 않았습니다. 그 이유가 다음 장입니다.");
}

{
  const s = slideOf("3. 결과 — 하이퍼파라미터 비교 ③", "TD의 실제 시야는 γ가 아니라 타깃망 동기화 횟수가 정한다", "3. 결과");
  bullets(s, [
    ["타깃망을 고정한 동안은 같은 목표를 맞춤 → ", B("동기화 1번 = Bellman 갱신 1번"), " (05강 가치 반복)"],
    ["벌점이 한 번에 한 step씩만 앞으로 전달됨"],
    ["1만 step마다 동기화 → 200만 step 동안 200번 → ", RED("γ 0.9999여도 약 200 step 앞까지만 봄")],
    ["확인: 학습 중 Q값 평균이 동기화마다 한 step 보상(−0.067)씩만 내려감"],
  ], { x: 0.6, y: 1.7, w: 5.3, h: 3.6, fontSize: 15, gap: 8 });
  table(s, [
    ["원래 보상, γ 0.9999", "Q값 전파 속도", "멈춤에서 벗어난 seed"],
    ["동기화 10,000 step (기본)", "1×", "0/5"],
    ["동기화 2,500", "4.2×", "0/5"],
    ["동기화 1,000", "약 9×", "0/5"],
    ["동기화 250", "약 30×", "2/5 (게이트는 못 배움)"],
    ["동기화 1,000 + ε 감쇠 100만 step", "—", "0/5"],
    ["  + ε 끝값 0.2", "—", "0/5"],
  ], { x: 6.3, y: 1.7, w: 6.4, colW: [3.1, 1.4, 1.9], fontSize: 13, rowH: 0.44 });
  s.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 5.35, w: 12.1, h: 1.45, fill: { color: C.background2 }, line: { type: "none" } });
  text(s, [
    { text: "원래 보상 DQN이 실패한 이유는 세 겹", options: { bold: true, breakLine: true } },
    { text: "① γ 0.99: 목표 자체가 멈춤 > 직진   ② γ 0.999 · 0.9999: 동기화가 적어 벌점이 앞까지 전달되지 않음   ③ 전파를 빠르게 해도 이미 멈춤에 빠진 뒤라 결승선·게이트를 다시 경험할 탐색이 없음 → ", options: {} },
    { text: "보상 시점을 옮기는 것이 가장 확실", options: { bold: true, color: C.accent1 } },
  ], { x: 0.8, y: 5.5, w: 11.7, h: 1.2, fontSize: 14 });
  s.addNotes("γ를 키웠는데 DQN이 왜 그대로였는지 확인한 실험입니다. 타깃망이 고정된 동안은 같은 목표를 맞추니 동기화 한 번이 가치 반복 한 번과 같습니다. 동기화를 자주 하면 Q값은 예상대로 비례해서 빨리 전파됐지만, 정책은 거의 멈춤에서 못 벗어났습니다. 이미 멈춤에 빠진 뒤에는 결승선 경험 자체가 안 생기기 때문입니다. 탐색을 늘려도 마찬가지였습니다.");
}

{
  const s = slideOf("3. 결과 — 분석 ④", "정책 경사 계열은 직진에 '굳는다'", "3. 결과");
  const series = ALGO.slice(0, 5).map(([key, name]) => ({ name, labels: XLAB, values: fillNull(D.entropy[key]) }));
  s.addChart(pres.charts.LINE, series, {
    x: 0.6, y: 1.6, w: 6.9, h: 4.9, chartColors: ALGO.slice(0, 5).map((a) => a[2]), lineSize: 2, lineDataSymbol: "none",
    valAxisMinVal: 0, valAxisMaxVal: 1.2, valAxisMajorUnit: 0.2, valAxisLabelFormatCode: "0.0",
    showTitle: true, title: "정책의 엔트로피 (재정의 보상, γ 0.999, seed 10개 평균)",
    showLegend: true, legendPos: "b", catAxisMajorTickMark: "none", ...AX,
  });
  bullets(s, [
    ["엔트로피: 행동 3개가 균등하면 ln 3 ≈ 1.10, 한 행동만 고르면 0"],
    ["PPO는 약 30만, Actor-Critic은 약 60만 step에 0 → 직진(−9,013)에 고정"],
    [B("on-policy"), ": 행동하는 정책 = 배우는 정책 → 굳으면 탐색도 끝. softmax의 ∇log π = (원-핫 − π) → 0이라 빠져나올 신호도 없음"],
    [BLUE("DQN (off-policy)"), ": 초반 ε 탐색으로 모은 다양한 경험을 경험 재생으로 계속 재사용"],
    ["진단 (별첨 C): ε 끝값을 0으로 해도 DQN 5/5 성공, 엔트로피 보너스로 엔트로피를 지켜도 직진은 못 넘음"],
  ], { x: 7.85, y: 1.7, w: 4.85, h: 5.1, fontSize: 14, gap: 7 });
  s.addNotes("정책 경사 계열이 −9,013에 모이는 이유입니다. 직진은 무작위보다 훨씬 좋은 지역 최적이라, 정책이 그쪽으로 확률을 몰다가 엔트로피가 0이 됩니다. 정책 경사는 자기가 해 본 행동에서만 배우기 때문에 한 번 굳으면 빠져나올 데이터가 없습니다. DQN은 오프폴리시라 과거의 다양한 경험을 계속 학습합니다. 그래서 차이를 만든 축은 MC/TD만이 아니라 '탐색을 어떻게 유지하느냐'였습니다.");
}

{
  const s = slideOf("3. 결과 — 추가 검증", "코스를 외운 것인가? — 일반화는 코스 다양성이 좌우", "3. 결과");
  s.addChart(pres.charts.BAR, [
    { name: "직진 (기준)", labels: ["원래 코스", "±15 픽셀 섞은 새 코스", "±30 픽셀 섞은 새 코스"], values: [11.0, 10.2, 12.4] },
    { name: "DQN — 원래 코스 하나로 학습", labels: ["원래 코스", "±15 픽셀 섞은 새 코스", "±30 픽셀 섞은 새 코스"], values: [0.1, 5.4, 8.6] },
    { name: "DQN — ±15 섞은 코스로 학습", labels: ["원래 코스", "±15 픽셀 섞은 새 코스", "±30 픽셀 섞은 새 코스"], values: [0.0, 0.2, 1.3] },
  ], {
    x: 0.6, y: 1.6, w: 7.0, h: 4.9, barDir: "col", barGrouping: "clustered", barGapWidthPct: 60,
    chartColors: ["C4C9D0", "8FB0DA", HEX.accent1], valAxisMinVal: 0, valAxisMaxVal: 14, valAxisMajorUnit: 2,
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelFontFace: "+mn-lt", dataLabelColor: "1F2328", dataLabelFormatCode: "0.0",
    showTitle: true, title: "놓친 게이트 수 (처음 보는 코스 20개, seed 10개 평균)", showLegend: true, legendPos: "b", ...AX,
  });
  bullets(s, [
    ["Skiing은 코스가 하나뿐 → RAM의 물체 x좌표를 옮겨 새 코스를 만듦 (게이트 판정 정상 동작 확인)"],
    ["원래 코스로 학습: 타이밍을 흔들어도(sticky 25%) 놓침 0.1이지만, 새 코스에서는 ", RED("5.4개 놓침")],
    ["섞은 코스로 학습: 처음 보는 코스에서도 ", BLUE("놓침 0.2"), " (학습보다 넓은 ±30에서도 1.3), 원래 코스 점수는 그대로(−3,723)"],
    ["sticky 켜고 학습(타이밍 다양성)으로는 안 고쳐짐 → 필요한 건 코스(배치)의 다양성"],
    ["화면 + CNN DQN도 같은 최고 점수까지 학습(별첨 B) → RAM 입력은 '반칙'이 아님"],
  ], { x: 7.95, y: 1.7, w: 4.75, h: 5.1, fontSize: 14, gap: 7 });
  s.addNotes("매번 같은 코스라서 외운 것 아니냐는 비판을 직접 확인했습니다. 코스 하나로 배운 DQN은 게이트를 15픽셀만 옮겨도 절반 가까이 놓쳤습니다. 하지만 코스를 섞어서 학습시키자 처음 보는 코스에서도 거의 놓치지 않았습니다. 일반화는 알고리즘보다 학습 데이터의 다양성이 좌우한다는 결론입니다.");
}

// =====================================================================
// 4. 결론
// =====================================================================
pres.addSection({ title: "4. 결론" });
{
  const s = slideOf("4. 결론", "결론", "4. 결론");
  const items = [
    ["지연 보상은 MC와 TD를 모두 막았다", "원래 보상에서는 6개 알고리즘 모두 직진(−9,013)을 넘지 못함. 할인과 겹쳐 '멈춤'이 덜 나빠 보이는 함정이 생김"],
    ["벌점의 시점만 옮기면 DQN은 확실히 푼다", "목표는 같고 시점만 다른 재정의 보상에서 DQN seed 10/10이 −4,018, 놓친 게이트 0.1 — γ와 상관없이"],
    ["MC와 TD는 '지연'을 다르게 견딘다", "MC는 γ를 키우면 마지막 벌점이 직접 전달되어 나아지고(−30,030 → −14,743), TD는 γ보다 타깃망 동기화 횟수가 실제 시야를 정함"],
    ["가장 큰 차이는 탐색이 만들었다", "on-policy 정책 경사는 엔트로피 0으로 직진에 굳고, off-policy DQN은 경험 재생으로 벗어남. 일반화는 학습 코스의 다양성이 좌우"],
  ];
  items.forEach(([h, d], i) => {
    const y = 1.75 + i * 1.25;
    text(s, `${i + 1}`, { x: 0.6, y, w: 0.6, h: 0.6, fontSize: 30, bold: true, color: C.accent1 });
    text(s, h, { x: 1.35, y: y + 0.02, w: 11.3, h: 0.42, fontSize: 19, bold: true });
    text(s, d, { x: 1.35, y: y + 0.5, w: 11.3, h: 0.6, fontSize: 14, color: C.text2 });
  });
  s.addNotes("네 가지로 정리합니다. 첫째, 지연 보상은 MC와 TD 모두를 막았습니다. 둘째, 벌점 시점만 옮기면 DQN은 확실히 풉니다. 셋째, MC는 γ로 지연을 견디고 TD는 동기화 횟수에 묶입니다. 넷째, 실제로 가장 큰 차이는 탐색 방식에서 나왔습니다.");
}

{
  const s = slideOf("4. 결론", "한계와 다음 단계", "4. 결론");
  text(s, "한계", { x: 0.6, y: 1.7, w: 5.8, h: 0.4, fontSize: 18, bold: true });
  bullets(s, [
    ["코스가 하나인 결정적 환경 — 코스 섞기는 x좌표만 옮긴 것이라 완전히 새로운 맵은 아님"],
    ["γ 비교는 seed 5개, 튜닝은 seed 0 하나 · 후보 3개 (계산 예산)"],
    ["정책 경사 계열은 수업 범위 설정만 사용 (GAE·엔트로피 보너스 없이 비교, 보너스는 별첨 진단만)"],
    ["시간 초과로 끝난 판은 재정의 합이 '원래 + 10,000'이 아님 (최악이라 순위는 그대로)"],
  ], { x: 0.6, y: 2.25, w: 5.9, h: 4.4, fontSize: 16, gap: 12 });
  text(s, "다음 단계", { x: 6.9, y: 1.7, w: 5.8, h: 0.4, fontSize: 18, bold: true });
  bullets(s, [
    [B("SAC"), " (엔트로피 최대화): 정책 경사 계열이 엔트로피 0으로 굳는 문제의 직접적인 대책 (11강)"],
    [B("MC 목표를 쓰는 DQN"), ": 원래 보상에서 TD 전파의 느림을 피할 수 있는지"],
    [B("화면 입력 + 코스 섞기 학습"), ": 화면 DQN은 새 코스에서 RAM보다 더 무너짐 → 다양성으로 해결되는지"],
  ], { x: 6.9, y: 2.25, w: 5.8, h: 4.4, fontSize: 16, gap: 12 });
  s.addNotes("한계는 숨기지 않고 말씀드립니다. 특히 정책 경사 계열은 수업 범위 안의 설정으로만 비교했기 때문에, 이 결과가 '정책 경사는 안 된다'는 뜻은 아닙니다. 굳는 문제의 대책으로 SAC 같은 엔트로피 최대화 방법을 다음 단계로 제시합니다.");
}

{
  const s = pres.addSlide({ masterName: "PLAIN", sectionTitle: "4. 결론" });
  text(s, "감사합니다", { x: 0.8, y: 2.7, w: 11.7, h: 1.0, fontSize: 40, bold: true });
  text(s, "질문 받겠습니다", { x: 0.8, y: 3.75, w: 11.7, h: 0.5, fontSize: 20, color: C.text2 });
  text(s, "소스: github.com/forwardprop/skiing-delayed-reward-rl", { x: 0.8, y: 6.1, w: 11.7, h: 0.35, fontSize: 13, color: C.text2 });
}

// =====================================================================
// 별첨
// =====================================================================
pres.addSection({ title: "별첨" });
{
  const s = slideOf("별첨 A", "프로그램 소스", "별첨");
  const tree = [
    "skiing_rl/",
    "  envs.py                  make_env(): Skiing-v5, RAM/화면 입력",
    "  wrappers.py              SkiingInfo (RAM → 놓친 게이트)",
    "                           GateBonusReward (보상 재정의)",
    "                           CourseShuffle (새 코스 만들기)",
    "  networks.py              MLP, CNN",
    "  agents/",
    "    reinforce.py           REINFORCE",
    "    reinforce_baseline.py  REINFORCE + baseline",
    "    actor_critic.py        Actor-Critic (1-step TD)",
    "    ppo.py                 A2C · PPO",
    "    dqn.py                 DQN (경험 재생, 타깃망)",
    "scripts/",
    "  train.py                 공통 학습 루프 · 평가 · 기록",
    "  analyze.py               결과 표 · 학습 곡선",
    "  eval_robust.py           흔들기 · 새 코스 평가",
    "  record_video.py          결과 동영상",
  ].join("\n");
  s.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 1.65, w: 6.6, h: 4.3, fill: { color: C.background2 }, line: { type: "none" } });
  text(s, tree, { x: 0.8, y: 1.8, w: 6.3, h: 4.0, fontSize: 12, fontFace: "Courier New" });
  bullets(s, [
    [B("출처"), ": 「밑바닥부터 시작하는 딥러닝 4」 공개 실습 코드(MIT License, 사이토 고키) pytorch/dqn.py · reinforce.py · actor_critic.py를 바탕으로 수정 — 각 파일 맨 위에 출처 주석"],
    [B("바꾼 점")],
    { sub: "gym → Gymnasium API (terminated / truncated 구분)" },
    { sub: "softmax 대신 logit + log_softmax (수치 안정)" },
    { sub: "교재 Actor-Critic의 target.detach() 무효 → torch.no_grad()로 목표 고정" },
    { sub: "경험 재생 버퍼: deque → numpy 배열 (같은 역할, 더 빠름)" },
    [B("RL 라이브러리 사용 안 함"), " (Stable-Baselines3 등). 사용: Gymnasium · ale-py · PyTorch · NumPy · Matplotlib"],
    [B("전체 소스"), ": github.com/forwardprop/skiing-delayed-reward-rl"],
  ], { x: 7.55, y: 1.7, w: 5.15, h: 5.1, fontSize: 13, gap: 6 });
}

{
  const s = slideOf("별첨 B", "화면 입력 + CNN DQN (Kaggle GPU)", "별첨");
  table(s, [
    ["", "원래 코스", "sticky 25%", "±15 새 코스", "±30 새 코스"],
    ["화면 seed 1 (last)", "−30,000 (멈춤)", "−14,218", "−27,801", "−28,985"],
    ["화면 seed 2 (last)", "−30,000 (멈춤)", "−27,589", "−28,971", "−29,066"],
    ["화면 seed 3 (last)", { text: "−4,135 (놓침 0)", bold: true }, "−4,077", "−26,526", "−29,003"],
    ["(비교) RAM seed 1~10 평균", "−3,882 (놓침 0.1)", "−5,708", "−10,074", "−12,514"],
  ], { x: 0.6, y: 1.65, w: 12.1, colW: [3.3, 2.4, 2.1, 2.15, 2.15], fontSize: 14, rowH: 0.46 });
  bullets(s, [
    ["전처리: 흑백 210×160 → 2×2 평균 105×80, 4프레임 쌓기 · Q망: Nature DQN 구조 (conv 3층 + fc 512), 나머지 설정은 RAM과 같음"],
    ["학습 중 평가 최고 −3,466 ~ −3,618, 직진을 넘는 시점 40만~50만 step → ", B("RAM과 같은 속도 · 같은 점수")],
    ["다만 후반이 불안정 (seed 1·2는 마지막 체크포인트가 멈춤), 새 코스에서는 RAM보다 더 무너짐"],
    ["한계: seed 3개, 실행당 GPU 4~5시간 (RAM은 CPU 1코어로 약 1시간)"],
  ], { x: 0.6, y: 4.3, w: 12.1, h: 2.5, fontSize: 14, gap: 6 });
}

{
  const s = slideOf("별첨 C", "탐색 진단: DQN ε 0 · 엔트로피 보너스", "별첨");
  table(s, [
    ["설정 (재정의 보상, γ 0.999)", "후반 20% 점수", "엔트로피", "직진을 넘은 seed"],
    ["DQN (ε 끝값 0.05, 본 실험)", "−4,018", "—", "10/10"],
    ["DQN ε 끝값 0", { text: "−3,977", bold: true }, "—", { text: "5/5", bold: true }],
    ["PPO (β 0, 본 실험)", "−9,029", "0.00", "0/10"],
    ["PPO 엔트로피 보너스 β 0.01", "−9,716", "0.04", "0/5"],
    ["A2C (β 0, 본 실험)", "−12,700", "0.40", "0/10"],
    ["A2C 엔트로피 보너스 β 0.01", "−15,780", "1.02", "0/5"],
  ], { x: 0.6, y: 1.65, w: 12.1, colW: [4.9, 2.4, 2.0, 2.8], fontSize: 14, rowH: 0.45 });
  bullets(s, [
    ["DQN은 ε을 끝까지 남기지 않아도 성공 → 계속된 무작위 행동보다 ", B("초반 탐색 + 경험 재생(off-policy)"), "이 핵심"],
    ["엔트로피 보너스 (손실 − β·H, 수업 밖 기법이라 본 비교에 넣지 않음): PPO는 엔트로피가 남지만 직진을 못 넘고, A2C는 원래도 굳지 않았음 → A2C는 굳음보다 이점 신호(1-step, 배치 128)가 약한 것이 원인으로 보임"],
    ["β는 seed 0에서 {0.01, 0.05} 중 선택, 본 실험은 seed 1~5"],
  ], { x: 0.6, y: 5.0, w: 12.1, h: 1.9, fontSize: 14, gap: 5 });
}

{
  const s = slideOf("별첨 D", "핵심 코드: DQN 갱신 (skiing_rl/agents/dqn.py)", "별첨");
  const code = [
    "def observe(self, state, action, reward, next_state, terminated, truncated):",
    "    self.buffer.add(state, action, reward, next_state, float(terminated))",
    "    self.steps += 1",
    "    if self.steps % self.target_sync == 0:          # 1만 step마다 타깃망 동기화",
    "        self.qnet_target.load_state_dict(self.qnet.state_dict())",
    "    if self.steps < self.learning_starts or self.steps % self.train_freq != 0:",
    "        return None",
    "    return self._update()",
    "",
    "def _update(self):",
    "    s, a, r, s2, done = self.buffer.sample(self.batch_size)   # 경험 재생",
    "    q = self.qnet(s).gather(1, a.unsqueeze(1)).squeeze(1)     # Q(Sₜ, Aₜ)",
    "    with torch.no_grad():                                     # 목표는 고정",
    "        next_q = self.qnet_target(s2).max(1)[0]",
    "        target = r + self.gamma * next_q * (1.0 - done)       # TD 목표",
    "    loss = F.smooth_l1_loss(q, target)                        # Huber 손실",
    "    self.optimizer.zero_grad(); loss.backward(); self.optimizer.step()",
  ].join("\n");
  s.addShape(pres.shapes.RECTANGLE, { x: 0.6, y: 1.65, w: 12.1, h: 4.1, fill: { color: C.background2 }, line: { type: "none" } });
  text(s, code, { x: 0.8, y: 1.8, w: 11.7, h: 3.85, fontSize: 12, fontFace: "Courier New" });
  text(s, "terminated(게임이 정말 끝남)일 때만 다음 상태 가치를 0으로 둠. 시간 제한으로 잘린 truncated와 구분 — 잘린 것을 끝난 것으로 처리하면 '여기서 미래 가치 0'이라는 거짓 목표를 배움. (Double DQN 분기는 생략)", { x: 0.6, y: 5.95, w: 12.1, h: 0.6, fontSize: 13, color: C.text2 });
}

// ---------- 저장 + 테마 색 적용 ----------
(async () => {
  await pres.writeFile({ fileName: OUT });
  // pptxgenjs는 테마 색을 Office 기본값으로 써 버림 → theme1.xml의 색 목록을 THEME으로 바꿔 넣음
  const JSZip = require("jszip");
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT), { createFolders: false });
  const f = "ppt/theme/theme1.xml";
  let xml = await zip.file(f).async("string");
  const sys = { dk1: "windowText", lt1: "window" };
  for (const [k, v] of Object.entries(THEME.colors)) {
    xml = xml.replace(new RegExp(`<a:${k}>[\\s\\S]*?</a:${k}>`), `<a:${k}><a:srgbClr val="${v}"/></a:${k}>`);
  }
  xml = xml.replace(/(<a:(?:theme|clrScheme|fontScheme)\b[^>]*?\bname=")[^"]*"/g, `$1${THEME.name}"`);
  zip.file(f, xml);
  // 학습 곡선의 '직진' 기준선만 점선으로 (pptxgenjs의 lineDash는 차트 전체에 하나만 됨)
  for (const name of Object.keys(zip.files).filter((n) => /^ppt\/charts\/chart\d+\.xml$/.test(n))) {
    let c = await zip.file(name).async("string");
    c = c.replace(/<c:ser>[\s\S]*?<\/c:ser>/g, (ser) => (ser.includes("직진 (") ? ser.replace(/<a:prstDash val="solid"\/>/g, '<a:prstDash val="dash"/>') : ser));
    zip.file(name, c);
  }
  // pptxgenjs는 한 문단 안의 run마다 <a:pPr>를 새로 써서(굵게 한 단어 등) 글머리표가 지워짐 → 문단마다 첫 pPr만 남김
  for (const name of Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    let x = await zip.file(name).async("string");
    x = x.replace(/<a:p>[\s\S]*?<\/a:p>/g, (para) => {
      let seen = false;
      return para.replace(/<a:pPr\b[^>]*?(?:\/>|>[\s\S]*?<\/a:pPr>)/g, (m) => (seen ? "" : ((seen = true), m)));
    });
    zip.file(name, x);
  }
  // 폴더 항목 없이 다시 묶음 (폴더 항목이 있으면 클라우드 저장소에서 열기 실패하는 경우가 있음)
  const clean = new JSZip();
  for (const [name, entry] of Object.entries(zip.files)) {
    if (!entry.dir) clean.file(name, await entry.async("nodebuffer"), { createFolders: false });
  }
  fs.writeFileSync(OUT, await clean.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("→", OUT);
})();
