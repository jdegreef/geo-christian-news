import { api } from '#lib/server/api.ts';
import type { Figure, Source } from '#lib/types.ts';

export interface Answered {
	question: string;
	/** What was read instead, when a word was misspelt. */
	corrected: string;
	figures: (Figure & { country: string })[];
	answers: {
		text: string;
		/** The page it is on, and where. */
		title: string;
		path: string;
		/** None for the opening lines of a page, which gives its sources below them. */
		sources: Omit<Source, 'key'>[];
		/** The day of a news story. */
		date: string | null;
	}[];
}

export const load = async ({ fetch, url }) => ({
	found: await api<Answered>(fetch, 'ask/', { q: url.searchParams.get('q') ?? '' })
});
