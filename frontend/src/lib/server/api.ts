import { error } from '@sveltejs/kit';
import { API_HOSTPORT, API_URL } from '$app/env/private';
import { getLocale } from '#lib/paraglide/runtime.js';

/** Read from the Django API, in the reader's language. Runs on the server only. */
export async function api<T>(
	fetch: typeof globalThis.fetch,
	path: string,
	params: Record<string, string> = {}
): Promise<T> {
	const query = new URLSearchParams({ ...params, language: getLocale() });
	// Render's private network gives a bare host:port.
	const base = API_URL ?? `http://${API_HOSTPORT}`;
	let response: Response;
	try {
		response = await fetch(`${base}/api/${path}?${query}`, {
			signal: AbortSignal.timeout(10_000)
		});
	} catch (cause) {
		console.error(`API unreachable: ${path}`, cause);
		error(503);
	}
	if (response.status === 404) error(404);
	if (!response.ok) {
		console.error(`API answered ${response.status}: ${path}`);
		error(503);
	}
	return response.json();
}
