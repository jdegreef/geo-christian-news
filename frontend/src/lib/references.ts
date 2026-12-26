import type { Source } from '#lib/types.ts';

/** Sources numbered in the order a reader meets them, so each keeps one number throughout. */
export const numbered = (sources: Source[]): Map<string, { n: number; source: Source }> => {
	const references = new Map<string, { n: number; source: Source }>();
	for (const source of sources) {
		if (!references.has(source.key)) {
			references.set(source.key, { n: references.size + 1, source });
		}
	}
	return references;
};
