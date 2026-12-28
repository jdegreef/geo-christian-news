import { fail } from '@sveltejs/kit';
import { post } from '#lib/server/api.ts';

/** An address on this site, or nothing: "//" would lead to another one. */
const ours = (page: unknown) => {
	const path = String(page ?? '');
	return /^\/(?![/\\])/.test(path) && path.length <= 300 ? path : '';
};

export const load = ({ url }) => ({ page: ours(url.searchParams.get('page')) });

export const actions = {
	default: async ({ fetch, request }) => {
		const sent = await request.formData();
		const text = String(sent.get('text') ?? '').trim();
		// The hidden field was filled in, so this is a program. Let it think it worked.
		if (sent.get('website')) return { text: '', status: 204 };
		const status = await post(fetch, 'reports/', { text, page: ours(sent.get('page')) });
		return status === 204 ? { text: '', status } : fail(status, { text, status });
	}
};
