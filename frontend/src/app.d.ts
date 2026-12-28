import type { Languages } from '#lib/types.ts';

declare global {
	namespace App {
		interface PageData {
			/** Given by a page that may not exist in every language. */
			languages?: Languages;
		}
	}
}

export {};
