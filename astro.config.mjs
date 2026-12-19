// @ts-check
import { defineConfig } from 'astro/config';

// Served by GitHub Pages at https://yugandhar-pngl.github.io/thursday-jam/
export default defineConfig({
  site: 'https://yugandhar-pngl.github.io',
  base: '/thursday-jam',
  trailingSlash: 'ignore',
  build: { format: 'directory' },
});
