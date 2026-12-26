import { stat } from 'node:fs/promises';
import { expect, test } from '@playwright/test';

test('a reader goes from the home page to a country and compares it', async ({ page }) => {
	await page.goto('/');
	await page.getByRole('link', { name: 'Nigeria', exact: true }).click();
	await expect(page.getByRole('heading', { level: 1 })).toContainText('93 million Christians');
	await expect(page.locator('[aria-current=date]')).toHaveCount(1);
	await page.getByRole('button', { name: 'Pressure on Christians' }).click();
	await expect(page.getByText('No score', { exact: true })).toHaveCount(2);
});

test('draft news stays off the page', async ({ page }) => {
	await page.goto('/countries/nigeria');
	await expect(page.getByRole('heading', { name: 'In the news' })).toHaveCount(0);
	await page.goto('/news');
	await expect(page.getByText('waiting for a person to check them')).toBeVisible();
	await expect(page.locator('main li')).toHaveCount(0);
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
});

test('search engines are kept away from unfinished country pages', async ({ page, request }) => {
	await page.goto('/countries/ghana');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await page.goto('/');
	await expect(page.locator('meta[name=robots]')).toHaveCount(0);
	const sitemap = await (await request.get('/sitemap.xml')).text();
	expect(sitemap).toContain('<loc>https://church.observer/</loc>');
	expect(sitemap).not.toContain('/countries/ghana');
});

