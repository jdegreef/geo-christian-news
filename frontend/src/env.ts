import { defineEnvVars } from '@sveltejs/kit/env';

export const variables = defineEnvVars({
	API_URL: {
		description: 'Full address of the Django API. Takes priority over API_HOSTPORT.',
		schema: (value) => value || undefined
	},
	API_HOSTPORT: {
		description: "The API's host:port on Render's private network.",
		schema: (value) => value || '127.0.0.1:8000'
	}
});
