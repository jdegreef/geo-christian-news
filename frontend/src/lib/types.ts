export interface Source {
	key: string;
	title: string;
	publisher: string;
	url: string;
}

export interface Figure {
	measure: string;
	year: number;
	value: number;
	projection: boolean;
	source: Source;
}

export interface CountryCard {
	slug: string;
	name: string;
	headline: string;
	/** Search engines may list the page. */
	finished: boolean;
	figures: Figure[];
}

export interface Line {
	label: string;
	text: string;
	source: Source;
}

export interface Country extends CountryCard {
	summary: string;
	history: Line[];
	facts: Line[];
	prayers: { weekday: number; title: string; text: string }[];
	stories: {
		key: string;
		date: string;
		headline: string;
		summary: string;
		links: { publisher: string; url: string }[];
	}[];
}

export const figure = (figures: Figure[], measure: string, year?: number) =>
	figures.find((f) => f.measure === measure && (year === undefined || f.year === year));
