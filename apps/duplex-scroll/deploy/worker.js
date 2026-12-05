// Cloudflare Worker à frente dos ficheiros da visita: nada é servido sem nome e palavra-passe
// (HTTP Basic). SITE_USER e SITE_PASSWORD são segredos do Worker; sem eles, tudo fica fechado.
export default {
  async fetch(request, env) {
    const expected = env.SITE_USER && env.SITE_PASSWORD ? 'Basic ' + btoa(`${env.SITE_USER}:${env.SITE_PASSWORD}`) : null;
    if (!expected || request.headers.get('Authorization') !== expected) {
      return new Response('Acesso reservado.', {
        status: 401,
        headers: { 'WWW-Authenticate': 'Basic realm="Casa Palma", charset="UTF-8"', 'X-Robots-Tag': 'noindex, nofollow' },
      });
    }
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    out.headers.set('X-Robots-Tag', 'noindex, nofollow');
    return out;
  },
};
