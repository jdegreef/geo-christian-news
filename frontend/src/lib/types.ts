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
	/** There is a page at /countries/<slug>/history. Search results leave this out. */
	has_history_page?: boolean;
	figures: Figure[];
}

export interface Line {
	label: string;
	text: string;
	source: Source;
}

export interface Prayer {
	weekday: number;
	title: string;
	text: string;
}

export interface Photo {
	/** The file name, without its size and ending. */
	file: string;
	width: number;
	height: number;
	/** What to keep in view when the photo is cropped, as a CSS object-position. */
	focus: string;
	alt: string;
	caption: string;
	credit: string;
	license: string;
	license_url: string;
	source_url: string;
}

export interface CountryPrayers {
	slug: string;
	name: string;
	/** Search engines may list the country. */
	finished: boolean;
	prayers: Prayer[];
}

export interface CountryFacts {
	slug: string;
	name: string;
	/** Search engines may list the country. */
	finished: boolean;
	facts: Line[];
}

export interface Country extends CountryCard {
	summary: string;
	history: Line[];
	facts: Line[];
	prayers: Prayer[];
	/** The first is the lead photo, at the top of the page. */
	photos: Photo[];
	stories: {
		key: string;
		date: string;
		headline: string;
		summary: string;
		links: { publisher: string; url: string }[];
	}[];
}

/** A country's Christian history, on its own page. */
export interface History {
	slug: string;
	name: string;
	summary: string;
	finished: boolean;
	chapters: {
		period: string;
		title: string;
		passages: { text: string; sources: Source[] }[];
	}[];
	timeline: Line[];
	people: { name: string; years: string; text: string; source: Source }[];
	photos: Photo[];
}

export const figure = (figures: Figure[], measure: string, year?: number) =>
	figures.find((f) => f.measure === measure && (year === undefined || f.year === year));
