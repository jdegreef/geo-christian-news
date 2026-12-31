import { percent } from '#lib/numbers.ts';
import { m } from '#lib/paraglide/messages.js';
import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
import type { CountryCard, Figure, Place } from '#lib/types.ts';

export type Kind =
	| 'country'
	| 'guide'
	| 'worship'
	| 'essay'
	| 'lesson'
	| 'article'
	| 'topic'
	| 'story'
	| 'fact'
	| 'history'
	| 'prayer';

/** A piece of text; `mark` says it matched the search. */
export interface Run {
	text: string;
	mark: boolean;
}

export interface Hit {
	type: Kind;
	/** Null for a guide, an article, a lesson, a custom, a region or a topic, which are about no single country. */
	country: Place | null;
	/** A page under the country's own, or '' for its own. For a story, or with no country, the whole address. */
	page: string;
	anchor: string;
	title: Run[];
	text: Run[];
	date: string | null;
	publisher: string;
}

export interface Found {
	query: string;
	/** What was searched instead, when a word was misspelt. */
	corrected: string;
	/** True when nothing had every word and these are the closest. */
	partial: boolean;
	/** Countries the search names in full, with their figures. */
	named: CountryCard[];
	counts: Record<Kind, number>;
	hits: Hit[];
}

export const kinds: { type: Kind; label: () => string }[] = [
	{ type: 'country', label: m.search_country },
	{ type: 'guide', label: m.search_guide },
	{ type: 'lesson', label: m.search_lesson },
	{ type: 'article', label: m.search_article },
	{ type: 'worship', label: m.search_worship },
	{ type: 'essay', label: m.search_essay },
	{ type: 'topic', label: m.search_topic },
	{ type: 'story', label: m.search_story },
	{ type: 'fact', label: m.search_fact },
	{ type: 'history', label: m.search_history },
	{ type: 'prayer', label: m.search_prayer }
];

/** Text as we compare it: without accents or capitals. */
export const plain = (text: string) =>
	text
		.normalize('NFD')
		.replace(/\p{Diacritic}/gu, '')
		.toLowerCase();

export const total = (found: Found) =>
	found.named.length + Object.values(found.counts).reduce((sum, n) => sum + n, 0);

export const countryHref = (slug: string, anchor = '', page = '') =>
	localizeHref(`/countries/${slug}${page && `/${page}`}`) + (anchor && `#${anchor}`);

/** A story is read on its own page, everything else about a country on the country's. */
export const hitHref = (hit: Hit) =>
	hit.country && hit.type !== 'story'
		? countryHref(hit.country.slug, hit.anchor, hit.page)
		: localizeHref(`/${hit.page}`) + (hit.anchor && `#${hit.anchor}`);

export function searchHref(q: string, type?: Kind, limit?: number) {
	const params = new URLSearchParams({ q });
	if (type) params.set('type', type);
	if (limit) params.set('limit', String(limit));
	return `${localizeHref('/search')}?${params}`;
}

/** The figures that answer "how is the church there?", in reading order. */
export function keyFigures(figures: Figure[]) {
	const compact = new Intl.NumberFormat(getLocale(), { notation: 'compact' });
	const line = (f: Figure) => {
		const year = String(f.year);
		switch (f.measure) {
			case 'christians':
				return { order: 0, value: compact.format(f.value), label: m.christians({ year }) };
			case 'weekly_churchgoers':
				return { order: 1, value: percent(f.value), label: m.weekly_churchgoers({ year }) };
			case 'christian_share':
				return f.projection
					? { order: 3, value: percent(f.value), label: m.projected_share({ year }) }
					: { order: 2, value: percent(f.value), label: m.christian_share({ year }) };
			case 'pressure':
				return { order: 4, value: String(f.value), label: m.pressure_score({ year }) };
		}
	};
	// Only the newest of each: earlier years are on the country page. Sources that
	// disagree about the same year all stay.
	const newest = (f: Figure) =>
		!figures.some(
			(g) => g.measure === f.measure && g.projection === f.projection && g.year > f.year
		);
	return figures
		.filter(newest)
		.flatMap((f) => {
			const shown = line(f);
			return shown ? { ...shown, source: f.source } : [];
		})
		.sort((a, b) => a.order - b.order);
}

/** Recent searches stay on this device; they are never sent anywhere. */
const RECENT = 'recent-searches';

export function recentSearches(): string[] {
	try {
		const saved = JSON.parse(localStorage.getItem(RECENT) ?? '[]');
		return Array.isArray(saved) ? saved.filter((q) => typeof q === 'string') : [];
	} catch {
		return [];
	}
}

export function rememberSearch(q: string) {
	const query = q.trim();
	if (query.length < 2) return;
	const others = recentSearches().filter((r) => r.toLowerCase() !== query.toLowerCase());
	save([query, ...others].slice(0, 6));
}

export const forgetSearches = () => save([]);

function save(list: string[]) {
	try {
		localStorage.setItem(RECENT, JSON.stringify(list));
	} catch {
		// Storage is full or switched off: searching works without it.
	}
}
