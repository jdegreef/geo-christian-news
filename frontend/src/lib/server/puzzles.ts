/** Puzzles that come out the same every time, so that the answers always fit the sheet. */

/** Numbers from 0 up to 1, always the same ones for the same seed (mulberry32). */
function dice(seed: number) {
	return () => {
		seed = (seed + 0x6d2b79f5) | 0;
		let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
		t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
}

function shuffled<T>(list: T[], roll: () => number) {
	const mixed = [...list];
	for (let i = mixed.length - 1; i > 0; i--) {
		const j = Math.floor(roll() * (i + 1));
		[mixed[i], mixed[j]] = [mixed[j], mixed[i]];
	}
	return mixed;
}

/** Across, down and slanting down. Never backwards: these are for children. */
const DIRECTIONS = [
	[1, 0],
	[0, 1],
	[1, 1]
];
const LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';

/** Hide words in a square of letters. `hidden` marks the letters that belong to a word. */
export function wordSearch(words: string[], size = 14) {
	const longest = [...words].sort((a, b) => b.length - a.length);
	for (let seed = 1; seed <= 200; seed++) {
		const roll = dice(seed);
		const grid: (string | undefined)[] = Array(size * size).fill(undefined);
		if (longest.every((word) => place(word, grid, size, roll))) {
			return grid.map((letter) => ({
				letter: letter ?? LETTERS[Math.floor(roll() * LETTERS.length)],
				hidden: letter !== undefined
			}));
		}
	}
	throw new Error(`These words do not fit in a square of ${size}`);
}

function place(word: string, grid: (string | undefined)[], size: number, roll: () => number) {
	for (const [dx, dy] of shuffled(DIRECTIONS, roll)) {
		for (const start of shuffled([...grid.keys()], roll)) {
			const [x, y] = [start % size, Math.floor(start / size)];
			if (x + dx * (word.length - 1) >= size || y + dy * (word.length - 1) >= size) continue;
			const cells = [...word].map((_, i) => start + i * (dx + dy * size));
			if (cells.some((cell, i) => (grid[cell] ?? word[i]) !== word[i])) continue;
			cells.forEach((cell, i) => (grid[cell] = word[i]));
			return true;
		}
	}
	return false;
}

/** A number for every letter of the alphabet, and the message written in those numbers. */
export function cipher(message: string) {
	const order = shuffled([...LETTERS], dice(7));
	const number = (letter: string) => order.indexOf(letter) + 1;
	return {
		key: [...LETTERS].map((letter) => ({ letter, n: number(letter) })),
		// Anything that is not a letter stays as it is.
		words: message
			.toUpperCase()
			.split(' ')
			.map((word) => [...word].map((sign) => ({ sign, n: number(sign) || null })))
	};
}
