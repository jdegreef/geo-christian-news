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

/** Today's weekday. The server guesses in UTC; the reader's own clock corrects it. */
export function localWeekday(guess: () => number) {
	let day = $state<number>();
	onMount(() => {
		day = new Date().getDay();
	});
	return {
		get current() {
			return day ?? guess();
		}
	};
}
