import { defineConfig } from '@playwright/test';

// Needs the API running on port 8000 with content loaded (see README).
export default defineConfig({
	testDir: 'e2e',
	use: {
		baseURL: 'http://localhost:4173',
		// For a machine whose browser is installed elsewhere.
		launchOptions: { executablePath: process.env.CHROMIUM_PATH }
	},
	webServer: {
		command: 'npm run build && PORT=4173 npm start',
		port: 4173,
		timeout: 120_000,
		env: {
			// The tests cover every language, shown to readers yet or not.
			SHOW_UNCHECKED_LANGUAGES: 'true',
			API_URL: process.env.API_URL ?? 'http://127.0.0.1:8000',
			// The server assumes https, and refuses a form that seems to come from another site.
			ORIGIN: 'http://localhost:4173'
		}
	}
});
