export type Preset = 'label' | 'body' | 'lead' | 'subtitle' | 'quote' | 'title';
export interface BlogBlock { text: string; format: Preset; size: Preset }
export interface BlogDocument {
  eyebrow: string; caption: string; navigation: string[]; tags: string[];
  image: string; cards: { text: string; image: string }[]; blocks: BlogBlock[];
}
export interface BlogArticle {
  id: string; slug: string; title: string; summary: string;
  document: BlogDocument; status: 'draft' | 'published'; version: number;
}
export interface PreviousArticle { id: string; slug: string; title: string; image: string }
export const fontSizes: Record<Preset, string> = {
  label: '12px', body: 'clamp(17px, 1.3vw, 20px)', lead: 'clamp(20px, 1.8vw, 26px)',
  subtitle: 'clamp(23px, 2vw, 30px)', quote: 'clamp(24px, 2.2vw, 34px)', title: 'clamp(32px, 3.5vw, 52px)',
};

export async function blogRequest<T>(path: string, options: RequestInit = {}, origin = ''): Promise<T> {
  const response = await fetch(origin + path, { credentials: 'same-origin', ...options,
    headers: { ...(typeof options.body === 'string' ? { 'Content-Type': 'application/json' } : {}), ...options.headers },
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const message = typeof data?.detail === 'string' ? data.detail : 'Não foi possível concluir. Verifique os campos e tente novamente.';
    throw Object.assign(new Error(message), { status: response.status });
  }
  return data as T;
}

export const getPublishedArticles = (origin: string) => blogRequest<(Pick<BlogArticle, 'id' | 'slug' | 'title' | 'summary'> & { image: string })[]>('/api/blog/artigos', {}, origin);
export const getPublishedArticle = (slug: string, origin: string) => blogRequest<BlogArticle>('/api/blog/artigos/' + encodeURIComponent(slug), {}, origin);
export async function getLatestPublishedArticle(origin: string) {
  const [latest] = await blogRequest<{ slug: string }[]>('/api/blog/artigos?limit=1', {}, origin);
  return latest ? getPublishedArticle(latest.slug, origin) : undefined;
}
export const getPreviousArticles = (articleId = '', origin = '') => blogRequest<PreviousArticle[]>('/api/blog/anteriores' + (articleId ? '?before=' + encodeURIComponent(articleId) : ''), {}, origin);

// Miniaturas derivam das notícias publicadas, nunca de uploads independentes.
export function renderPreviousArticles(root: HTMLElement, articles: PreviousArticle[]) {
  const track = root.querySelector<HTMLElement>('.gallery-track')!;
  track.replaceChildren();
  articles.forEach(article => {
    const card = document.createElement('a'); card.className = 'card';
    card.href = '/blog/' + encodeURIComponent(article.slug);
    if (article.image) {
      const image = document.createElement('img'); image.className = 'uploaded-image';
      image.src = article.image; image.alt = ''; image.loading = 'lazy'; card.append(image);
    }
    const title = document.createElement('span'); title.className = 'card-name'; title.textContent = article.title;
    card.append(title); track.append(card);
  });
  root.querySelector<HTMLElement>('.gallery-empty')!.hidden = articles.length > 0;
  root.querySelector<HTMLElement>('.gallery-controls')!.hidden = articles.length === 0;
  track.scrollLeft = 0;
  track.dispatchEvent(new Event('blog:gallery-updated'));
}

export function setupArticleGallery(root: HTMLElement) {
  const controller = new AbortController(); const options = { signal: controller.signal };
  const track = root.querySelector<HTMLElement>('.gallery-track')!;
  const buttons = [...root.querySelectorAll<HTMLButtonElement>('[data-gallery]')];
  const update = () => buttons.forEach(button => {
    const end = track.scrollWidth - track.clientWidth;
    button.disabled = Number(button.dataset.gallery) < 0 ? track.scrollLeft <= 1 : track.scrollLeft >= end - 1;
  });
  buttons.forEach(button => button.addEventListener('click', () => {
    const card = track.querySelector('.card'); if (!card) return;
    const width = card.getBoundingClientRect().width + (parseFloat(getComputedStyle(track).columnGap) || 18);
    track.scrollBy({ left: width * Number(button.dataset.gallery), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
  }, options));
  track.addEventListener('scroll', update, { passive: true, ...options });
  track.addEventListener('blog:gallery-updated', update, options);
  const resize = new ResizeObserver(update); resize.observe(track); update();
  return () => { controller.abort(); resize.disconnect(); };
}
