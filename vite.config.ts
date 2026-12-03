import { defineConfig, type PluginOption } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';
import fs from 'fs';

function localTokenApi(): PluginOption {
  return {
    name: 'local-livekit-token',
    apply: 'serve',
    configureServer(server) {
      // Load .env.local if present
      try {
        const envPath = path.resolve(__dirname, '.env.local');
        if (fs.existsSync(envPath)) {
          const txt = fs.readFileSync(envPath, 'utf8');
          for (const line of txt.split('\n')) {
            const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/);
            if (m && process.env[m[1]] === undefined) {
              let val = m[2].replace(/^["']|["']$/g, '');
              if (val.startsWith('op://')) {
                try {
                  const { execSync } = require('child_process');
                  val = execSync(`op read "${val}"`, { encoding: 'utf8', stdio: ['pipe', 'pipe', 'ignore'] }).trim();
                } catch (opErr) {
                  console.warn(`Could not resolve 1Password reference for ${m[1]}`);
                }
              }
              process.env[m[1]] = val;
            }
          }
        }
      } catch (err) {
        console.warn('Could not read .env.local:', err);
      }

      server.middlewares.use(async (req, res, next) => {
        const isToken = req.url.startsWith('/api/token') || req.url.startsWith('/api/livekit-token');
        const isWebhook = req.url.startsWith('/api/livekit-webhook');
        if (!isToken && !isWebhook) {
          return next();
        }
        if (req.method === 'OPTIONS') {
          res.statusCode = 204;
          res.setHeader('Access-Control-Allow-Origin', '*');
          res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
          res.setHeader('Access-Control-Allow-Headers', 'Authorization, Content-Type');
          return res.end();
        }
        if (req.method !== 'POST') {
          res.statusCode = 405;
          return res.end('Method not allowed');
        }
        try {
          const chunks: Buffer[] = [];
          for await (const c of req) chunks.push(c as Buffer);
          const rawBuffer = Buffer.concat(chunks);
          const rawBody = rawBuffer.toString('utf-8') || '{}';
          const modulePath = isWebhook ? '/api/livekit-webhook.ts' : '/api/token.ts';
          const mod = await server.ssrLoadModule(modulePath);
          let parsedBody = {};
          try { parsedBody = JSON.parse(rawBody); } catch { /* ignore */ }
          const mockReq: any = {
            method: 'POST',
            headers: req.headers,
            body: isWebhook ? rawBody : parsedBody,
          };
          const mockRes: any = {
            statusCode: 200,
            setHeader(k: string, v: string) { res.setHeader(k, v); },
            status(code: number) { this.statusCode = code; res.statusCode = code; return this; },
            json(data: any) { res.setHeader('content-type', 'application/json'); res.end(JSON.stringify(data)); },
            end(data?: any) { res.end(data); }
          };
          await mod.default(mockReq, mockRes);
        } catch (e) {
          console.error('[localTokenApi] Error:', e);
          res.statusCode = 500;
          res.end(JSON.stringify({ error: String((e as Error)?.message ?? e) }));
        }
      });
    },
  };
}

function getHtmlEntries(dir: string, baseDir = dir): Record<string, string> {
  const entries: Record<string, string> = {};
  try {
    const items = fs.readdirSync(dir, { withFileTypes: true });
    for (const item of items) {
      if (item.name === 'node_modules' || item.name === 'dist' || item.name === '.git' || item.name === '.vercel') continue;
      const fullPath = path.join(dir, item.name);
      if (item.isDirectory()) {
        Object.assign(entries, getHtmlEntries(fullPath, baseDir));
      } else if (item.isFile() && item.name.endsWith('.html')) {
        const relPath = path.relative(baseDir, fullPath).replace(/\\/g, '/');
        const name = relPath === 'index.html' ? 'main' : relPath.replace(/\.html$/, '').replace(/\//g, '_');
        entries[name] = fullPath;
      }
    }
  } catch (e) {
    console.warn('Error reading HTML entries:', e);
  }
  return entries;
}

const SITE_ORIGIN = 'https://www.solreception.com';

// Writes sitemap.xml and robots.txt into dist on every build, so new pages
// are listed without anyone editing a file by hand.
function sitemapAndRobots(): PluginOption {
  return {
    name: 'sitemap-and-robots',
    apply: 'build',
    generateBundle() {
      const root = __dirname;
      const skip = (rel: string) =>
        rel.split('/').some((seg) => seg.startsWith('.') || seg.startsWith('_')) ||
        rel.startsWith('docs/') ||
        rel.startsWith('SolReception-Logo-Pack');
      const urls = new Set<string>();
      for (const file of Object.values(getHtmlEntries(root))) {
        const rel = path.relative(root, file).replace(/\\/g, '/');
        if (skip(rel)) continue;
        const html = fs.readFileSync(file, 'utf8');
        if (/<meta[^>]+name=["']robots["'][^>]+noindex/i.test(html)) continue;
        const canonical = html.match(/<link[^>]+rel=["']canonical["'][^>]+href=["']([^"']+)["']/i)?.[1];
        const loc = canonical ?? `${SITE_ORIGIN}/${rel.replace(/(^|\/)index\.html$/, '$1')}`;
        if (loc.startsWith(SITE_ORIGIN)) urls.add(loc);
      }
      const sorted = [...urls].sort();
      const sitemap =
        '<?xml version="1.0" encoding="UTF-8"?>\n' +
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        sorted.map((u) => `  <url><loc>${u}</loc></url>`).join('\n') +
        '\n</urlset>\n';
      const robots = `User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: ${SITE_ORIGIN}/sitemap.xml\n`;
      this.emitFile({ type: 'asset', fileName: 'sitemap.xml', source: sitemap });
      this.emitFile({ type: 'asset', fileName: 'robots.txt', source: robots });
    },
  };
}

export default defineConfig({
  plugins: [react(), localTokenApi(), sitemapAndRobots()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  build: {
    outDir: 'dist',
    rollupOptions: {
      input: getHtmlEntries(__dirname),
    },
  },
});
