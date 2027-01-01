import { m } from '#lib/paraglide/messages.js';

/** Where each darker shade of the map begins, on Open Doors' scale of 100. */
const FROM = [0, 70, 80, 90];

export const scoreStep = (score: number) => FROM.filter((from) => score >= from).length;

/** The lowest score on the list is well above nought, so the first shade says only "under". */
export const LEGEND = [
	{ step: 1, text: () => m.persecution_legend_under({ n: 70 }) },
	{ step: 2, text: () => m.persecution_legend_between({ from: 70, to: 79 }) },
	{ step: 3, text: () => m.persecution_legend_between({ from: 80, to: 89 }) },
	{ step: 4, text: () => m.persecution_legend_from({ n: 90 }) }
];
