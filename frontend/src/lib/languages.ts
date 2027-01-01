import { SHOW_UNCHECKED_LANGUAGES } from '$app/env/public';
import { page } from '$app/state';
import { locales, type Locale } from '#lib/paraglide/runtime.js';
import { COLLECTIONS } from '#lib/collections.ts';
import { LISTED_LANGUAGES } from '#lib/site.ts';

/** Each language by its own name, as the menu shows it. */
export const LANGUAGE_NAMES: Record<Locale, string> = {
	en: 'English',
	fr: 'Français',
	es: 'Español',
	pt: 'Português'
};

/** The languages readers can open. One nobody has checked waits until the owner shows it. */
export const SHOWN_LANGUAGES: readonly Locale[] = SHOW_UNCHECKED_LANGUAGES
	? locales
	: LISTED_LANGUAGES;

/** Sections written only in English so far. */
const ONLY_ENGLISH = [
	'/guides',
	'/articles',
	'/[collection=collection]',
	...COLLECTIONS.map((c) => c.path),
	'/family-tree',
	'/glossary',
	'/children',
	'/learn',
	'/worship',
	'/photo-essays',
	'/spread',
	'/pray/calendar',
	'/news',
	'/on-this-day',
	'/church-calendar',
	'/follow',
	'/ask',
	'/data',
	'/hundred',
	'/then-and-now',
	'/bible-translation',
	'/freedom',
	'/missionaries',
	'/charts',
	'/downloads',
	'/chart-builder',
	'/facts/library',
	'/infographics',
	'/persecution'
];
/** Sections with nothing in them yet, by language. No menu or page there links to them. */
const NOT_YET: Partial<Record<Locale, string[]>> = {
	fr: ONLY_ENGLISH,
	es: ONLY_ENGLISH,
	pt: ONLY_ENGLISH
};

/** How we choose the news is about the whole site, so it is there even before the news is. */
export const hasSection = (path: string, locale: Locale) =>
	path === '/news/how-we-check' ||
	!NOT_YET[locale]?.some((missing) => path === missing || path.startsWith(`${missing}/`));

/** The languages the page being read exists in. A page about one thing says so itself. */
export function languagesOfPage(): Locale[] {
	const { data, route } = page;
	const id = route.id;
	if (!id) return [];
	return locales.filter((locale) =>
		data.languages ? locale in data.languages : hasSection(id, locale)
	);
}
