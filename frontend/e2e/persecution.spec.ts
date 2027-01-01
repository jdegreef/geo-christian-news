import { expect, test } from '@playwright/test';

test('a reader goes from the hub to a country and compares it with another', async ({ page }) => {
	await page.goto('/persecution');
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('The persecuted church');
	await page.getByRole('link', { name: 'See all 50 countries and the causes' }).click();
	await page.waitForLoadState('networkidle');
	await page.getByLabel('Find a country').fill('turk');
	// Türkiye or Turkey, and Turkmenistan.
	await expect(page.locator('tbody tr')).toHaveCount(2);
	await page.getByLabel('Find a country').fill('Atlantis');
	await expect(
		page.getByText('That does not mean Christians there are never harmed')
	).toBeVisible();
	await page.getByLabel('Find a country').fill('');
	await page
		.getByRole('row', { name: /North Korea/ })
		.getByRole('link')
		.click();
	await expect(page.getByRole('heading', { level: 1 })).toContainText('North Korea');
	await page.getByRole('link', { name: 'Compare with another country' }).click();
	await page.waitForLoadState('networkidle');
	await page.getByLabel('Second country').selectOption('nigeria');
	await expect(page).toHaveURL(/a=north-korea&b=nigeria/);
	await expect(page.getByRole('columnheader', { name: 'Nigeria' })).toBeVisible();
});

test('the hub is not in Google or in other languages until it is ready', async ({ page }) => {
	for (const path of ['', '/violence', '/countries', '/countries/iran', '/day-of-prayer']) {
		await page.goto(`/persecution${path}`);
		await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', /noindex/);
	}
	expect((await page.goto('/fr/persecution'))?.status()).toBe(404);
	await page.goto('/fr');
	await expect(page.locator('a[href$="/fr/persecution"], a[href*="/persecution/"]')).toHaveCount(0);
});

test('the slides for the Day of Prayer download', async ({ page }) => {
	await page.goto('/persecution/day-of-prayer');
	await page.waitForLoadState('networkidle');
	const download = page.waitForEvent('download');
	await page.getByRole('button', { name: 'Download the slides' }).click();
	expect((await download).suggestedFilename()).toBe('day-of-prayer.pptx');
});
