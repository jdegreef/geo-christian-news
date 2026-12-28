import { page } from '$app/state';
import { locales, type Locale } from '#lib/paraglide/runtime.js';

/** Each language by its own name, as the menu shows it. */
export const LANGUAGE_NAMES: Record<Locale, string> = { en: 'English', fr: 'Français' };

/** Sections with nothing in them yet, by language. No menu or page there links to them. */
const NOT_YET: Partial<Record<Locale, string[]>> = {
	fr: ['/guides', '/articles', '/children', '/spread', '/pray/calendar']
};

export const hasSection = (path: string, locale: Locale) =>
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
