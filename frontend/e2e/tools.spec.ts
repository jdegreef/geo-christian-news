import { readFile } from 'node:fs/promises';
import { expect, test, type Page } from '@playwright/test';

test('a reader asks a question and follows an answer to its page', async ({ page }) => {
	await page.goto('/ask');
	await page
		.getByRole('searchbox', { name: 'Your question' })
		.fill('How many people live in Kenya?');
	await page.getByRole('button', { name: 'Ask', exact: true }).click();
	await expect(page.locator('main .figures')).toContainText('people, 20');
	await expect(page.locator('main .figures a')).toHaveAttribute('href', /^https:/);
	await page.goto('/ask?q=Who+was+Samuel+Ajayi+Crowther');
	await page.getByRole('link', { name: 'Read more: Samuel Ajayi Crowther' }).first().click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Samuel Ajayi Crowther');
});

test('a question we have no source for is not answered', async ({ page }) => {
	await page.goto('/ask?q=Who+won+the+World+Cup+in+1998');
	await expect(page.getByText('We found nothing in our sources')).toBeVisible();
	await expect(page.locator('main blockquote')).toHaveCount(0);
});

test('a church marks its countries, saves the picture and shares the link', async ({ page }) => {
	await page.goto('/church-map');
	await page.waitForLoadState('networkidle');
	await page.getByLabel('Your church’s name').fill('Grace & Peace');
	await page.getByRole('searchbox', { name: 'Find a country' }).fill('sao tome');
	await page.getByRole('checkbox').and(page.locator(':visible')).first().check();
	await page.locator('svg g[data-slug=kenya]').click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText(
		'Grace & Peace and the world church'
	);
	await expect(page).toHaveURL(/c=kenya/);
	await expect(page.locator('.prayers li')).toHaveCount(2);
	const saved = page.waitForEvent('download');
	await page.getByRole('button', { name: 'Save as a picture' }).click();
	const picture = await readFile(await (await saved).path());
	expect(picture.subarray(1, 4).toString()).toBe('PNG');
	// The link alone brings it all back, before any script runs.
	const html = await (await page.request.get(page.url())).text();
	expect(html).toContain('Grace &amp; Peace and the world church');
	await page.getByRole('button', { name: 'Take Kenya off the map' }).click();
	await expect(page.locator('.prayers li')).toHaveCount(1);
});

test('a reader reports a mistake on the page they were reading', async ({ page }) => {
	await page.goto('/countries/kenya');
	await page.getByRole('link', { name: 'Report a mistake' }).click();
	await expect(
		page.getByRole('main').getByRole('link', { name: '/countries/kenya' })
	).toBeVisible();
	await page.getByLabel('What is wrong?').fill('The census year on this page looks wrong to me.');
	await page.getByRole('button', { name: 'Send' }).click();
	await expect(page.getByText('Your message has reached us')).toBeVisible();
	await page.getByRole('link', { name: 'Back to the page' }).click();
	await expect(page.getByRole('heading', { level: 1 })).toHaveText('Kenya');
	// A link made by someone else can't use the form to send readers away.
	for (const bad of ['//example.org', 'https://example.org', '/\\example.org', 'javascript:x']) {
		await page.goto(`/report?page=${encodeURIComponent(bad)}`);
		await expect(page.getByText('About this page')).toHaveCount(0);
	}
});

test('a reader follows countries with a feed, which carries only published news', async ({
	page,
	request
}) => {
	await page.goto('/follow?c=kenya');
	await page.waitForLoadState('networkidle');
	await expect(page.getByText('Chosen: Kenya')).toBeVisible();
	// No email service is set up here, so no form may ask for an address.
	await expect(page.getByLabel('Your email address')).toHaveCount(0);
	await page.getByRole('searchbox', { name: 'Find a country' }).fill('ghana');
	await page.getByRole('checkbox', { name: 'Ghana' }).check();
	const address = await page.getByLabel('Your feed’s address').inputValue();
	expect(address).toMatch(/feed\.xml\?c=ghana&c=kenya$/);
	const feed = await request.get(new URL(address).pathname + new URL(address).search);
	expect(feed.headers()['content-type']).toContain('application/rss+xml');
	expect(await feed.text()).toContain('<title>Church Observer news: Ghana, Kenya</title>');
	expect(await feed.text()).not.toContain('<item>');
});

/** A stand-in for the browser's voice, which test machines don't have. It says what it is told
 *  when `finish` is called. */
async function giveVoice(page: Page) {
	await page.addInitScript(() => {
		const said: string[] = [];
		let current: SpeechSynthesisUtterance | undefined;
		const voice = {
			speak(utterance: SpeechSynthesisUtterance) {
				current = utterance;
				said.push(utterance.text);
				setTimeout(() => utterance.onstart?.({} as SpeechSynthesisEvent));
			},
			cancel() {
				current = undefined;
			}
		};
		Object.defineProperty(window, 'speechSynthesis', { value: voice });
		Object.assign(window, {
			said,
			finish: () => current?.onend?.({} as SpeechSynthesisEvent),
			quiet: () => !current
		});
	});
}
const said = (page: Page) => page.evaluate(() => (window as unknown as { said: string[] }).said);

test('a reader listens to a page, pauses, moves on and stops', async ({ page }) => {
	await giveVoice(page);
	await page.goto('/countries/kenya/history');
	await page.getByRole('button', { name: 'Listen to this page' }).click();
	const player = page.getByRole('region', { name: 'Listening' });
	await expect(player).toBeVisible();
	await expect(page.locator('[data-speaking]')).toHaveCount(1);
	for (let i = 0; i < 12; i++)
		await page.evaluate(() => (window as unknown as { finish: () => void }).finish());
	const words = await said(page);
	expect(words).toHaveLength(13);
	expect(words).toContain('Kenya');
	for (const piece of words) {
		// Whole words, with no source numbers or photo credits among them.
		expect(piece).not.toMatch(/\[\d|CC BY| [,.]/);
	}
	await player.getByRole('button', { name: 'Pause' }).click();
	await player.getByRole('button', { name: 'Carry on' }).click();
	expect((await said(page)).at(-1)).toBe(words.at(-1));
	await player.getByRole('button', { name: 'Back' }).click();
	expect((await said(page)).at(-1)).toBe(words.at(-2));
	await player.getByRole('button', { name: 'Stop listening' }).click();
	await expect(player).toHaveCount(0);
	await expect(page.getByRole('button', { name: 'Listen to this page' })).toBeFocused();
	await expect(page.locator('[data-speaking]')).toHaveCount(0);
	// Going to another page stops the voice.
	await page.getByRole('button', { name: 'Listen to this page' }).click();
	await page.getByRole('contentinfo').getByRole('link', { name: 'News', exact: true }).click();
	await expect(page.getByRole('heading', { level: 1 })).not.toHaveText('Kenya');
	await expect(player).toHaveCount(0);
	expect(await page.evaluate(() => (window as unknown as { quiet: () => boolean }).quiet())).toBe(
		true
	);
});

test('a browser with no voice says so', async ({ page }) => {
	await page.addInitScript(() =>
		Object.defineProperty(window, 'speechSynthesis', {
			value: {
				speak: (u: SpeechSynthesisUtterance) =>
					setTimeout(() => u.onerror?.({} as SpeechSynthesisErrorEvent)),
				cancel() {}
			}
		})
	);
	await page.goto('/about');
	await page.getByRole('button', { name: 'Listen to this page' }).click();
	await expect(page.getByRole('alert')).toContainText('no voice');
});
