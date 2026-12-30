import { readFile } from 'node:fs/promises';
import { expect, test } from '@playwright/test';

test('the church in numbers leads to every page about it, none in search engines', async ({
	page
}) => {
	await page.goto('/data');
	const links = page.getByRole('main').getByRole('link');
	const paths = await links.evaluateAll((all) => all.map((a) => a.getAttribute('href')!));
	expect(paths).toHaveLength(13);
	for (const path of [
		...paths,
		'/then-and-now/kenya',
		'/freedom/kenya',
		'/embed/regions',
		'/embed/chart'
	]) {
		expect((await page.goto(path))?.status(), path).toBe(200);
		await expect(page.locator('meta[name=robots]'), path).toHaveAttribute('content', 'noindex');
	}
});

test('a country page leads to its past and its freedom', async ({ page }) => {
	await page.goto('/countries/brazil');
	await page.getByRole('link', { name: 'Then and now', exact: true }).click();
	await expect(page.getByText('22 million')).toBeVisible();
	await page.getByRole('link', { name: 'Religious freedom in Brazil' }).click();
	await expect(page.getByText('Does the constitution promise freedom of religion?')).toBeVisible();
});

test('only the charts may be shown inside another site', async ({ request, page }) => {
	const policy = async (path: string) =>
		(await request.get(path)).headers()['content-security-policy'];
	expect(await policy('/embed/people/home')).toContain('frame-ancestors *');
	expect(await policy('/embed/regions')).toContain('frame-ancestors *');
	expect(await policy('/embed/chart')).toContain('frame-ancestors *');
	expect(await policy('/charts')).toContain("frame-ancestors 'none'");
	await page.goto('/embed/people/home');
	await expect(page.getByRole('navigation')).toHaveCount(0);
	expect((await page.goto('/embed/people/nonsense'))?.status()).toBe(404);
});

test('a church copies the code for its own country', async ({ page }) => {
	await page.goto('/charts?chart=country');
	await page.getByLabel('Country', { exact: true }).selectOption('Kenya');
	await page.getByRole('button', { name: 'Show this country' }).click();
	await expect(page.getByLabel('The code to paste')).toHaveValue(
		/src="https:\/\/church\.observer\/embed\/country\/kenya"/
	);
	await expect(page.frameLocator('iframe').getByRole('heading', { name: 'Kenya' })).toBeVisible();
});

test('a table downloads as a file a spreadsheet can read', async ({ page }) => {
	await page.goto('/downloads');
	const [file] = await Promise.all([
		page.waitForEvent('download'),
		page.getByRole('link', { name: /^Download Life in every country/ }).click()
	]);
	expect(file.suggestedFilename()).toBe('church-observer-life-by-country.csv');
	const text = await readFile((await file.path())!, 'utf8');
	expect(text).toMatch(/^\uFEFFcountry,iso2,measure,year,value,source,source_url,licence\r\n/);
	expect(text).toContain('Kenya,KE,Population,');
	expect(text).not.toContain('Pew');
});
