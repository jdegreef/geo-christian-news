import type { Languages } from '#lib/types.ts';

declare global {
	namespace App {
		interface PageData {
			/** Given by a page that may not exist in every language. */
			languages?: Languages;
		}
		interface PageState {
			/** The photo open on the whole screen, as folder/file. */
			photo?: string;
		}
	}
}

export {};
