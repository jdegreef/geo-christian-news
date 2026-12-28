import type { HistoryLine, Milestone, Source } from '#lib/types.ts';

export interface Moment {
	year: number;
	/** The date as readers see it, which can be vaguer than `year`. */
	when: string;
	place: string;
	/** The country's page, if it has one. */
	slug?: string;
	text: string;
	sources: Source[];
}

/** Moments from the spread map and lines from countries' histories, oldest first. */
export const timelineOf = (milestones: Milestone[], history: HistoryLine[] = []): Moment[] =>
	[
		...milestones.map(({ year, when, place, text, sources }) => ({
			year,
			when,
			place,
			text,
			sources
		})),
		...history.map(({ year, label, text, source, country }) => ({
			year,
			when: label,
			place: country?.name ?? '',
			slug: country?.slug,
			text,
			sources: [source]
		}))
	].sort((a, b) => a.year - b.year);
