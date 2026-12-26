import { weekdayOf } from '#lib/dates.svelte.ts';
import type { CountryPrayers } from '#lib/types.ts';

/** The country whose turn it is on this day, and its prayer. The countries take a day each. */
export function turnOn(countries: CountryPrayers[], day: number) {
	const country = countries.at(day % countries.length);
	const prayer = country?.prayers.find((p) => p.weekday === weekdayOf(day));
	return country && prayer ? { country, prayer } : undefined;
}
