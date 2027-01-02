// Claude Haiku 5.5 연결과 하루 사용 제한. 열쇠는 여기에 적지 않고 Cloudflare 설정의 비밀 값 ANTHROPIC_API_KEY에만 넣는다.
export const CLAUDE = 'claude-haiku-5-5';
export const DAY = 600; // 하루에 Claude를 부르는 횟수. 질문 하나에 보통 1~2번 부른다
// 남은 양(%)을 어림하는 기준. 충전하면 id를 그날 날짜로 바꾸고 pct를 그때 남은 %로 고친다
export const START = { id: '2026-12-30', pct: 99, one: 500000 }; // one: 1%에 해당하는 글 조각 수(답은 5배로 센다)
const left = (n) => Math.max(0, Math.min(100, Math.round(START.pct - n / START.one)));
export const MINUTE = 20; // 한 곳에서 1분에 부를 수 있는 횟수

// 횟수를 세는 곳. 날짜와 횟수만 저장하고, 접속 주소는 저장하지 않고 1분 동안만 기억한다.
export class Counter {
  constructor(state) { this.state = state; this.seen = new Map(); }
  async fetch(request) {
    const path = new URL(request.url).pathname, key = 'use:' + START.id;
    if (path === '/left' || path === '/use') {
      let n = (await this.state.storage.get(key)) || 0;
      if (path === '/use') { n += Math.max(0, +(await request.text()) || 0); await this.state.storage.put(key, n); }
      return new Response(String(left(n)));
    }
    const who = await request.text(), now = Date.now(), day = new Date(now + 9 * 36e5).toISOString().slice(0, 10), m = Math.floor(now / 6e4);
    for (const [k, v] of this.seen) if (v.m !== m) this.seen.delete(k);
    const s = this.seen.get(who) || { m, n: 0 };
    if (s.n >= MINUTE) return new Response('no');
    const c = (await this.state.storage.get('day')) || {}, n = c.day === day ? c.n : 0;
    if (n >= DAY) return new Response('no');
    s.n++; this.seen.set(who, s);
    await this.state.storage.put('day', { day, n: n + 1 });
    return new Response('ok');
  }
}
// 열쇠가 없거나, 횟수를 셀 수 없거나, 한도를 넘으면 쓰지 않는다. 쓸 수 있으면 빈 글, 아니면 이유를 준다(열쇠 값은 절대 내보내지 않는다)
export const blocked = async (env, who) => {
  if (!env.ANTHROPIC_API_KEY) return '열쇠 없음'; if (!env.COUNTER) return '횟수 세는 곳 없음';
  try { return (await (await env.COUNTER.get(env.COUNTER.idFromName('all')).fetch('https://counter/', { method: 'POST', body: String(who || '-') })).text()) === 'ok' ? '' : '사용 한도'; } catch { return '횟수 세기 오류'; }
};
// 쓴 만큼 더하거나(n) 남은 양만 읽는다. 셀 수 없으면 null
export const remain = async (env, n) => {
  if (!env.ANTHROPIC_API_KEY || !env.COUNTER) return null;
  try { const c = env.COUNTER.get(env.COUNTER.idFromName('all')), v = +(await (await (n ? c.fetch('https://counter/use', { method: 'POST', body: String(n) }) : c.fetch('https://counter/left'))).text()); return Number.isFinite(v) ? v : null; } catch { return null; }
};
export const EMPTY = 1e12; // 잔액이 없다는 답이 오면 0%로 만든다
// schema를 주면 답의 모양과 고를 수 있는 낱말을 정해 놓고 받는다
export const ask = async (env, system, content, ms, schema) => {
  const r = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST', signal: AbortSignal.timeout(ms),
    headers: { 'content-type': 'application/json', 'x-api-key': String(env.ANTHROPIC_API_KEY).trim(), 'anthropic-version': '2023-06-01' },
    // 빨리 답하도록 생각은 짧게 한다. 생각한 글도 max_tokens에 들어가므로 넉넉히 둔다
    body: JSON.stringify({ model: CLAUDE, max_tokens: 2500, system, output_config: { effort: 'low', ...(schema && { format: { type: 'json_schema', schema } }) }, messages: [{ role: 'user', content }] }),
  });
  if (!r.ok) { const e = await r.json().catch(() => ({})); throw new Error('claude ' + r.status + (/credit balance/i.test(e?.error?.message || '') ? ' 잔액 부족' : ' ' + String(e?.error?.type || '').replace(/[^a-z_]/g, ''))); }
  const j = await r.json();
  const cost = (j.usage?.input_tokens || 0) + 5 * (j.usage?.output_tokens || 0);
  if (j.stop_reason !== 'end_turn') throw Object.assign(new Error('claude ' + j.stop_reason), { cost });
  return { text: j.content.filter((b) => b.type === 'text').map((b) => b.text).join(''), cost, use: [j.usage?.input_tokens || 0, j.usage?.output_tokens || 0] };
};
