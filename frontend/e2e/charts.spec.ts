import { readFile } from 'node:fs/promises';
import { expect, test } from '@playwright/test';

test('a country page draws its religions, ages, neighbours and past', async ({ page }) => {
	await page.goto('/countries/united-states');
	const card = (name: string) =>
		page.locator('#numbers section').filter({ has: page.getByRole('heading', { name }) });
	await expect(card('United States: religion').getByRole('columnheader')).toHaveText([
		'Religion',
		'2010',
		'2020',
		'2070'
	]);
	await expect(card('United States: people by age')).toContainText(
		'in every 100 people are under 15'
	);
	const beside = card('United States and countries nearby');
	await expect(beside.getByRole('listitem')).toHaveCount(6);
	const since = card('United States since 1960');
	await expect(since.getByRole('img')).toHaveAccessibleName(/^United States\. Years of life/);
	await since.getByRole('button', { name: 'Population' }).click();
	await expect(since.getByRole('img')).toHaveAccessibleName(/^United States\. Population/);
});

test('a reader makes a chart, and its address keeps it', async ({ page }) => {
	await page.goto('/chart-builder?m=births&c=kenya');
	await page.waitForLoadState('networkidle');
	await page.getByRole('searchbox', { name: 'Find a country' }).fill('italy');
	await page.getByRole('checkbox', { name: 'Italy' }).check();
	await page.getByRole('radio', { name: 'Change over time' }).check();
	await page.getByRole('checkbox', { name: 'Compare with the whole world' }).check();
	await expect(page).toHaveURL(/\?m=births&c=kenya&c=italy&world=1&view=time$/);
	await page.reload();
	await page.getByText('See every number').click();
	await expect(page.getByRole('columnheader')).toHaveText(['Year', 'Kenya', 'Italy', 'World']);

	const saved = async (click: Promise<void>) =>
		(await Promise.all([page.waitForEvent('download'), click]))[0];
	const picture = await saved(page.getByRole('button', { name: 'Download as a picture' }).click());
	expect(picture.suggestedFilename()).toBe('chart.png');
	const file = await saved(page.getByRole('link', { name: 'Download the numbers (CSV)' }).click());
	const text = await readFile((await file.path())!, 'utf8');
	expect(text).toMatch(/^\uFEFFplace,year,value,source\r\nKenya,1960,/);
	expect(text).toContain('World,2024,');
});

test('a chart holds five countries, and says so', async ({ page }) => {
	await page.goto('/chart-builder?m=population&c=kenya&c=ghana&c=italy&c=japan&c=peru');
	await page.waitForLoadState('networkidle');
	await page.getByRole('searchbox', { name: 'Find a country' }).fill('brazil');
	await page.getByRole('checkbox', { name: 'Brazil' }).click();
	await expect(page.getByText('A chart can show 5 countries.')).toBeVisible();
	await expect(page.getByRole('checkbox', { name: 'Brazil' })).not.toBeChecked();
});

test('figures that belong to others can be seen but not taken as a table', async ({
	page,
	request
}) => {
	for (const measure of ['christian_share', 'pressure']) {
		await page.goto(`/chart-builder?m=${measure}&c=nigeria`);
		await expect(page.getByRole('button', { name: 'Download as a picture' })).toBeVisible();
		await expect(page.getByRole('link', { name: /CSV/ })).toHaveCount(0);
		const file = await request.get(`/chart-builder/numbers.csv?m=${measure}&c=nigeria`);
		expect(file.status()).toBe(404);
	}
});

test('a reader finds a fact, with its source', async ({ page }) => {
	await page.goto('/facts/library');
	await page.getByLabel('Words to look for').fill('christians');
	await page.getByLabel('Country').selectOption('Kenya');
	await page.getByRole('button', { name: 'Find facts' }).click();
	const first = page.getByRole('main').locator('li.card').first();
	await expect(first.getByRole('heading')).toContainText('Kenya');
	await expect(first.locator('mark').first()).toBeVisible();
	await expect(first.getByText('Source:')).toBeVisible();
	await page.getByRole('link', { name: /^Numbers \(/ }).click();
	await expect(page).toHaveURL(/country=kenya.*kind=number/);
	await page.goto('/facts/library?q=zzzzqqq');
	await expect(page.getByText('No facts found.')).toBeVisible();
});