test('a reader opens the full history and checks a source', async ({ page }) => {
	await page.goto('/countries/kenya');
	await page.getByRole('link', { name: 'Read the full history' }).click();
	await expect(page).toHaveTitle(/Christian history of Kenya/);
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await page.locator('#chapter-0 sup a').first().click();
	await expect(page).toHaveURL(/#ref-1$/);
	await expect(page.locator('#ref-1 a')).toHaveAttribute('href', /^https:/);
	expect((await page.goto('/countries/atlantis/history'))?.status()).toBe(404);
});

test('a country with only figures still works, and an unknown one is a 404', async ({ page }) => {
	await page.goto('/countries/ghana');
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Ghana');
	await expect(page.getByRole('heading', { name: 'Life in Ghana' })).toBeVisible();
	await expect(page.getByText('of adults can read and write, 2021')).toBeVisible();
	expect((await page.goto('/countries/atlantis'))?.status()).toBe(404);
});

test('the menu reaches every section, and opens and closes on a phone', async ({ page }) => {
	await page.goto('/');
	const menu = page.getByRole('navigation', { name: 'Main menu' });
	for (const name of ['Countries', 'News', 'Compare', 'Pray', 'Facts', 'About']) {
		await menu.getByRole('link', { name }).click();
		await expect(menu.getByRole('link', { name })).toHaveAttribute('aria-current', 'page');
		await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
	}
	await page.setViewportSize({ width: 390, height: 800 });
	const button = menu.getByRole('button', { name: 'Menu' });
	await expect(menu.getByRole('link', { name: 'Pray' })).toBeHidden();
	await button.click();
	await expect(menu.getByRole('link', { name: 'Pray' })).toBeVisible();
	await page.keyboard.press('Escape');
	await expect(button).toBeFocused();
	await button.click();
	await menu.getByRole('link', { name: 'Compare' }).click();
	await expect(page).toHaveURL(/\/compare$/);
	await expect(button).toHaveAttribute('aria-expanded', 'false');
});

test('the home page photos move by themselves, and stop when the reader takes over', async ({
	page
}) => {
	await page.goto('/');
	const photos = page.getByRole('group', { name: 'Photos' });
	await expect(photos).toContainText(/^\s*2 of/, { timeout: 10_000 });
	await photos.getByRole('button', { name: 'Next photo' }).click();
	await expect(photos.getByRole('button', { name: 'Play the photos' })).toBeVisible();
	await expect(page.locator('main img[aria-hidden=false]')).toHaveCount(1);
	await expect(page.locator('main img[aria-hidden=false]')).toHaveAttribute('alt', /.+/);
});

test('the home page photos stay still for a reader who asks for less motion', async ({ page }) => {
	await page.emulateMedia({ reducedMotion: 'reduce' });
	await page.goto('/');
	await expect(page.getByRole('button', { name: 'Play the photos' })).toBeVisible();
	await expect(page.locator('main section:first-of-type img')).toHaveCount(1);
});

test('a pastor filters the facts to one country and copies one with its source', async ({
	page,
	context
}) => {
	await context.grantPermissions(['clipboard-read', 'clipboard-write']);
	await page.goto('/facts');
	await page
		.getByRole('navigation', { name: 'Choose a country' })
		.getByRole('link', { name: 'Kenya' })
		.click();
	await expect(page).toHaveURL(/country=kenya/);
	await expect(page.getByRole('heading', { level: 2, name: 'Ghana' })).toHaveCount(0);
	const copy = page.getByRole('button', { name: 'Copy with source' });
	await copy.first().click();
	await expect(page.getByRole('button', { name: 'Copied' })).toHaveCount(1);
	const copied = await page.evaluate(() => navigator.clipboard.readText());
	expect(copied).toMatch(/Kenya.*\nSource: .*https:\/\//s);
});

test('the prayer of the day follows the reader’s own calendar, and moves on tomorrow', async ({
	page
}) => {
	const country = page.getByRole('heading', { level: 1 });
	await page.clock.setFixedTime(new Date('2027-03-05T12:00:00Z'));
	await page.goto('/pray');
	await expect(page.getByText('Friday, today').first()).toBeVisible();
	// The daily email must agree: the same day is checked in backend/atlas/tests.py.
	await expect(country).toHaveText('Pray for Ghana');
	const next = await page.locator('ol.next h3').first().textContent();
	await page.clock.setFixedTime(new Date('2027-03-06T12:00:00Z'));
	await page.goto('/pray');
	await expect(page.getByText('Saturday, today').first()).toBeVisible();
	await expect(country).toHaveText(`Pray for ${next}`);
	expect(next).not.toBe('Ghana');
});

test('a comparison keeps the chosen countries in its address', async ({ page }) => {
	await page.goto('/compare?c=ghana,kenya');
	const columns = page.locator('thead th');
	await expect(columns).toHaveText(['Measure', 'Ghana', 'Kenya']);
	await page
		.getByRole('navigation', { name: 'Choose countries' })
		.getByRole('link', { name: 'Nigeria' })
		.click();
	await expect(page).toHaveURL(/c=ghana,kenya,nigeria/);
	await expect(columns).toHaveText(['Measure', 'Ghana', 'Kenya', 'Nigeria']);
	await page.goto('/compare?c=atlantis');
	await expect(columns).toHaveCount(6);
});

test('the email sign-up is hidden until the email service is set up', async ({ page }) => {
	await page.goto('/pray');
	await expect(page.getByRole('heading', { name: 'The next six days' })).toBeVisible();
	await expect(page.getByLabel('Your email address')).toHaveCount(0);
	await page.goto('/pray/confirm?token=nonsense');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await page.getByRole('button', { name: 'Yes, send me the daily prayer' }).click();
	await expect(page.getByRole('alert')).toBeVisible();
});

test('a pastor downloads the slides about a country and opens its two sheets', async ({ page }) => {
	await page.goto('/countries/kenya');
	await page.getByRole('link', { name: 'Get the country pack' }).click();
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await expect(
		page.getByRole('img', { name: /If Kenya were 100 people: 86 Christian/ })
	).toBeVisible();
	const download = page.waitForEvent('download');
	await page.getByRole('button', { name: 'Download PowerPoint' }).click();
	const file = await download;
	expect(file.suggestedFilename()).toBe('kenya-country-pack.pptx');
	expect((await stat(await file.path())).size).toBeGreaterThan(100_000);

	await page.getByRole('link', { name: 'Open to print: Handout' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('The church in Kenya');
	// Every number, fact and date leads to a source in the list.
	const last = await page.locator('.sources li').count();
	const refs = (await page.locator('article sup').allTextContents()).map(Number);
	expect(refs.length).toBeGreaterThan(10);
	expect(refs.every((n) => n >= 1 && n <= last)).toBe(true);

	await page.goBack();
	await page.getByRole('link', { name: 'Open to print: Prayer sheet' }).click();
	await expect(page.locator('article ol li')).toHaveCount(7);
	await page.emulateMedia({ media: 'print' });
	await expect(page.getByRole('navigation', { name: 'Main menu' })).toBeHidden();
	await expect(page.getByRole('button', { name: 'Print or save as PDF' })).toBeHidden();
});

test('the mission moment changes every Sunday, and a pastor can plan ahead', async ({ page }) => {
	await page.clock.setFixedTime(new Date('2027-03-03T12:00:00Z'));
	await page.goto('/mission-moment');
	await expect(page.getByText('For Sunday, Mar 7, 2027')).toBeVisible();
	const words = page.getByText('This week we are praying for');
	const now = await words.textContent();
	const coming = page.locator('main ol a');
	const next = await coming.nth(1).locator('b').textContent();
	await coming.nth(1).click();
	await expect(page).toHaveURL(/sunday=2027-03-14$/);
	await expect(page.getByText('For Sunday, Mar 14, 2027')).toBeVisible();
	await expect(words).toContainText(`praying for ${next}.`);
	expect(await words.textContent()).not.toBe(now);
	const download = page.waitForEvent('download');
	await page.getByRole('button', { name: 'Download as a picture' }).click();
	expect((await download).suggestedFilename()).toBe('mission-moment-2027-03-14.jpg');
	await page.goto('/mission-moment?sunday=nonsense');
	await expect(page.getByText('For Sunday, Mar 7, 2027')).toBeVisible();
});
