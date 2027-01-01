import type { Run } from '#lib/search.ts';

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
export type Words = {
	text: string;
	article: string | null;
	/** A word in the glossary, where no article is linked. */
	word?: { key: string; meaning: string };
}[];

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

/** The languages a page exists in, and whether search engines may list each one. */
export type Languages = Record<string, boolean>;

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
	languages: Languages;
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
	languages: Languages;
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
	/** Where its files are, under /photos: a country's slug, 'home' or 'archive'. */
	folder: string;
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

/** A photo on the photos page. */
export interface WallPhoto extends Photo {
	/** Where its files are, under /photos. */
	folder: string;
	/** Where it was taken, if we know. `has_page`: we have a page about the country. */
	country: { slug: string; name: string; has_page: boolean } | null;
}

/** Part of the photos page, with the albums and places a reader can choose. */
export interface PhotoPage {
	total: number;
	page: number;
	pages: number;
	/** The photo of the week, when no album or place is chosen. */
	lead: WallPhoto | null;
	photos: WallPhoto[];
	albums: { slug: string; name: string; count: number; cover: WallPhoto | null }[];
	regions: {
		slug: string;
		name: string;
		count: number;
		countries: { slug: string; name: string; count: number }[];
	}[];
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
	/** The country's lead photo, if it has one. */
	photo: Photo | null;
	/** Search engines may list the country. */
	finished: boolean;
	facts: Line[];
}

export interface Country extends CountryCard {
	languages: Languages;
	region: Named | null;
	/** There is a page at /countries/<slug>/children. */
	has_childrens_page: boolean;
	/** There is a page at /countries/<slug>/infographic. */
	has_infographic: boolean;
	summary: string;
	/** The church today, in the order it is told. Empty until it is written. */
	state: (Passage & { aspect: 'churches' | 'growth' | 'challenges' | 'hope' })[];
	history: (Line & { words: Words })[];
	facts: Line[];
	prayers: Prayer[];
	moments: Moment[];
	/** The first is the lead photo, at the top of the page. */
	photos: Photo[];
	articles: ArticleCard[];
	/** Songs, customs and art from here, each on a page about worship. */
	worship: (Titled & { page_key: string; page_title: string })[];
	stories: Story[];
}

