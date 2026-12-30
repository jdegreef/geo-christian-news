import { percent } from '#lib/numbers.ts';
import { m } from '#lib/paraglide/messages.js';
import { getLocale } from '#lib/paraglide/runtime.js';

type Show = (value: number | null) => string;
interface Measure {
	name: () => string;
	show: Show;
	/** Its lines may start above zero, because a figure near zero can't happen. */
	lifted?: boolean;
	/** World Bank figures may be passed on as a table. The others may not. */
	open?: boolean;
}

const share: Show = (value) =>
	value === null ? m.chart_under({ share: percent(0.1) }) : percent(value);
const decimal: Show = (value) =>
	new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 1 }).format(value ?? 0);
const count: Show = (value) =>
	new Intl.NumberFormat(getLocale(), { notation: 'compact', maximumSignificantDigits: 3 }).format(
		value ?? 0
	);

/** What a chart can show, by the name the API has for it. */
export const MEASURES: Record<string, Measure> = {
	christian_share: { name: m.row_share, show: share },
	muslim_share: { name: m.row_muslim, show: share },
	no_religion_share: { name: m.chart_no_religion, show: share },
	pressure: { name: m.row_pressure, show: decimal },
	population: { name: m.row_population, show: count, open: true },
	child_share: { name: m.row_children, show: share, open: true },
	older_share: { name: m.chart_older, show: share, open: true },
	births: { name: m.chart_births, show: decimal, open: true },
	life_expectancy: { name: m.row_life, show: decimal, lifted: true, open: true },
	urban_share: { name: m.row_urban, show: share, open: true },
	literacy: { name: m.row_literacy, show: share, open: true },
	internet_share: { name: m.row_internet, show: share, open: true },
	poverty: { name: m.chart_poverty, show: share, open: true }
};

/** Later than this is a projection, not a count. */
export const PROJECTED = 2030;

/** The newest figure that is not a projection. */
export const latest = <P extends { year: number }>(points: P[]) =>
	points.findLast(({ year }) => year < PROJECTED);
