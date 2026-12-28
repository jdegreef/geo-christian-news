declare global {
	namespace App {
		interface PageState {
			/** The photo open on the whole screen, as folder/file. */
			photo?: string;
		}
	}
}

export {};