/** A country's Christian history, on its own page. */
export interface History {
	languages: Languages;
	slug: string;
	name: string;
	summary: string;
	finished: boolean;
	chapters: {
		period: string;
		title: string;
		/** A photo that goes with this part of the story. */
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
	languages: Languages;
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
	photo: Photo | null;
	links: { publisher: string; url: string }[];
	good_news: boolean;
	/** The articles that explain it, then the "Behind the headline" pages and the timelines. */
	articles: Titled[];
	behind: Titled[];
	timelines: Titled[];
}

/** Our news of one week, from Monday, with the church's year around it. */
export interface NewsWeek {
	monday: string;
	/** The Monday of every week that has news, newest first. */
	weeks: string[];
	stories: Story[];
	also: Story[];
	on_this_day: Anniversary[];
	coming_up: Feast[];
}

/** Something that happened on a day like `date`, in `year`. */
export interface Anniversary {
	date: string;
	year: number;
	text: Words;
	sources: Source[];
}

export interface Feast {
	key: string;
	name: string;
	/** Which churches keep it. */
	kept_by: string;
	text: string;
	start: string;
	end: string;
	countries: Place[];
	sources: Source[];
}

/** News that goes on for years, as a list of timelines shows it. */
export interface TimelineCard extends Titled {
	summary: string;
	finished: boolean;
	photo: Photo | null;
	countries: Place[];
	/** The day of its newest story, if we have published any. */
	updated: string | null;
}

export interface LongStory extends Omit<TimelineCard, 'updated'> {
	/** Oldest first. One of our own stories has no `when` or text of its own. */
	events: { date: string; when: string; text: Words; sources: Source[]; story: Story | null }[];
}

/** A guide or an article, as a link to it. */
export interface Titled {
	key: string;
	title: string;
}

/** A page as a card that leads to it. */
export interface PageCard extends Titled {
	/** For a question, the short answer. */
	summary: string;
	/** Search engines may list the page. */
	finished: boolean;
	photo: Photo | null;
}

/** A page that explains the world church, as a list of guides shows it. */
export interface GuideCard extends PageCard {
	kind:
		| 'start'
		| 'tradition'
		| 'question'
		| 'practical'
		| 'stories'
		| 'headline'
		| 'flagship'
		| 'compare';
	/** Behind the headline: the keys of the stories it explains. */
	stories: string[];
}

/** One song, custom or work of art on a page about worship. */
export interface WorshipEntry extends Titled {
	/** The heading it sits under. */
	group: string;
	place: string;
	when: string;
	countries: Named[];
	photo: PageCard['photo'];
	/** The words of a song that anyone may use. */
	words: {
		text: string;
		language: string;
		english: string;
		note: string;
		source: Source;
	} | null;
	passages: Passage[];
}

/** The Lord's Prayer in one language. `tag` is the language's web code. */
export interface LordsPrayer {
	tag: string;
	rtl: boolean;
	name: string;
	own_name: string;
	where: string;
	text: string;
	version: string;
	rights: string;
	source: Source;
}

/** A page on worship around the world. It has entries, or the Lord's Prayer in many languages. */
export interface WorshipPage extends PageCard {
	entries: WorshipEntry[];
	prayers: LordsPrayer[];
}

/** One picture of a photo essay, with what it adds to the story. */
export interface EssayPicture extends Passage {
	title: string;
	photo: WallPhoto;
}

/** One story told in pictures, read from top to bottom. */
export interface PhotoEssay extends PageCard {
	pictures: EssayPicture[];
}

export interface GuideChart {
	title: string;
	/** '%', or a word such as "million". */
	unit: string;
	rows: { label: string; value: number }[];
	source: Source;
}

/** Countries that a guide picks out on a map. */
export interface GuideMap {
	title: string;
	places: Pick<WorldPlace, 'slug' | 'iso2' | 'name' | 'has_page'>[];
	source: Source;
}

/** What a guide sets side by side. Each row has one cell for each column. */
export interface GuideTable {
	columns: string[];
	rows: { name: string; cells: Passage[] }[];
}

export interface Guide extends GuideCard {
	languages: Languages;
	sections: {
		title: string;
		photo: Photo | null;
		/** In a guide to people or movements each has a name, and when and where it was. */
		passages: (Passage & { name: Words; when: string; photo: Photo | null })[];
		table: GuideTable | null;
		chart: GuideChart | null;
		map: GuideMap | null;
	}[];
}

/** A family of churches, for the family tree. Each comes after the one it grew out of. */
export interface Branch {
	key: string;
	/** Null for the first church, and for families with no single parent. */
	parent: string | null;
	/** Other families that came together in it, and the year each did. */
	joins: Record<string, number>;
	/** Where it starts on the drawing. `when` is the date in words. */
	year: number;
	when: string;
	name: string;
	text: string;
	/** The guide to this family, if we have one. */
	guide: string | null;
	sources: Source[];
}

/** An article, as a list of articles shows it. */
export interface ArticleCard extends Titled {
	kind:
		| 'person'
		| 'church'
		| 'event'
		| 'place'
		| 'bible'
		| 'society'
		| 'city'
		| 'building'
		| 'sunday'
		| 'document';
	summary: string;
	/** Search engines may list the page. */
	finished: boolean;
	photo: Photo | null;
}

/** A city, church building, Sunday or mission, as the page that lists its kind shows it. */
export interface PlacedArticle extends ArticleCard {
	countries: Place[];
	/** The key of the guide to its family of churches, or empty. */
	tradition: string;
}

export interface Article extends Omit<PlacedArticle, 'tradition'> {
	languages: Languages;
	/** Further photos, shown together. */
	gallery: Photo[];
	facts: { label: string; text: string; sources: Source[] }[];
	/** The guide to its family of churches. */
	tradition: Titled | null;
	/** Those it names who have an article of their own. */
	people: Titled[];
	sections: {
		title: string;
		photo: Photo | null;
		/** One that is someone's own words says in `quoted` who said it, or where it stands. */
		passages: (Passage & { quoted: string })[];
	}[];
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

/** A question with a choice of answers. */
export interface Question {
	question: string;
	answers: string[];
	/** The right one, counted from 0. */
	answer: number;
	/** What the reader learns once they have answered. */
	reply?: string;
	photo?: Photo | null;
	source?: Source;
}

/** Steps to take in order: days of prayer, weeks for a group, or lessons. */
export interface CourseCard extends Titled {
	kind: 'journey' | 'group' | 'lessons' | 'course';
	summary: string;
	photo: Photo | null;
	/** How many steps it has. */
	count: number;
}

/** A free book on Ochorus. */
export interface Book {
	slug: string;
	title: string;
	author: string;
	note?: string;
}

/** A day, a week or a lesson. What a kind of course has no use for is empty. */
export interface Lesson {
	number: number;
	title: string;
	summary: string;
	photo: Photo | null;
	country: Named | null;
	verse: string;
	verse_ref: string;
	/** A longer Bible reading to look up. */
	read: string;
	welcome: string;
	/** For a leader: what people should take away. */
	aim: string;
	passages: (Passage & { heading: string; photo: Photo | null })[];
	dates: { when: string; text: string; source: Source }[];
	/** `at`: latitude and longitude. */
	places: { name: string; at: [number, number] }[];
	words: { key: string; word: string; meaning: string }[];
	points: string[];
	quiz: Question[];
	questions: string[];
	prayers: string[];
	action: string;
	leader: string[];
	books: Book[];
}

export interface Course extends CourseCard {
	how: string[];
	lessons: Lesson[];
}

export interface QuizCard extends Titled {
	summary: string;
	/** How many questions it has. */
	count: number;
}

export interface ReadingList extends Titled {
	summary: string;
	books: Book[];
}

interface SheetContent {
	cards: { cards: string[] };
	draw: { prompts: string[]; ideas: string[] };
	map: { facts: string[] };
	/** `order` is how the answers are mixed up, as places in the list. */
	match: { pairs: { clue: string; match: string }[]; order: number[] };
	message: { message: string; ref: string };
	passport: { countries: (Named & { prayer: string })[] };
	timeline: { events: { when: string; text: string }[]; order: number[] };
	words: { words: { word: string; clue: string }[] };
}

/** A page to print and do together, as a list shows it. */
export interface SheetCard extends Titled {
	kind: keyof SheetContent;
	summary: string;
	ages: string;
}

export type FamilySheet = SheetCard & {
	steps: string[];
	/** Questions to talk about together. */
	talk: string[];
	sources: Source[];
} & { [K in keyof SheetContent]: { kind: K; content: SheetContent[K] } }[keyof SheetContent];

/** A way through the site for one kind of reader. */
export type PathCard = Titled & { summary: string; photo: Photo | null };
export interface Path extends PathCard {
	intro: string[];
	stages: { title: string; steps: { path: string; title: string; why: string }[] }[];
}

export const WORD_GROUPS = [
	'belief',
	'worship',
	'people',
	'churches',
	'history',
	'bible',
	'mission'
] as const;
export interface GlossaryWord {
	key: string;
	word: string;
	group: (typeof WORD_GROUPS)[number];
	meaning: string;
	more: string;
	/** Where to read more, as "guides/orthodox". */
	page: string;
	sources: Source[];
}

export interface Learn {
	photo: Photo | null;
	paths: PathCard[];
	/** How many words the glossary has. */
	words: number;
	courses: CourseCard[];
	quizzes: QuizCard[];
	sheets: SheetCard[];
	reading: ReadingList[];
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

/** A figure for one year. */
export interface YearPoint {
	year: number;
	/** Null where the source says only that it is under 0.1%. */
	value: number | null;
}

/** One measure for the places a reader chose. "world" is the whole world, and has no name. */
export interface ChartData {
	measure: string;
	/** Every measure there is to choose. */
	measures: string[];
	sources: Source[];
	/** Oldest figure first. */
	series: (Named & { has_page: boolean; points: YearPoint[] })[];
	/** Chosen places the source has nothing on. */
	missing: string[];
}

export type Religion = 'christian' | 'muslim' | 'none' | 'buddhist' | 'hindu' | 'jewish' | 'other';
type Ages = Record<'men' | 'women', number[]>;

/** The charts on a country's page. Each is null or missing where its source has nothing. */
export interface CountryCharts extends Named {
	religions: {
		names: Religion[];
		years: { year: number; values: (number | null)[] }[];
		sources: Source[];
	} | null;
	/** Each age group's share of everyone, in steps of five years. The last is 80 and over. */
	ages: (Ages & { year: number; world: Ages; sources: Source[] }) | null;
	neighbours: Record<
		string,
		{ rows: (Named & YearPoint & { has_page: boolean })[]; sources: Source[] }
	>;
	since: Record<string, { country: YearPoint[]; world: YearPoint[]; sources: Source[] }>;
}

export type FactKind = 'fact' | 'number' | 'history' | 'moment' | 'article';

/** A page of the fact library. */
export interface Library {
	everything: number;
	query: string;
	corrected: string;
	partial: boolean;
	counts: Record<FactKind, number>;
	page: number;
	pages: number;
	found: number;
	countries: Named[];
	topics: Named[];
	facts: { kind: FactKind; title: Run[]; text: Run[]; path: string; sources: Source[] }[];
}

/** The lines on a country's one page, by their place in the country's own lists. */
export interface CountryInfographic {
	/** The country's name in a sentence, such as "the United Kingdom". */
	in_sentence: string;
	history: number[];
	facts: number[];
	/** The fact that says how far the counts of Christians differ, if they do. */
	note: number | null;
}

/** The infographics page: the explainers, and the countries with one page to print. */
export interface Infographics {
	explainers: PageCard[];
	countries: (Named & { photo: Photo | null })[];
}

/** A drawing with numbered parts, and what each of them is. */
export interface Explainer extends PageCard {
	/** The drawing in words. */
	drawing: string;
	note: string;
	/** The guide that says more. */
	guide: string;
	steps: { title: string; passages: { text: string; sources: Source[] }[] }[];
}

/** A page of the hub on persecution. */
export interface PersecutionCard extends PageCard {
	/** Ten kinds of pressure, three pages that go deeper, and one on how to help. */
	kind: 'pressure' | 'deeper' | 'help';
}
/** One large number, what it counts and who counted it. */
export interface BigNumber {
	n: string;
	text: string;
	source: Source;
}
/** A line of the long history. `country`: the slug of a country with a page. */
export interface PersecutionMoment extends Passage {
	year: number;
	when: string;
	place: string;
	country: string | null;
}
type TimelineLink = Titled & { summary: string };

export interface PersecutionHub {
	finished: boolean;
	languages: Record<string, boolean>;
	photo: Photo | null;
	pray_photo: Photo | null;
	history_photo: Photo | null;
	minute: { text: string; sources: Source[] };
	figures: (BigNumber & { topic: string })[];
	subjects: PersecutionCard[];
	stories: Story[];
	timelines: TimelineLink[];
	/** Sunday first. */
	week: { topic: string; title: string; text: string; read: string }[];
	history: PersecutionMoment[];
	witnesses: ArticleCard[];
}

export interface PersecutionPlace {
	slug: string;
	iso2: string;
	name: string;
	has_page: boolean;
}
export interface PersecutionCountries {
	year: number;
	source: Source;
	freedom_year: number;
	freedom_source: Source;
	/** `government`: Pew's level, from 0 to 3. Null where we have no page to show it on. */
	countries: (PersecutionPlace & { rank: number; score: number; government: number | null })[];
	causes: { title: string; text: string; sources: Source[]; countries: PersecutionPlace[] }[];
}

export interface PersecutionSubject extends PersecutionCard {
	languages: Record<string, boolean>;
	figures: BigNumber[];
	sections: { title: string; passages: Passage[] }[];
	/** The people of other faiths who suffer the same. */
	others: Passage;
	thanks: Passage;
	pray: string[];
	act: string;
	countries: (PersecutionPlace & { score: number | null })[];
	articles: ArticleCard[];
	guides: GuideCard[];
	timelines: TimelineLink[];
	subjects: Pick<PersecutionCard, 'key' | 'title' | 'kind'>[];
}

type Sourced<T> = T & { sources: Source[] };

/** What a church needs to keep the Day of Prayer in November. */
export interface DayOfPrayer {
	finished: boolean;
	languages: Record<string, boolean>;
	photo: Photo | null;
	about: Sourced<{ text: string }>;
	steps: { minutes: number; title: string; text: string }[];
	care: string[];
	children: Sourced<{ title: string; text: string; ask: string[]; make: string; pray: string }>;
	week: PersecutionHub['week'];
}

export interface PersecutionGroups {
	finished: boolean;
	languages: Record<string, boolean>;
	/** What to ask any of them before you give. */
	questions: string[];
	groups: { title: string; items: Sourced<{ name: string; text: string }>[] }[];
}

/** One of the 50 countries on Open Doors' list. */
export interface PersecutionProfile extends PersecutionPlace {
	finished: boolean;
	languages: Record<string, boolean>;
	year: number;
	source: Source;
	rank: number;
	score: number;
	/** What the score is made of: private, family, community, national and church life, and
	 *  violence, each out of 16.7. */
	parts: number[] | null;
	parts_source: Source;
	/** Its place on the list each year, oldest first. Null: it was not among the 50. */
	ranks: { year: number; rank: number | null }[];
	government: number | null;
	freedom_year: number;
	freedom_source: Source;
	causes: string[];
	text: Sourced<{ text: string }>[];
	pray: string[];
	subjects: PersecutionCard[];
	before: Named | null;
	after: Named | null;
}
