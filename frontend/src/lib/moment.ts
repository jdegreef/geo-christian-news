import type { CountryMoments } from '#lib/types.ts';

/** Sunday 4 January 1970, as a day number. */
const FIRST = 3;

/** The mission moment for a Sunday. The countries take a week each, with a new fact each time. */
export function momentOn(countries: CountryMoments[], sunday: number) {
	if (!countries.length) return undefined;
	const week = (sunday - FIRST) / 7;
	const country = countries[week % countries.length];
	const round = Math.floor(week / countries.length);
	return { country, moment: country.moments[round % country.moments.length] };
}
