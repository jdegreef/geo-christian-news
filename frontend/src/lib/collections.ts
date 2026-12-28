import { m } from '#lib/paraglide/messages.js';
import type { ArticleCard, PlacedArticle } from '#lib/types.ts';

/** Kinds of article that also have a page of their own, where each is shown with a photo. */
export const COLLECTIONS: {
	kind: ArticleCard['kind'];
	path: string;
	title: () => string;
	intro: () => string;
	/** The link back from one article to the whole collection. */
	all: () => string;
	note?: () => string;
	/** Headings to sort a long list under. Each page goes under the first that fits. */
	groups?: { id: string; title: () => string; fits: (article: PlacedArticle) => boolean }[];
}[] = [
	{
		kind: 'city',
		path: '/cities',
		title: m.cities,
		intro: m.cities_intro,
		all: m.articles_all_cities
	},
	{
		kind: 'building',
		path: '/great-churches',
		title: m.buildings,
		intro: m.buildings_intro,
		all: m.articles_all_buildings
	},
	{
		kind: 'sunday',
		path: '/sundays',
		title: m.sundays,
		intro: m.sundays_intro,
		all: m.articles_all_sundays,
		note: m.sundays_note
	},
	{
		kind: 'society',
		path: '/mission-organizations',
		title: m.societies,
		intro: m.societies_intro,
		all: m.articles_all_societies,
		note: m.societies_note,
		groups: [
			{
				id: 'catholic',
				title: m.societies_catholic,
				fits: ({ tradition }) => tradition === 'catholic'
			},
			{
				id: 'independent',
				title: m.societies_independent,
				fits: ({ tradition }) => tradition === 'evangelical'
			},
			{ id: 'churches', title: m.societies_churches, fits: () => true }
		]
	}
];
