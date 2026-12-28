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
	/** The country's lead photo, if it has one. Search results leave this out. */
	photo?: Photo | null;
}

/** A text in runs, each with the article its words lead to, if any. */
export type Words = { text: string; article: string | null }[];

/** Words and what they rest on. */
export interface Passage {
	text: Words;
	sources: Source[];
}

export interface Line {
	/** Its place in its country's own list, counted from 0. */
	place: number;
	label: string;
	text: string;
	source: Source;
	/** On a page about more than one country, the one this is about. */
	country?: Named;
}

/** A line from a country's history, on a timeline shared with other countries. */
export interface HistoryLine extends Line {
	/** The year to sort by; readers see the label. */
	year: number;
}

export interface Named {
	slug: string;
	name: string;
}

/** Any country in the world, whether or not it has a page. */
export interface WorldPlace extends Place {
	has_page: boolean;
	region: string | null;
	/** Its next day in "Pray for the world", counted from 1 January 1970. */
	day: number | null;
}

export type Tradition = 'catholic' | 'protestant' | 'orthodox';

/** What readers can browse every country by. */
export interface Browse {
	places: (WorldPlace & {
		tradition: Tradition | null;
		christians: number | null;
		figures: Record<string, YearValue | undefined>;
	})[];
	/** Where each comes from: "tradition", "christians" and the needs. */
	sources: Record<string, Source>;
}

/** A region or topic in a list. */
export interface RegionCard extends Named {
	/** Search engines may list the page. */
	finished: boolean;
}

export interface TopicCard extends Named {
	headline: string;
	summary: string;
	/** Search engines may list the page. */
	finished: boolean;
	photo: Photo | null;
	/** The country the photo is from, which names its folder. */
	photo_country: string;
}

interface Total {
	value: number;
	year: number;
	/** How many of the region's countries have a figure to add. */
	countries: number;
	source: Source;
}

/** A part of the world, on its own page. */
export interface RegionPage extends RegionCard {
	/** The name after "in", such as "the Caribbean". */
	in_sentence: string;
	/** What its map shows: west, south, east and north, in degrees. */
	view: [number, number, number, number];
	places: WorldPlace[];
	population: Total | null;
	christians: Total | null;
	largest: (WorldPlace & { value: number })[];
	traditions: { tradition: Tradition; countries: number; source: Source }[];
	/** `rank` counts the whole world. */
	pressure: (WorldPlace & { value: number; rank: number; source: Source })[];
	milestones: Milestone[];
	facts: Line[];
	prayer: { day: number; in_sentence: string; title: string; text: string } | null;
	stories: Story[];
}

/** Everything the site has on one subject. */
export interface TopicPage extends TopicCard {
	ranking: Ranking | null;
	facts: Line[];
	history: HistoryLine[];
	milestones: Milestone[];
	prayers: { country: Named; title: string; text: string }[];
	stories: Story[];
}

