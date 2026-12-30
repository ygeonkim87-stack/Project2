// Claude Haiku 5.5 연결과 하루 사용 제한. 열쇠는 여기에 적지 않고 Cloudflare 설정의 비밀 값 ANTHROPIC_API_KEY에만 넣는다.
export const CLAUDE = 'claude-haiku-5-5';
export const DAY = 600; // 하루에 Claude를 부르는 횟수. 질문 하나에 보통 1~2번 부른다
export const MINUTE = 20; // 한 곳에서 1분에 부를 수 있는 횟수

// 횟수를 세는 곳. 날짜와 횟수만 저장하고, 접속 주소는 저장하지 않고 1분 동안만 기억한다.
export class Counter {
  constructor(state) { this.state = state; this.seen = new Map(); }
  async fetch(request) {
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
export const ask = async (env, system, content, ms) => {
  const r = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST', signal: AbortSignal.timeout(ms),
    headers: { 'content-type': 'application/json', 'x-api-key': String(env.ANTHROPIC_API_KEY).trim(), 'anthropic-version': '2023-06-01' },
    // 빨리 답하도록 생각은 짧게 한다. 생각한 글도 max_tokens에 들어가므로 넉넉히 둔다
    body: JSON.stringify({ model: CLAUDE, max_tokens: 2500, system, output_config: { effort: 'low' }, messages: [{ role: 'user', content }] }),
  });
  if (!r.ok) { const e = await r.json().catch(() => ({})); throw new Error('claude ' + r.status + (/credit balance/i.test(e?.error?.message || '') ? ' 잔액 부족' : ' ' + String(e?.error?.type || '').replace(/[^a-z_]/g, ''))); }
  const j = await r.json();
  if (j.stop_reason !== 'end_turn') throw new Error('claude ' + j.stop_reason);
  return { text: j.content.filter((b) => b.type === 'text').map((b) => b.text).join(''), use: [j.usage?.input_tokens || 0, j.usage?.output_tokens || 0] };
};
