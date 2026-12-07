import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Arm {
  key: "R" | "I";
  name: string;
  claim: string;
  n_participants: number;
  observed: number;
  draws: number;
  n_extreme: number;
  randomization_p: number;
  classical_p: number;
  hc3_p: number;
  exposure_shift: number;
  infeed: [number, number, number];
  validator_p: number;
  validator_n_extreme: number;
  band: [number, number];
}

const PREFS_KEY = "study126-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const p4 = (v: number) => v.toFixed(4);
const count = (v: number) => v.toLocaleString("en-US");
const signed = (v: number) => (v > 0 ? "+" : "") + v.toFixed(4);
const deg = (v: number) => v.toFixed(2);

const LO = 0.033;
const HI = 0.054;
const W = 640;
const X0 = 132;
const X1 = W - 24;
const x = (p: number) => X0 + ((p - LO) / (HI - LO)) * (X1 - X0);

function marker(kind: "rand" | "classical" | "hc3", cx: number, cy: number, muted: boolean): string {
  const cls = `mk mk-${kind}${muted ? " mk-other" : ""}`;
  if (kind === "rand") return `<circle class="${cls}" cx="${cx}" cy="${cy}" r="7"/>`;
  if (kind === "classical") return `<circle class="${cls}" cx="${cx}" cy="${cy}" r="6.5" fill="none"/>`;
  return `<rect class="${cls}" x="${cx - 6}" y="${cy - 6}" width="12" height="12" fill="none"/>`;
}

function rulerSvg(arm: Arm, other: Arm | null, shown: number): string {
  const ROW = 96;
  const rows: { a: Arm; y: number; muted: boolean }[] = [{ a: arm, y: 52, muted: false }];
  if (other) rows.push({ a: other, y: 52 + ROW, muted: true });
  const h = rows.length * ROW + 44;
  const [b0, b1] = arm.band;
  const ticks = Array.from({ length: 22 }, (_, i) => LO + i * 0.001)
    .map((t, i) => `<line class="tick" x1="${x(t)}" x2="${x(t)}" y1="${h - 30}" y2="${h - 30 + (i % 5 === 2 ? 10 : 5)}"/>`)
    .join("");
  const kinds: ("rand" | "classical" | "hc3")[] = ["rand", "classical", "hc3"];
  const labels = ["Randomization", "Classical OLS", "HC3 robust"];
  const marks = rows
    .map(({ a, y, muted }) => {
      const vals = [a.randomization_p, a.classical_p, a.hc3_p];
      const lines = kinds.map((k, i) => {
        const yy = y + i * 22;
        const pt = i < shown || muted ? marker(k, x(vals[i]), yy, muted) : "";
        return `<text class="axis-label" x="${X0 - 12}" y="${yy + 4}" text-anchor="end">${labels[i]}</text><line class="stem" x1="${X0}" x2="${X1}" y1="${yy}" y2="${yy}"/>${pt}`;
      }).join("");
      return `<text class="row-label" x="8" y="${y - 18}">${a.name}</text>${lines}`;
    })
    .join("");
  return `<svg viewBox="0 0 ${W} ${h}" role="img" aria-labelledby="ruler-title ruler-desc">
    <title id="ruler-title">p-values for ${arm.name} on stems from 0.033 to 0.054</title>
    <desc id="ruler-desc">Randomization p ${p4(arm.randomization_p)}, classical p ${p4(arm.classical_p)}, HC3 p ${p4(arm.hc3_p)}. The 0.05 line and the inconclusive band from ${p4(b0)} to ${p4(b1)} sit to the right of all three.</desc>
    <rect class="band" x="${x(b0)}" y="24" width="${x(b1) - x(b0)}" height="${h - 54}"/>
    <line class="alpha" x1="${x(0.05)}" x2="${x(0.05)}" y1="20" y2="${h - 24}"/>
    <text class="axis-label" x="${x(0.05)}" y="14" text-anchor="middle">0.05</text>
    <line class="stem base" x1="${X0}" x2="${X1}" y1="${h - 30}" y2="${h - 30}"/>
    ${ticks}
    <text class="axis-label" x="${x(b0) - 4}" y="${h - 6}" text-anchor="end">${p4(b0)}</text>
    <text class="axis-label" x="${x(b1) + 4}" y="${h - 6}">${p4(b1)}</text>
    ${marks}
  </svg>`;
}

