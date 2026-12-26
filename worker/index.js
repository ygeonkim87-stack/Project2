// 사이트 비밀번호 확인. 비밀번호 자체는 여기에 적지 않고, 되돌릴 수 없게 바꾼 값만 둔다.
// 비밀번호를 바꾸려면 Cloudflare의 project2 설정에서 SITE_PASSWORD(비밀 값)를 넣는다. 그러면 아래 값 대신 그것을 쓴다.
const HASH = '9ee0ccc4c5d4ba6cbb39267fff0a49045d2e033115b05c0d9ce4259a50b49643';
const NAME = '__Host-p2';
const AGE = 60 * 60 * 24 * 7; // 7일

const sha = async (s) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map((b) => b.toString(16).padStart(2, '0')).join('');
const same = (a, b) => { let d = a.length ^ b.length; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i % b.length); return d === 0; };
const valid = async (token, env) => {
  if (!/^[0-9a-f]{64}$/.test(token)) return false;
  const want = env.SITE_PASSWORD ? await sha(await sha('project2|' + env.SITE_PASSWORD)) : HASH;
  return same(await sha(token), want);
};
const HEAD = { 'cache-control': 'private, no-store', 'x-robots-tag': 'noindex', 'x-content-type-options': 'nosniff', 'referrer-policy': 'same-origin' };

const page = (wrong) => new Response(`<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>비밀번호 확인</title><style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;background:#e06022;color:#111;font-family:Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;padding:24px}
form{width:min(460px,100%)}h1{font-size:44px;line-height:1.15;letter-spacing:-.03em;margin:0 0 28px}label{display:block;font-size:18px;font-weight:700;margin-bottom:8px}
input,button{width:100%;height:56px;font:inherit;font-size:20px;border-radius:8px}input{border:3px solid #111;background:#fff;color:#111;padding:0 16px}button{margin-top:12px;border:0;background:#111;color:#fff;font-weight:700;cursor:pointer}
input:focus-visible,button:focus-visible{outline:4px solid #fff;outline-offset:2px}p{font-size:18px;font-weight:700;margin:14px 0 0}</style></head><body>
<form method="post"><h1>좋은 상사에게<br>맡겨둔 조직 문제</h1><label for="p">비밀번호</label><input id="p" name="password" type="password" autocomplete="current-password" required autofocus${wrong ? ' aria-describedby="e"' : ''}><button>들어가기</button>${wrong ? '<p id="e" role="alert">비밀번호가 맞지 않아요. 다시 입력해 주세요.</p>' : ''}</form></body></html>`,
  { status: 401, headers: { ...HEAD, 'content-type': 'text/html; charset=utf-8', 'content-security-policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'" } });

export default {
  async fetch(request, env) {
    const cookie = (request.headers.get('cookie') || '').split(/;\s*/).find((c) => c.startsWith(NAME + '='));
    if (cookie && await valid(cookie.slice(NAME.length + 1), env)) {
      if (request.method === 'POST') return new Response(null, { status: 303, headers: { ...HEAD, location: '/' } });
      const r = await env.ASSETS.fetch(request);
      const out = new Response(r.body, r);
      for (const k in HEAD) out.headers.set(k, HEAD[k]);
      return out;
    }
    if (request.method !== 'POST') return page(false);
    let typed = '';
    try { typed = String((await request.formData()).get('password') || '').trim().slice(0, 200); } catch {}
    const token = await sha('project2|' + typed);
    if (!typed || !(await valid(token, env))) return page(true);
    return new Response(null, { status: 303, headers: { ...HEAD, location: '/', 'set-cookie': `${NAME}=${token}; Path=/; Max-Age=${AGE}; HttpOnly; Secure; SameSite=Lax` } });
  },
};
