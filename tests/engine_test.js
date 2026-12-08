// Unit tests for the progression engine (the block between ENGINE-START and ENGINE-END in index.html).
// Run: node tests/engine_test.js   Prints PASS/FAIL lines and 'cases N fails M'.
const fs = require('fs'), vm = require('vm'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const a = src.indexOf('/*ENGINE-START*/'), b = src.indexOf('/*ENGINE-END*/');
if (a < 0 || b < 0) { console.log('FAIL engine markers missing'); process.exit(1); }
const sb = {}; vm.createContext(sb); vm.runInContext(src.slice(a, b) + ';this.pgPrescribe=pgPrescribe;this.PG_KG=PG_KG;', sb);
const { pgPrescribe, PG_KG } = sb;
let n = 0, fails = 0;
const ok = (name, c, d) => { n++; if (!c) fails++; console.log((c ? 'PASS ' : 'FAIL ') + name + (d !== undefined && !c ? ' | ' + JSON.stringify(d) : '')); };
const addDays = (d, k) => new Date(Date.parse(d + 'T12:00:00Z') + k * 864e5).toISOString().slice(0, 10);
const STEPS_KG = { barLo: 5, barUp: 2.5, db: 2, kb: 4, stack: 5 }, STEPS_LB = { barLo: 10, barUp: 5, db: 5, kb: 8, stack: 10 };
const C = (o) => Object.assign({ today: '2026-06-30', unit: 'kg', mode: 'total', goal: 'muscle', steps: STEPS_KG, small: false, hist: [] }, o);
const squat = { rx0: '3x8', sets0: 3, cls: 'main', eq: 'bar', upper: false };
const X = (d, reps, load, k = 3, extra) => Object.assign({ d, sets: Array.from({ length: k }, () => [reps, load]), mode: 'total' }, extra);
/* log exactly what is prescribed, on the given days. user = optional function(P, i) -> sets override */
function run(ex, days, o = {}, user) {
  const hist = [], out = [];
  days.forEach((d, i) => {
    const P = pgPrescribe(ex, C(Object.assign({}, o, { today: d, hist })));
    out.push(P);
    const sets = user ? user(P, i) : null;
    hist.push(sets ? { d, sets, mode: o.mode || 'total' } : X(d, P.n || 1, P.load != null ? P.load : (ex.cls === 'main' || ex.cls === 'comp' || ex.cls === 'power' ? (o.start || 60) : 0), P.sets, { mode: o.mode || 'total' }));
  });
  return { out, hist };
}
const days = (k, step = 3) => Array.from({ length: k }, (_, i) => addDays('2026-05-01', i * step));

// 1 new lift, no history: conservative start, the first session sets the baseline
{ const P = pgPrescribe(squat, C()); ok('no history: bottom-range reps, no load, first', P.n === 8 && P.load === null && P.first && P.rx === '3x8', P); }
{ const P = pgPrescribe({ rx0: '4x6', sets0: 4, cls: 'main', eq: 'bar' }, C({ goal: 'fit' })); ok('no history: rep target is pulled into the goal range (fit 8 to 12)', P.n === 8 && P.rx === '4x8', P); }

// 2 five sessions as prescribed: reps climb to the top of the range, then one load step and a reset
{ const { out } = run(squat, days(6)); const seq = out.map(p => p.n + '@' + p.load);
  ok('as prescribed: reps 8, 9, 10 then +5 kg and back to 6', seq.slice(0, 5).join(' ') === '8@null 9@60 10@60 6@65 7@65', seq);
  ok('as prescribed: the up step says so in plain words', /^Up 5 kg: all 3 sets of 10 done last time\.$/.test(out[3].reason), out[3].reason);
  ok('as prescribed: never reps and load together', out.every((p, i) => i < 2 || !(p.load > out[i - 1].load && p.n > out[i - 1].n)), seq); }

// 3 user logs heavier than suggested
{ const { out } = run(squat, days(4), {}, (P, i) => i === 2 ? Array(3).fill([8, 70]) : null);
  ok('heavier than suggested: the logged weight is the new baseline', out[3].load === 70 && out[3].n === 8 && /weight you logged/.test(out[3].reason), out[3]); }
{ const { out } = run(squat, days(4), {}, (P, i) => i === 1 ? Array(3).fill([P.n, 70]) : null);
  ok('heavier at the target reps: the logged weight is the baseline and the next step is taken from there', out[2].load === 70 && out[2].n === out[1].n + 1, [out[1], out[2]]); }

// 4 misses: two small misses, then a stall reset of -10%, rounded down to a plate
{ const { out } = run(squat, days(6), {}, (P, i) => i >= 2 ? Array(3).fill([P.n - 1, P.load || 60]) : null);
  ok('one small miss: same prescription, "a few reps short"', out[3].n === out[2].n && out[3].load === out[2].load && /a few reps short/.test(out[3].reason) && out[3].decision === 'repeat', out[3]);
  ok('second miss in a row at the same load: -10% reset to the bottom of the range', out[4].load === 50 && out[4].n === 6 && out[4].decision === 'reset' && /^Back to 50 kg: two sessions short\. Build up again from here\.$/.test(out[4].reason), out[4]); }
{ const { out } = run(squat, days(4), {}, (P, i) => i >= 2 ? Array(3).fill([Math.floor(P.n * .6), P.load || 60]) : null);
  ok('big miss (more than 20% short): -10% now', out[3].decision === 'reset' && out[3].load === 50, out[3]); }
// three stalls within 8 weeks: change the stimulus
{ const hist = []; let P; let last;
  for (let i = 0, d = '2026-05-01'; i < 12; i++, d = addDays(d, 4)) { P = pgPrescribe(squat, C({ today: d, hist })); last = P; hist.push({ d, sets: Array(3).fill([Math.max(1, Math.floor(P.n * .5)), P.load || 60]), mode: 'total' }); if (P.decision === 'stimulus') break; }
  ok('three stalls within 8 weeks: the rep target moves up and the weight comes down', last.decision === 'stimulus' && /Three stalls in eight weeks/.test(last.reason) && last.n === 8, last); }

// 5 time off
{ const ctx = d => C({ today: d, hist: [X('2026-05-01', 8, 60), X('2026-05-04', 9, 60), X('2026-05-07', 10, 60)] });
  const P20 = pgPrescribe(squat, ctx('2026-05-27')), P35 = pgPrescribe(squat, ctx('2026-06-11')), P5 = pgPrescribe(squat, ctx('2026-05-12'));
  ok('20 days off: about -10% load (50 kg after rounding down to a plate)', P20.load === 50 && /Lighter: 3 weeks since you last did this\./.test(P20.reason), P20);
  ok('35 days off: about -20% load and reps at the bottom of the range', P35.load === 45 && P35.n === 6 && P35.mark === 'down', P35);
  ok('5 days off: normal progression', P5.decision === 'up' && P5.load === 65, P5); }

// 6 soreness hold, and non-comparable exposures never count as misses
{ const hist = [X('2026-05-01', 8, 60), X('2026-05-04', 9, 60)];
  const P = pgPrescribe(squat, C({ today: '2026-05-08', hist, holdWhy: 'your knee is sore today.' }));
  ok('sore knee on squats: held at what was last done, with the reason', P.decision === 'hold' && P.n === 9 && P.load === 60 && P.reason === 'Held: your knee is sore today.', P); }
{ const hist = [X('2026-05-01', 8, 60), X('2026-05-04', 9, 60), Object.assign(X('2026-05-07', 3, 40), { nc: true }), Object.assign(X('2026-05-10', 3, 40), { nc: true })];
  const P = pgPrescribe(squat, C({ today: '2026-05-13', hist }));
  ok('simplified-level or soreness-swap sessions are ignored: no miss counted', P.decision === 'reps' && P.n === 10 && P.load === 60, P); }

// 7 kg and lb: same physical load, correct step
{ const hist = [X('2026-05-01', 10, 60)];
  const kg = pgPrescribe(squat, C({ today: '2026-05-04', hist })), lb = pgPrescribe(squat, C({ today: '2026-05-04', hist, unit: 'lb', steps: STEPS_LB }));
  ok('kg: 60 kg at the top of the range goes to 65 kg', kg.load === 65, kg);
  const lbv = lb.load * PG_KG; ok('lb: the same 60 kg (132 lb) goes up one 10 lb step to 140 lb', Math.abs(lbv - 140) < .05 && /^Up 10 lb:/.test(lb.reason), [lbv, lb.reason]); }

// 8 dumbbells: per hand and total
{ const db = { rx0: '3x10', sets0: 3, cls: 'comp', eq: 'db', upper: true };
  const h = [X('2026-05-01', 12, 20, 3, { mode: 'each' })];
  const each = pgPrescribe(db, C({ today: '2026-05-04', hist: h, mode: 'each' })), tot = pgPrescribe(db, C({ today: '2026-05-04', hist: h, mode: 'total' }));
  ok('dumbbells per hand: 20 kg at the top goes to 22 kg a hand', each.load === 22, each);
  ok('dumbbells shown as total: 40 kg goes to 44 kg total, same jump', tot.load === 44, tot); }

// 8b entries from before this release have no sets: they count as done exactly as prescribed
{ const h = [{ d: '2026-05-01', ap: true, loads: [60], mode: 'total' }, { d: '2026-05-04', ap: true, loads: [60], mode: 'total' }];
  const P = pgPrescribe(squat, C({ today: '2026-05-08', hist: h }));
  ok('older entries without sets are done as prescribed, never a miss', P.n === 10 && P.load === 60 && P.decision === 'reps', P);
  const Q = pgPrescribe(squat, C({ today: '2026-05-08', hist: [{ d: '2026-05-01', ap: true, loads: [], mode: 'total' }] }));
  ok('older entry with no weight: reps climb, load stays unknown', Q.n === 9 && Q.load === null, Q); }

// 9 edit and delete recompute
{ const h = [X('2026-05-01', 8, 60), X('2026-05-04', 9, 60), X('2026-05-07', 10, 60)];
  const full = pgPrescribe(squat, C({ today: '2026-05-10', hist: h })), del = pgPrescribe(squat, C({ today: '2026-05-10', hist: h.slice(0, 2) })), ed = pgPrescribe(squat, C({ today: '2026-05-10', hist: [h[0], h[1], X('2026-05-07', 10, 70)] }));
  ok('deleting the last session recomputes the prescription', full.load === 65 && del.n === 10 && del.load === 60, [full, del]);
  ok('editing a past weight recomputes the prescription', ed.load === 75, ed); }

// 10 bodyweight
{ const sq = { rx0: '3x12', sets0: 3, cls: 'bw', eq: '', harder: 'lunge', harderN: 8 };
  const { out } = run(sq, days(14, 2), { goal: 'fit' });
  const v = out.find(p => p.decision === 'variant');
  ok('bodyweight: reps climb to the cap (20)', out.some(p => p.n === 20), out.map(p => p.n));
  ok('bodyweight: cap logged twice moves to the harder version at the bottom of its range', v && v.variant === 'lunge' && v.variantN === 8, v); }
{ const mx = { rx0: '3x max', sets0: 3, cls: 'bw', eq: '' };
  const P0 = pgPrescribe(mx, C()), P1 = pgPrescribe(mx, C({ today: '2026-05-04', hist: [{ d: '2026-05-01', sets: [[12, 0], [10, 0], [9, 0]], mode: 'total' }] }));
  ok('max sets: first time shows max', P0.rx === '3x max', P0); ok('max sets: the next target is the lowest logged set + 1', P1.rx === '3x10' && P1.n === 10, P1); }

// 11 timed holds
{ const pl = { rx0: '3x45 sec', sets0: 3, cls: 'hold', eq: '', cap: 60, harder: 'plank1' };
  const { out } = run(pl, days(8, 3), {});
  ok('timed hold: +5 sec a session up to the cap of 60', out.slice(0, 4).map(p => p.n).join() === '45,50,55,60', out.map(p => p.n));
  ok('timed hold: cap done twice offers the harder version', out.some(p => p.decision === 'variant'), out.map(p => p.decision)); }

// 12 cardio
{ const w = { rx0: '30 min', sets0: 1, cls: 'steady', eq: '' };
  const h = [], d0 = '2026-05-01'; let last;
  for (let i = 0; i < 14; i++) { const d = addDays(d0, i); last = pgPrescribe(w, C({ today: d, hist: h })); h.push({ d, sets: [[last.n, 0]], mode: 'total' }); }
  const wk = h.filter(e => e.d <= addDays(d0, 6)).map(e => e.sets[0][0]), wk2 = h.filter(e => e.d > addDays(d0, 6)).map(e => e.sets[0][0]);
  ok('cardio: no more than 10% above the level of a week earlier', Math.max(...wk2) <= Math.floor(Math.max(...wk) * 1.1 + 1e-9) + 0 && Math.max(...wk2) >= 30, [wk, wk2]); }

// 13 intervals: one round more, only rounds change
{ const iv = { rx0: '5x', sets0: 5, cls: 'intv', eq: '' };
  const { out } = run(iv, days(4, 3), {});
  ok('intervals: one more round each time, as logged', out.map(p => p.sets).join() === '5,6,7,8' && out[1].rx === '6x', out.map(p => p.rx)); }

// 14 mobility and power
{ const mb = { rx0: '2x30 sec', sets0: 2, cls: 'mob' };
  ok('mobility: never progresses', pgPrescribe(mb, C({ today: '2026-05-04', hist: [X('2026-05-01', 30, 0, 2)] })).rx === '2x30 sec');
  const pw = { rx0: '3x5', sets0: 3, cls: 'power', eq: 'kb', upper: false };
  const { out } = run(pw, days(8, 3), { start: 16 });
  ok('power: reps stay low (never above 5) and the bell steps only after top reps twice', out.every(p => p.n <= 5) && out.some(p => p.load > 16), out.map(p => p.n + '@' + p.load)); }

// 15 one step per exposure, load never runs away, over a 16-week simulation
function sim(name, ex, o, weeks) {
  const hist = []; const traj = []; let d = '2026-01-05', brk = null;
  for (let w = 0; w < weeks; w++) for (const dd of [0, 2, 4]) {
    const day = addDays('2026-01-05', w * 7 + dd);
    if (w >= 6 && w < 9) continue;                                   // 3 week break
    const soreWk = w === 11; const P = pgPrescribe(ex, C(Object.assign({}, o, { today: day, hist, holdWhy: soreWk ? 'your knee is sore today.' : '' })));
    traj.push([day, w, P.rx, P.load, P.decision]);
    let sets = Array.from({ length: P.sets }, () => [P.n, P.load != null ? P.load : (o.start || 0)]);
    if ((w * 3 + dd) % 7 === 5 && P.load != null) sets = sets.map((s, i) => i === sets.length - 1 ? [Math.max(1, s[0] - 2), s[1]] : s);   // some misses
    hist.push({ d: day, sets, mode: o.mode || 'total', nc: soreWk });
  }
  return traj;
}
{ const t = sim('squat', squat, { start: 60 }, 16), loads = t.map(x => x[3]).filter(x => x != null);
  console.log('squat trajectory (week:load): ' + t.filter((x, i) => i % 3 === 0).map(x => x[1] + ':' + x[3]).join(' '));
  const jumps = t.slice(1).map((x, i) => (x[3] != null && t[i][3] != null) ? x[3] - t[i][3] : 0);
  ok('simulation squat: no jump larger than one 5 kg step, and no runaway (under 150 kg)', jumps.every(j => j <= 5) && Math.max(...loads) < 150, [Math.max(...jumps), Math.max(...loads)]);
  ok('simulation squat: lighter after the 3 week break', (() => { const i = t.findIndex(x => x[1] === 9); return t[i][3] < t[i - 1][3]; })());
  ok('simulation squat: the sore week is held', t.filter(x => x[1] === 11).every(x => x[4] === 'hold'));
  const db = { rx0: '3x10', sets0: 3, cls: 'comp', eq: 'db', upper: true }, t2 = sim('dbbench', db, { start: 20, mode: 'each' }, 16);
  console.log('dumbbell bench trajectory (week:kg per hand): ' + t2.filter((x, i) => i % 3 === 0).map(x => x[1] + ':' + x[3]).join(' '));
  const pl = { rx0: '3x45 sec', sets0: 3, cls: 'hold', cap: 60, harder: 'plank1', harderN: 30 }, t3 = sim('plank', pl, {}, 16);
  console.log('plank trajectory (week:target): ' + t3.filter((x, i) => i % 3 === 0).map(x => x[1] + ':' + x[2]).join(' '));
  ok('simulation dumbbell bench: steps of 2 kg a hand at most', t2.slice(1).every((x, i) => x[3] == null || t2[i][3] == null || x[3] - t2[i][3] <= 2));
  ok('simulation plank: never above 60 sec', t3.every(x => parseInt(String(x[2]).replace(/^\d+x/, '')) <= 60), t3.map(x => x[2])); }

console.log('cases', n, 'fails', fails); process.exit(fails ? 1 : 0);
