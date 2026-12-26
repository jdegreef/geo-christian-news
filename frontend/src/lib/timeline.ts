import type { Line, Milestone, Source } from '#lib/types.ts';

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

/** A year to sort a date such as "About 356", "1500s", "1791 to 1866" or "2nd century" by. */
export function yearOf(label: string): number {
	const century = label.match(/(\d+)(?:st|nd|rd|th) century/);
	if (century) return (Number(century[1]) - 1) * 100;
	return Number(label.match(/\d+/)?.[0] ?? 0);
}

/** Moments from the spread map and lines from countries' histories, oldest first. */
export const timelineOf = (milestones: Milestone[], history: Line[] = []): Moment[] =>
	[
		...milestones.map(({ year, when, place, text, sources }) => ({
			year,
			when,
			place,
			text,
			sources
		})),
		...history.map(({ label, text, source, country }) => ({
			year: yearOf(label),
			when: label,
			place: country?.name ?? '',
			slug: country?.slug,
			text,
			sources: [source]
		}))
	].sort((a, b) => a.year - b.year);
