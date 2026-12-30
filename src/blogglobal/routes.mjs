// Mantém as URLs públicas independentemente da organização das pastas.
export default {
  name: 'blogglobal',
  hooks: {
    'astro:config:setup': ({ injectRoute }) => {
      injectRoute({ pattern: '/blog', entrypoint: new URL('./blog/index.astro', import.meta.url), prerender: false });
      injectRoute({ pattern: '/blog/[slug]', entrypoint: new URL('./blog/[slug].astro', import.meta.url), prerender: false });
      injectRoute({ pattern: '/meublog', entrypoint: new URL('./meublog/index.astro', import.meta.url) });
    },
  },
};
