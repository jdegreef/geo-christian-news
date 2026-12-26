import type { DayPrayer } from '#lib/types.ts';

/** The prayer for this day. A clock that is far off gets the server's own day instead. */
export const prayerOn = (days: DayPrayer[], day: number, serverDay: number) =>
	days.find((d) => d.day === day) ?? days.find((d) => d.day === serverDay);
