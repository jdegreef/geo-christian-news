import { api } from '#lib/server/api.ts';
import { countryMap, worldRegions } from '#lib/server/map.ts';
import { cipher, wordSearch } from '#lib/server/puzzles.ts';
import type { FamilySheet } from '#lib/types.ts';

/** What a sheet's page draws, beyond its words. */
function drawing(sheet: FamilySheet) {
	switch (sheet.kind) {
		case 'map':
			return { world: worldRegions() };
		case 'message':
			return { cipher: cipher(sheet.content.message) };
		case 'passport':
			return {
				outlines: sheet.content.countries.map(({ slug }) => {
					const map = countryMap(slug);
					return map && { box: map.box, d: map.country };
				})
			};
		case 'words':
			return { grid: wordSearch(sheet.content.words.map(({ word }) => word)) };
	}
}

export const load = async ({ fetch, params }) => {
	const sheet = await api<FamilySheet>(fetch, `learn/family/${encodeURIComponent(params.key)}/`);
	return { sheet, ...drawing(sheet) } as { sheet: FamilySheet } & {
		world?: ReturnType<typeof worldRegions>;
		cipher?: ReturnType<typeof cipher>;
		outlines?: ({ box: number[]; d: string } | null)[];
		grid?: ReturnType<typeof wordSearch>;
	};
};