function evidenceRows(arm: Arm): string {
  const rows: [string, string][] = [
    ["Participants", `${arm.n_participants}`],
    ["Observed coefficient", `${deg(arm.observed)} degrees`],
    ["Randomization p", `${p4(arm.randomization_p)} (${count(arm.n_extreme)} of ${count(arm.draws)} draws)`],
    ["Classical OLS p", p4(arm.classical_p)],
    ["HC3 robust p", p4(arm.hc3_p)],
    ["Separate validator p", `${p4(arm.validator_p)} (${count(arm.validator_n_extreme)} of ${count(arm.draws)})`],
    ["Shift in AAPA share", signed(arm.exposure_shift)],
    ["In-feed coefficient (paper's mixed model, refit)", `${arm.infeed[0].toFixed(3)} [${arm.infeed[1].toFixed(3)}, ${arm.infeed[2].toFixed(3)}]`],
  ];
  return rows.map(([k, v]) => `<dt>${k}</dt><dd class="fig">${v}</dd>`).join("");
}

function render(data: StudyData): void {
  const arms = data.arms as Arm[];
  const prefs = readPrefs(PREFS_KEY, { arm: "R", compare: false });
  let current: Arm = arms.find((a) => a.key === prefs.arm) ?? arms[0];
  let compare = prefs.compare === true;
  let shown = 3;

  app.innerHTML = `
    <p class="saved">Saved example: the Reduced arm opens first. Pick an arm, compare it with the other, then export.</p>
    <fieldset class="picker">
      <legend>Arm</legend>
      ${arms.map((a) => `<label class="seg"><input type="radio" name="arm" value="${a.key}" data-arm="${a.key}"> ${a.name}</label>`).join("")}
    </fieldset>
    <label class="check"><input type="checkbox" id="compare"> Compare with the other arm</label>
    <p id="result" class="result"></p>
    <div class="scroll-region" role="region" aria-label="p-value stem ruler" tabindex="0"><div id="ruler"></div></div>
    <ul class="key">
      <li><span class="sw sw-rand" aria-hidden="true"></span>Randomization p (our test)</li>
      <li><span class="sw sw-classical" aria-hidden="true"></span>Classical OLS p (paper's model, refit)</li>
      <li><span class="sw sw-hc3" aria-hidden="true"></span>HC3 robust p (refit)</li>
    </ul>
    <div class="motion">
      <button type="button" id="play">Place the markers one by one</button>
      <button type="button" id="pause">Pause</button>
      <span id="playstate" aria-live="polite">ready</span>
    </div>
    <h3 class="ev-head">Evidence for the selected arm</h3>
    <dl id="evidence" class="pair-list"></dl>
    <button type="button" id="export" class="primary">Download evidence card (JSON)</button>
    <p class="hint">The card carries the data hash and claim ids; <code>website/tools/check_export.py</code> checks it against the published data.</p>`;

  const resultEl = app.querySelector<HTMLElement>("#result")!;
  const rulerEl = app.querySelector<HTMLElement>("#ruler")!;
  const evidenceEl = app.querySelector<HTMLElement>("#evidence")!;
  const compareEl = app.querySelector<HTMLInputElement>("#compare")!;
  const stateEl = app.querySelector<HTMLElement>("#playstate")!;

  const draw = () => {
    const other = compare ? arms.find((a) => a.key !== current.key) ?? null : null;
    rulerEl.innerHTML = rulerSvg(current, other, shown);
    resultEl.textContent = `${current.name}: randomization p ${p4(current.randomization_p)}, classical p ${p4(current.classical_p)}, ${current.n_participants} participants`;
    evidenceEl.innerHTML = evidenceRows(current);
    app.querySelectorAll<HTMLInputElement>("input[name=arm]").forEach((r) => {
      r.checked = r.value === current.key;
    });
    compareEl.checked = compare;
  };
  const save = () => writePrefs(PREFS_KEY, { arm: current.key, compare });

  const playback = new Playback(4, 600, (i) => { shown = i; draw(); }, (s) => { stateEl.textContent = s; });

  app.querySelectorAll<HTMLInputElement>("input[name=arm]").forEach((r) =>
    r.addEventListener("change", () => {
      current = arms.find((a) => a.key === r.value) ?? current;
      save();
      draw();
    }),
  );
  compareEl.addEventListener("change", () => { compare = compareEl.checked; save(); draw(); });
  app.querySelector("#play")!.addEventListener("click", () => { playback.reset(); playback.play(); });
  app.querySelector("#pause")!.addEventListener("click", () => playback.pause());
  if (reducedMotion.matches) app.querySelector<HTMLElement>(".motion")!.hidden = true;

  app.querySelector("#export")!.addEventListener("click", () => {
    const other = arms.find((a) => a.key !== current.key)!;
    downloadJson(`evidence-card-${current.key}.json`, { arm: current, compared_with: compare ? other.key : null }, data, [current.claim, "C3", "C4", "C7", "C8", "C11"]);
  });

  draw();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.arms) || data.arms.length !== 2) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
