import { fail } from '@sveltejs/kit';
import { post } from '#lib/server/api.ts';

export const load = ({ url }) => ({ token: url.searchParams.get('token') ?? '' });

/** Only the button signs a reader up: mail programs open links by themselves to check them. */
export const actions = {
	default: async ({ fetch, request }) => {
		const token = String((await request.formData()).get('token') ?? '');
		const status = await post(fetch, 'subscribe/confirm/', { token });
		return status === 204 ? { status } : fail(status, { status });
	}
};
