import { getLocale } from '#lib/paraglide/runtime.js';

/** 96.3 as "96.3%", or "96,3 %" in French. */
export const percent = (n: number) =>
	new Intl.NumberFormat(getLocale(), { style: 'percent', maximumFractionDigits: 1 }).format(
		n / 100
	);
