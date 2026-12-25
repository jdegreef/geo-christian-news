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
	for (const name of ['Countries', 'Compare', 'Pray', 'About']) {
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
