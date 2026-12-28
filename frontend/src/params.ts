import { defineParams } from '@sveltejs/kit/params';
import { COLLECTIONS } from '#lib/collections.ts';

export const params = defineParams({
	/** The first word of the address of a page that lists one kind of article. */
	collection: (name) => (COLLECTIONS.some((c) => c.path === `/${name}`) ? name : undefined)
});
