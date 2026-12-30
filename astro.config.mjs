import { defineConfig } from 'astro/config';
import blogGlobal from './src/blogglobal/routes.mjs';
import vercel from '@astrojs/vercel';

export default defineConfig({
  adapter: vercel(),
  server: { host: '127.0.0.1', port: 4321 },
  integrations: [blogGlobal],
  vite: { server: { strictPort: true, proxy: { '/api': { target: 'http://127.0.0.1:8765', changeOrigin: false } } } },
});
