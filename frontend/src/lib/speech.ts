/** Reading a page aloud with the voice in the reader's own device: free, and nothing is sent. */

export interface Piece {
	text: string;
	/** Where on the page it is. */
	block: HTMLElement;
}

// Words to use the page with, or to check it by, rather than to hear.
const SILENT = [
	'nav, form, button, select, svg, table, sup, figcaption, summary',
	'.btn, .source, .credit, .unseen, .no-print',
	'[aria-hidden="true"], [data-silent], #references, #sources'
].join();

/** Some voices stop by themselves in the middle of a long text. */
const LONGEST = 220;

/** The page's words in reading order, in pieces short enough to say at one go. */
export function piecesOf(root: HTMLElement, language: string): Piece[] {
	const blocks = new Map<HTMLElement, string>();
	const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
	for (let node = walker.nextNode(); node; node = walker.nextNode()) {
		let block = node.parentElement!;
		if (!node.nodeValue!.trim() || block.closest(SILENT) || !block.checkVisibility()) continue;
		// Bold words and links belong to the paragraph around them.
		while (block !== root && getComputedStyle(block).display.startsWith('inline'))
			block = block.parentElement!;
		blocks.set(block, `${blocks.get(block) ?? ''} ${node.nodeValue}`);
	}
	const sentences = new Intl.Segmenter(language, { granularity: 'sentence' });
	return [...blocks].flatMap(([block, words]) => {
		const texts: string[] = [];
		// A link in the middle of a sentence leaves a space before the comma after it.
		const tidy = words.replace(/\s+/g, ' ').replace(/ ([,.;:!?’”)])/g, '$1');
		for (const { segment } of sentences.segment(tidy.trim())) {
			const last = texts.length - 1;
			if (last >= 0 && texts[last].length + segment.length <= LONGEST) texts[last] += segment;
			else texts.push(segment);
		}
		return texts.map((text) => ({ text: text.trim(), block }));
	});
}

/** The first piece not yet scrolled past, so listening starts where the reader is. */
export function startAt(pieces: Piece[]): number {
	if (scrollY < 300) return 0;
	const at = pieces.findIndex(({ block }) => block.getBoundingClientRect().top > 60);
	return Math.max(at, 0);
}
