import { error } from '@sveltejs/kit';
import { API_HOSTPORT, API_URL } from '$app/env/private';
import { getLocale } from '#lib/paraglide/runtime.js';

// Render's private network gives a bare host:port.
const BASE = API_URL ?? `http://${API_HOSTPORT}`;

/** Read from the Django API, in the reader's language unless `params` names one. Runs on the
 *  server only. */
export async function api<T>(
	fetch: typeof globalThis.fetch,
	path: string,
	params: Record<string, string> = {}
): Promise<T> {
	const query = new URLSearchParams({ language: getLocale(), ...params });
	let response: Response;
	try {
		response = await fetch(`${BASE}/api/${path}?${query}`, {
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

/** Send to the Django API. Gives the status it answered with, or 503 if it didn't. */
export async function post(
	fetch: typeof globalThis.fetch,
	path: string,
	body: Record<string, string | string[]>
): Promise<number> {
	try {
		const response = await fetch(`${BASE}/api/${path}`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify(body),
			// Longer than api(): it may make three calls to the email service.
			signal: AbortSignal.timeout(30_000)
		});
		return response.status;
	} catch (cause) {
		console.error(`API unreachable: ${path}`, cause);
		return 503;
	}
}
