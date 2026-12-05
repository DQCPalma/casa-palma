// Cloudflare Worker à frente dos ficheiros da visita. Acesso livre, sem nome nem palavra-passe
// (decisão do utilizador, 05-12-2026). Mantém-se noindex para os motores de busca não indexarem.
export default {
  async fetch(request, env) {
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    out.headers.set('X-Robots-Tag', 'noindex, nofollow');
    return out;
  },
};