/** A moment in the spread of Christianity, for the animated map. */
export interface Milestone {
	/** For sorting and dividing into periods. Readers see `when`. */
	year: number;
	when: string;
	place: string;
	/** Null, with `longitude`, if this is about the whole world. */
	latitude: number | null;
	longitude: number | null;
	/** The church here was lost or driven underground. */
	faded: boolean;
	text: string;
	sources: Source[];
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

/** A fact, a prayer and a photo that go together, for one slide in a service. */
export interface Moment {
	fact: Line;
	prayer: Prayer;
	photo: Photo;
}

export interface CountryMoments {
	slug: string;
	name: string;
	/** Search engines may list the country. */
	finished: boolean;
	moments: Moment[];
}

export interface CountryPrayers {
	slug: string;
	name: string;
	/** Search engines may list the country. */
	finished: boolean;
	/** The country's lead photo, if it has one. */
	photo: Photo | null;
	prayers: Prayer[];
}

/** A day in "Pray for the world", which gives every country a day in turn. */
export interface DayPrayer {
	/** Counted from 1 January 1970, as in dates.svelte.ts. */
	day: number;
	slug: string;
	name: string;
	/** The name after "Pray for", such as "the Netherlands". */
	in_sentence: string;
	title: string;
	text: string;
	/** There is a page at /countries/<slug>. */
	has_page: boolean;
	photo: Photo | null;
}

export interface CountryFacts {
	slug: string;
	name: string;
	/** Search engines may list the country. */
	finished: boolean;
	facts: Line[];
}

export interface Country extends CountryCard {
	region: Named | null;
	/** There is a page at /countries/<slug>/children. */
	has_childrens_page: boolean;
	summary: string;
	history: (Line & { words: Words })[];
	facts: Line[];
	prayers: Prayer[];
	moments: Moment[];
	/** The first is the lead photo, at the top of the page. */
	photos: Photo[];
	articles: ArticleCard[];
	stories: Story[];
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
		/** One of the country's photos that goes with this part of the story. */
		photo: Photo | null;
		passages: Passage[];
	}[];
	timeline: Line[];
	people: { name: Words; years: string; text: Words; source: Source }[];
	photos: Photo[];
}

/** A country in the list of pages for children. */
export interface ChildrensCard {
	slug: string;
	name: string;
	/** Search engines may list the page. */
	finished: boolean;
	photo: Photo | null;
}

export interface ChildrensFact {
	topic: 'place' | 'nature' | 'people' | 'church' | 'bible' | 'person';
	title: string;
	text: string;
	photo: Photo | null;
	source: Source;
	/** The quiz question this fact answers. `answer` counts from 0. */
	question: string;
	answers: string[];
	answer: number;
}

/** A country's page for children. */
export interface ChildrensPage extends ChildrensCard {
	/** The name inside a sentence, such as "the Philippines". */
	in_sentence: string;
	capital: string;
	capital_source: Source;
	/** Its population, and its share of children. */
	figures: Figure[];
	facts: ChildrensFact[];
	prayer: string;
	talk: string[];
}

/** A country as a story or search result names it. */
export interface Place {
	slug: string;
	iso2: string;
	/** Null when the country has no page in the reader's language. */
	name: string | null;
}

export interface Story {
	key: string;
	date: string;
	headline: string;
	summary: string;
	/** Why it matters. May be empty, and so may the prayer. */
	background: string;
	prayer: string;
	/** What we got wrong and put right. Usually empty. */
	correction: string;
	countries: Place[];
	topics: Named[];
	/** From our library, never of the event itself. `folder` is where its files are, under /photos. */
	photo: (Photo & { folder: string }) | null;
	links: { publisher: string; url: string }[];
	/** The articles that explain it. */
	articles: Titled[];
}

/** A guide or an article, as a link to it. */
export interface Titled {
	key: string;
	title: string;
}

/** A page that explains the world church, as a list of guides shows it. */
export interface GuideCard {
	key: string;
	kind: 'start' | 'tradition' | 'question';
	title: string;
	/** For a question, the short answer. */
	summary: string;
	finished: boolean;
	/** One of our photos. `folder` is where its files are, under /photos. */
	photo: (Photo & { folder: string }) | null;
}

export interface GuideChart {
	title: string;
	/** '%', or a word such as "million". */
	unit: string;
	rows: { label: string; value: number }[];
	source: Source;
}

export interface Guide extends GuideCard {
	sections: {
		title: string;
		passages: Passage[];
		chart: GuideChart | null;
	}[];
}

/** An article, as a list of articles shows it. */
export interface ArticleCard extends Titled {
	kind: 'person' | 'church' | 'event' | 'place' | 'bible' | 'society';
	summary: string;
	/** Search engines may list the page. */
	finished: boolean;
}

