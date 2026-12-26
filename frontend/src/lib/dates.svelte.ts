import { onMount } from 'svelte';
import { getLocale } from '#lib/paraglide/runtime.js';

/** The weekday's name; 0 is Sunday. (4 January 1970 was a Sunday.) */
export const dayName = (day: number) =>
	new Intl.DateTimeFormat(getLocale(), { weekday: 'long', timeZone: 'UTC' }).format(
		Date.UTC(1970, 0, 4 + day)
	);

export const shortDate = (iso: string) =>
	new Intl.DateTimeFormat(getLocale(), { dateStyle: 'medium', timeZone: 'UTC' }).format(
		new Date(iso)
	);

/** Days are counted from 1 January 1970, so a day has the same number everywhere. */
const DAY = 24 * 60 * 60 * 1000;
export const utcDay = () => Math.floor(Date.now() / DAY);
export const weekdayOf = (day: number) => (day + 4) % 7;

/** Today, as a day number. The server guesses in UTC; the reader's own clock corrects it. */
export function localDay(guess: () => number) {
	let day = $state<number>();
	onMount(() => {
		const now = new Date();
		day = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / DAY;
	});
	return {
		get current() {
			return day ?? guess();
		},
		get weekday() {
			return weekdayOf(this.current);
		}
	};
}
