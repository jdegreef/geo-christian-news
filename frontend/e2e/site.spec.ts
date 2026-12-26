import { expect, test } from '@playwright/test';

test('a reader goes from the home page to a country and compares it', async ({ page }) => {
	await page.goto('/');
	await page.getByRole('main').getByRole('listitem').getByRole('link', { name: 'Nigeria' }).click();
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

test('a reader opens a country from the map on the home page', async ({ page }) => {
	await page.goto('/countries');
	const count = await page.locator('main li h3').count();
	await page.goto('/');
	const map = page.getByRole('navigation', { name: 'World map' });
	// Every country with a page is on the map.
	await expect(map.getByRole('link')).toHaveCount(count);
	await expect(map.locator('text')).toHaveCount(0);
	await page.getByRole('link', { name: 'Africa', exact: true }).click();
	await expect(page).toHaveURL(/\?map=africa$/);
	await expect(map.locator('text', { hasText: 'Kenya' })).toBeVisible();
	await map.getByRole('link', { name: 'Kenya' }).click();
	await expect(page).toHaveURL(/\/countries\/kenya$/);
});

test.describe('on a phone', () => {
	test.use({ viewport: { width: 390, height: 800 }, hasTouch: true });

	test('a tap just beside a small country on the map still opens it', async ({ page }) => {
		await page.goto('/');
		const ghana = page.getByRole('navigation', { name: 'World map' }).getByRole('link', {
			name: 'Ghana'
		});
		await ghana.scrollIntoViewIfNeeded();
		const box = (await ghana.boundingBox())!;
		expect(box.width).toBeLessThan(12);
		await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height + 6);
		await expect(page).toHaveURL(/\/countries\/ghana$/);
	});
});

test('a reader changes the ranking and opens a country from it', async ({ page }) => {
	await page.goto('/compare');
	await page.getByRole('main').getByRole('link', { name: 'Country rankings' }).click();
	const rows = page.locator('main ol li');
	await expect(rows.first()).toContainText('United States');
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await page.getByRole('link', { name: 'Most pressured' }).click();
	await expect(page).toHaveURL(/by=pressure/);
	await expect(rows).toHaveCount(50);
	await expect(rows.first()).toContainText('North Korea');
	await rows.getByRole('link', { name: 'Nigeria' }).click();
	await expect(page).toHaveURL(/\/countries\/nigeria$/);
	await page.goto('/rankings?by=nonsense');
	await expect(rows.first()).toContainText('United States');
});

test('the needs map shows each need, and says where a figure is missing', async ({ page }) => {
	await page.goto('/needs');
	await expect(page.getByRole('img', { name: /World map/ })).toBeVisible();
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	await expect(page.locator('main tbody tr').filter({ hasText: 'Nigeria' })).toHaveCount(1);
	// Nobody has measured poverty in Afghanistan, so its other two needs are a minimum.
	await expect(page.locator('main tbody tr').filter({ hasText: 'Afghanistan' })).toHaveCount(0);
	const readout = page.locator('.readout');
	await page.locator('g[data-slug=afghanistan] path').first().hover();
	await expect(readout).toHaveText('Afghanistan at least two needs');
	await page.getByRole('link', { name: 'Poverty', exact: true }).click();
	await expect(page).toHaveURL(/show=poverty/);
	await page.locator('g[data-slug=afghanistan] path').first().hover();
	await expect(readout).toHaveText('Afghanistan Not enough figures');
	await page.getByRole('link', { name: 'Church workers' }).click();
	await expect(page.locator('main tbody tr')).toHaveCount(5);
});

test('a reader watches Christianity spread, takes over, and checks a source', async ({ page }) => {
	await page.clock.install();
	await page.goto('/');
	await page.getByRole('link', { name: 'Watch how Christianity spread' }).click();
	await expect(page.locator('meta[name=robots]')).toHaveAttribute('content', 'noindex');
	const map = page.locator('#map');
	const place = map.getByRole('heading', { level: 2 });
	await expect(place).toHaveText('Jerusalem');
	await map.getByRole('button', { name: 'Play' }).click();
	await page.clock.runFor(4000);
	await expect(place).toHaveText('Antioch');
	await map.getByRole('button', { name: 'Next' }).click();
	await expect(place).toHaveText('Cyprus');
	await page.clock.runFor(8000);
	await expect(place).toHaveText('Cyprus');

	// A church that was lost shows as a hollow dot.
	await page
		.getByRole('listitem')
		.filter({ hasText: 'By 1000' })
		.getByRole('link', { name: 'Show on the map' })
		.click();
	await expect(place).toHaveText('Xi’an, China');
	await expect(map.locator('.hole.now')).toHaveCount(1);
	await expect(map.locator('.words .source')).toHaveAttribute('href', /^https:/);

	await map.getByRole('slider', { name: 'Move through time' }).press('End');
	await expect(place).toHaveText('The whole world');
	await map.getByRole('button', { name: 'Play again' }).click();
	await expect(place).toHaveText('Jerusalem');
});
