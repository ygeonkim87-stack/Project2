// 사이트 챗봇의 AI 답변. 비밀번호를 통과한 사람만 쓸 수 있다(index.js가 먼저 확인한다).
// 글은 Claude Haiku 5.5가 쓰고, 쓸 수 없으면(열쇠 없음, 한도, 오류) Cloudflare의 무료 AI가 쓴다.
// 순서: 질문 읽기(완성된 문장으로) → 숫자는 화면의 숫자표가 답함 → 설명이 필요하면 뜻으로 장 찾기 → 근거만 주고 답 쓰게 하기 → 숫자가 근거에 있는지 검사 → 틀리면 한 번 더 → 그래도 틀리면 화면이 준비된 답을 보여 준다.
import DATA from './chat_data.json';
import chatKit from './kit.js';
import { blocked, ask, remain, EMPTY } from './claude.js';
const K = chatKit(DATA);
export const WRITER = '@cf/google/gemma-4-26b-a4b-it';
export const FINDER = '@cf/baai/bge-m3';
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' } });
const clean = (s, n) => String(s ?? '').normalize('NFC').replace(/[\u0000-\u001f[\]]/g, ' ').trim().slice(0, n);

// 장마다 뜻을 숫자로 바꿔 둔 파일(public/vec.json). 없으면 화면이 보낸 후보 장만 쓴다.
let vec = null, tried = false;
const load = async (env, url) => {
  if (tried) return vec;
  tried = true;
  try { const r = await env.ASSETS.fetch(new URL('/vec.json', url)); if (r.ok && /json/.test(r.headers.get('content-type') || '')) vec = await r.json(); } catch {}
  return vec;
};
const embed = async (env, text) => (await env.AI.run(FINDER, { text })).data;
const nearest = (v, q, n) => v.map(({ s, v: a }) => { let d = 0, x = 0, y = 0; for (let i = 0; i < a.length; i++) { d += a[i] * q[i]; x += a[i] * a[i]; y += q[i] * q[i]; } return { s, c: d / Math.sqrt(x * y || 1) }; }).sort((a, b) => b.c - a.c).slice(0, n);
const write = async (env, content, rule = K.RULE, max = 500, temperature = 0.2) => {
  const base = { messages: [{ role: 'system', content: rule }, { role: 'user', content }], max_completion_tokens: max, temperature };
  const r = await env.AI.run(WRITER, { ...base, chat_template_kwargs: { enable_thinking: false } });
  return r?.choices?.[0]?.message?.content ?? r?.response ?? '';
};

// Claude를 먼저 쓰고, 안 되면 그 요청이 끝날 때까지 무료 AI를 쓴다. log에는 어느 AI가 썼는지와 사용량을 남긴다
const writer = (env, request, free) => {
  const log = { by: '', use: [0, 0], why: '', left: null }, who = request.headers.get('cf-connecting-ip');
  let off = free;
  return { log, run: async (content, rule, max, temperature, ms) => {
    if (!off && (log.why = await blocked(env, who))) off = true;
    if (!off) {
      try { const r = await ask(env, rule, content, ms); log.by = 'claude'; log.use = log.use.map((n, i) => n + r.use[i]); log.left = await remain(env, r.cost); return r.text; }
      catch (e) { off = true; log.why = e?.name === 'TimeoutError' ? '시간 초과' : /^claude /.test(e?.message) ? e.message.slice(0, 60) : '연결 오류'; console.log(log.why);
        // 시간을 넘겨 끊긴 답은 쓴 양을 알 수 없어 넉넉히 어림한다
        const n = e?.cost || (log.why === '시간 초과' ? content.length + rule.length + 7500 : /잔액/.test(log.why) ? EMPTY : 0); if (n) log.left = await remain(env, n); }
    }
    log.by = 'free'; return write(env, content, rule, max, temperature);
  } };
};

// 화면 아래에 보일 남은 양(%)
export const leftNow = async (env) => json({ left: await remain(env) });

export async function chat(request, env) {
  if (!env.AI) return json({ ok: false, why: 'AI 연결 없음' });
  const site = request.headers.get('sec-fetch-site');
  if (site && site !== 'same-origin') return json({ ok: false }, 403);
  let b; try { const t = await request.text(); if (t.length > 6000) return json({ ok: false }, 413); b = JSON.parse(t); } catch { return json({ ok: false }, 400); }
  const q = clean(b?.q, 300); if (!q) return json({ ok: false }, 400);
  const has = (s) => typeof s === 'string' && (K.doc.has(s) || K.card.has(s) || K.gov.has(s));
  const w = writer(env, request, b.ai === 'free'); // 비교 시험 때는 무료 AI만 쓰게 할 수 있다
  const slide = has(b.slide) ? b.slide : null;
  const hist = (Array.isArray(b.hist) ? b.hist : []).slice(-5).map((x) => ({ q: clean(x?.q, 300), a: clean(x?.a, 300) }));
  // 1단계: 앞 대화를 보고 질문을 완성된 문장으로 바꾼다. 답은 여기서 만들지 않는다
  if (b.step === 'read') {
    try { const r = K.parseRead(await w.run(K.readPrompt(q, slide, hist), K.READ, 260, 0, 4000), q, hist); return json(r ? { ok: true, read: r, ...w.log } : { ok: false, why: '읽기 모양' }); } catch { return json({ ok: false, why: 'AI 한도 또는 연결 문제' }); }
  }
  // 2단계: 근거를 읽고 답한다
  let ids = (Array.isArray(b.ids) ? b.ids : []).filter(has).slice(0, 6);
  try {
    const v = await load(env, request.url);
    if (v) { const [e] = await embed(env, [hist.length && q.length < 14 ? hist.at(-1).q + ' ' + q : q]); ids = [...new Set([ids[0], ...nearest(v, e, 3).map((x) => x.s), ...ids.slice(1)].filter(Boolean))].slice(0, 6); }
  } catch {}
  if (!ids.length) return json({ ok: false, why: '근거 없음' });
  const ev = K.evText(ids, '');
  let extra = '';
  try {
    for (let n = 0; n < 2; n++) {
      const a = K.parse(await w.run(K.prompt(q, ev, slide, hist) + extra, K.RULE, 500, 0.2, 12000), ev);
      if (!a.bad) { delete a.card; return json({ ok: true, ans: a, ...w.log }); }
      extra = `\n\n앞의 답은 근거와 맞지 않는 부분(${a.bad})이 있어 쓸 수 없었다. 근거에 적힌 숫자만 그대로 써서 다시 답한다.`;
    }
  } catch { return json({ ok: false, why: 'AI 한도 또는 연결 문제' }); }
  return json({ ok: false, why: '숫자 검사에서 걸림' });
}
// 뜻 찾기 파일을 한 번 만든다. 화면에서 /api/vec?from=0 부터 불러 public/vec.json으로 저장한다.
export async function vectors(request, env) {
  if (!env.AI) return json({ ok: false });
  const from = Math.max(0, +new URL(request.url).searchParams.get('from') || 0), t = K.vecText().slice(from, from + 12);
  if (!t.length) return json([]);
  const e = await embed(env, t.map((x) => x.t));
  return json(t.map((x, i) => ({ s: x.s, v: e[i].map((n) => +n.toFixed(4)) })));
}
