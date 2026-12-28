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

const dayFormat = (options: Intl.DateTimeFormatOptions) => (day: number) =>
	new Intl.DateTimeFormat(getLocale(), { ...options, timeZone: 'UTC' }).format(day * DAY);
/** From a day number: "Friday, March 5", "Mar 5" and "March 2027". */
export const longDay = dayFormat({ weekday: 'long', month: 'long', day: 'numeric' });
export const dayAndMonth = dayFormat({ month: 'short', day: 'numeric' });
export const monthName = dayFormat({ month: 'long', year: 'numeric' });

export const calendarDay = dayFormat({ month: 'long', day: 'numeric' });
/** The month's name alone; 1 is January. */
export const monthOf = (month: number) =>
	new Intl.DateTimeFormat(getLocale(), { month: 'long', timeZone: 'UTC' }).format(
		Date.UTC(1970, month - 1, 1)
	);
/** Two dates as a reader would write them: "December 21 – 27, 2026", or one date alone. */
export const dateRange = (from: string, to: string) =>
	new Intl.DateTimeFormat(getLocale(), { dateStyle: 'long', timeZone: 'UTC' }).formatRange(
		new Date(from),
		new Date(to)
	);

/** Days are counted from 1 January 1970, so a day has the same number everywhere. */
const DAY = 24 * 60 * 60 * 1000;
export const utcDay = () => Math.floor(Date.now() / DAY);
/** A day number as an address writes it, 2027-03-05, and back. */
export const isoDay = (day: number) => new Date(day * DAY).toISOString().slice(0, 10);
export function parseDay(iso: string | null) {
	if (!iso || !/^20\d\d-\d\d-\d\d$/.test(iso)) return undefined;
	const day = Date.parse(`${iso}T00:00:00Z`) / DAY;
	return Number.isInteger(day) && isoDay(day) === iso ? day : undefined;
}
export const weekdayOf = (day: number) => (day + 4) % 7;

/** The day number of a date such as 2027-01-03, or nothing if it isn't one. */
export function dayOf(iso: string | null) {
	const time = iso && /^\d{4}-\d\d-\d\d$/.test(iso) ? Date.parse(iso) : NaN;
	return time > 0 ? time / DAY : undefined;
}
export const isoOf = (day: number) => new Date(day * DAY).toISOString().slice(0, 10);
/** This day if it is a Sunday, or else the next one. */
export const sundayFrom = (day: number) => day + ((7 - weekdayOf(day)) % 7);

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
