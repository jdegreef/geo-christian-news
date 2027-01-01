import { isoDay, utcDay } from '#lib/dates.svelte.ts';
import { hasSection } from '#lib/languages.ts';
import { m } from '#lib/paraglide/messages.js';
import { getLocale } from '#lib/paraglide/runtime.js';
import { api } from '#lib/server/api.ts';
import type {
	Anniversary,
	ArticleCard,
	CountryCard,
	DayPrayer,
	GuideCard,
	Learn,
	PageCard,
	PersecutionHub,
	Photo,
	Story,
	TopicCard
} from '#lib/types.ts';

/** How many countries the page shows. The map above them opens all the rest. */
const SHOWN = 6;
/** How many cards fill one row. */
const ROW = 4;
/** The worship pages the page shows. */
const WORSHIP = ['christmas-and-easter', 'lords-prayer'];

export const load = async ({ fetch }) => {
	const day = utcDay();
	const [
		countries,
		news,
		prayers,
		photos,
		guides,
		topics,
		events,
		worship,
		sundays,
		buildings,
		essays,
		learn,
		persecution
	] = await Promise.all([
		api<CountryCard[]>(fetch, 'countries/'),
		api<Story[]>(fetch, 'news/'),
		// Yesterday, today and tomorrow: the reader's day may not be the server's.
		api<DayPrayer[]>(fetch, 'prayers/days/', { from: String(day - 1), count: '3' }),
		api<Photo[]>(fetch, 'home-photos/'),
		api<GuideCard[]>(fetch, 'guides/'),
		api<TopicCard[]>(fetch, 'topics/'),
		api<Anniversary[]>(fetch, 'on-this-day/', { from: isoDay(day - 1), days: '3' }),
		api<PageCard[]>(fetch, 'worship/'),
		api<ArticleCard[]>(fetch, 'articles/', { kind: 'sunday' }),
		api<ArticleCard[]>(fetch, 'articles/', { kind: 'building' }),
		api<PageCard[]>(fetch, 'photo-essays/'),
		api<Learn>(fetch, 'learn/'),
		hasSection('/persecution', getLocale()) ? api<PersecutionHub>(fetch, 'persecution/') : undefined
	]);
	// A different photo opens the page each day.
	const first = day % photos.length || 0;
	// So do different countries, and every country has its turn within a few days.
	const from = (day * SHOWN) % countries.length || 0;
	/** The next few of a list, moving on by one each week. */
	const thisWeek = <T>(all: T[], n = 1) => {
		const from = Math.floor(day / 7) % all.length || 0;
		return [...all.slice(from), ...all.slice(0, from)].slice(0, n);
	};
	return {
		persecution: persecution && {
			photo: persecution.photo,
			minute: m.persecution_intro()
		},
		photos: [...photos.slice(first), ...photos.slice(0, first)],
		countries,
		shown: [...countries.slice(from), ...countries.slice(0, from)].slice(0, SHOWN),
		news: news.slice(0, 3),
		start: guides.find((g) => g.kind === 'start'),
		questions: guides.filter((g) => g.kind === 'question').slice(0, 4),
		stories: guides.filter((g) => g.kind === 'stories').slice(0, ROW),
		worship: [
			...worship
				.filter((w) => WORSHIP.includes(w.key))
				.map((w) => ({ ...w, key: `worship/${w.key}` })),
			...[...thisWeek(sundays), ...thisWeek(buildings)].map((a) => ({
				...a,
				key: `articles/${a.key}`
			}))
		],
		essays: thisWeek(essays, ROW),
		courses: thisWeek(
			learn.courses.filter(({ kind }) => kind === 'course'),
			ROW
		),
		prayers,
		events,
		topics: topics.map(({ slug, name }) => ({ slug, name })),
		day
	};
};