export interface Article extends ArticleCard {
	photo: GuideCard['photo'];
	facts: { label: string; text: string; sources: Source[] }[];
	countries: Place[];
	/** The guide to its family of churches. */
	tradition: Titled | null;
	/** Those it names who have an article of their own. */
	people: Titled[];
	sections: { title: string; passages: Passage[] }[];
	/** Every page that mentions it. */
	linked_from: {
		articles: Titled[];
		guides: Titled[];
		countries: Named[];
		histories: Named[];
	};
	stories: Story[];
}

/** Somewhere the news desk looks for headlines. An index gathers from many publishers. */
export interface NewsSource {
	name: string;
	url: string;
	is_index: boolean;
}

/** The leading countries by one measure. Equal values can share a rank. */
export interface Ranking {
	measure: 'christians' | 'christian_growth' | 'christian_share' | 'pressure';
	source: Source;
	rows: (Place & { rank: number; year: number; value: number })[];
}

export interface YearValue {
	year: number;
	value: number;
}

/** What the needs map shows. A country's figures leave out what nobody has measured. */
export interface Needs {
	places: (Place & { figures: Record<string, YearValue | undefined> })[];
	/** People for each Catholic priest, by continent. */
	regions: Record<string, YearValue>;
	/** Where each measure comes from. */
	sources: Record<string, Source>;
}

export const placeName = (place: Place, locale: string) =>
	place.name ?? new Intl.DisplayNames(locale, { type: 'region' }).of(place.iso2);

export const figure = (figures: Figure[], measure: string, year?: number) =>
	figures.find((f) => f.measure === measure && (year === undefined || f.year === year));

/** What these figures and lines rest on, each source once, in order. */
export const sourcesOf = (...groups: { source: Source }[][]): Source[] => [
	...new Map(groups.flat().map(({ source }) => [source.key, source])).values()
];

/** The world's Christians as 100 people, counted one way. */
export interface Hundred {
	key: string;
	title: string;
	year: string;
	note: string;
	groups: { n: number; label: string }[];
	sources: Source[];
}

type RegionFigures = { christians: number; share: number };
export interface RegionsThenAndNow {
	then: number;
	now: number;
	sources: Source[];
	regions: { key: string; name: string; then: RegionFigures; now: RegionFigures }[];
}
export interface ThenAndNow extends RegionsThenAndNow {
	countries: { slug: string; name: string; share: number | null; photo: Photo | null }[];
}
export interface CountryThenAndNow {
	slug: string;
	name: string;
	/** Few countries have a figure for so long ago. */
	then: { year: number; christians: number; source: Source } | null;
	figures: Omit<Figure, 'projection'>[];
	before: Line[];
	since: Line[];
}

export type Scripture = 'bible' | 'testament' | 'portions';
export interface BibleProgress {
	ladder: Record<Scripture | 'none', number>;
	languages_in_the_world: number;
	working: number;
	none_and_no_work: number;
	waiting: number;
	waiting_people: number;
	waiting_before: number;
	date: string;
	source: Source;
	milestones: {
		language: string;
		when: string;
		has: Scripture;
		place: { slug: string; name: string };
		article: string | null;
		source: Source;
	}[];
}

type Counted = { year: number; n: number; source: Source };
export interface Missionaries {
	year: number;
	source: Source;
	senders: { slug: string; name: string; n: number }[];
	world: Counted[];
	usa: { sent: Counted[]; received: Counted[] };
	facts: { title: string; text: string; sources: Source[] }[];
}

export interface Freedom {
	year: number;
	article: Source;
	source: Source;
	world: { n: number; text: string; source: Source }[];
	/** `government`: from 0, few restrictions, to 3, very high. */
	countries: { slug: string; name: string; government: number | null }[];
}
export interface CountryFreedom {
	slug: string;
	name: string;
	year: number;
	source: Source;
	levels_source: Source;
	government: number | null;
	society: number | null;
	answers: { key: string; ask: string; answer: string }[];
	pressure: { year: number; value: number; source: Source } | null;
}
