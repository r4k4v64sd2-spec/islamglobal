// Only for the isolated Pages preview. Never install at the production root.
import { onRequest as authenticate } from '../_middleware.mjs';

export function onRequest(context) {
  const secret = context.env?.PREVIEW_PASSWORD;
  if (typeof secret !== 'string' || !/^[!-~]{32,256}$/.test(secret)) {
    return new Response(null, {status: 503, headers: {
      'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow'
    }});
  }
  return authenticate({
    request: context.request, env: context.env,
    next: () => {
      const clean = new Request(context.request);
      clean.headers.delete('Authorization');
      return context.next(clean);
    }
  });
}
