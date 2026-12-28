import { expect, test } from '@playwright/test';

test('the shortcut opens search, and arrows and Enter open a result', async ({ page }) => {
	await page.goto('/');
	await page.waitForLoadState('networkidle');
	await page.keyboard.press('Control+k');
	const box = page.getByRole('combobox');
	await expect(box).toBeFocused();
	await box.fill('nigera');
	await expect(page.getByText('Showing results for “nigeria”.')).toBeVisible();
	await box.press('ArrowDown');
	await expect(page.getByRole('option').first()).toHaveAttribute('aria-selected', 'true');
	await box.press('Enter');
	await expect(page).toHaveURL(/\/countries\/nigeria$/);
	await expect(page.getByRole('dialog')).toHaveCount(0);
});

test('Enter alone gives every result, which filter by kind', async ({ page }) => {
	await page.goto('/');
	await page.waitForLoadState('networkidle');
	await page.getByRole('link', { name: 'Search', exact: true }).click();
	await page.getByRole('combobox').fill('Nigeria');
	await page.getByRole('combobox').press('Enter');
	await expect(page).toHaveURL(/\/search\?q=Nigeria$/);
	await expect(page.getByRole('link', { name: 'Open the Nigeria page' })).toBeVisible();
	await page.getByRole('link', { name: 'Prayer 7' }).click();
	await expect(page.locator('.hits li')).toHaveCount(7);
	await page.getByRole('link', { name: /For the bereaved/ }).click();
	await expect(page).toHaveURL(/\/countries\/nigeria#prayer-1$/);
	await expect(page.locator('#prayer-1')).toBeInViewport();
});

test('typing on the search page updates the results and the address', async ({ page }) => {
	await page.goto('/search');
	await page.waitForLoadState('networkidle');
	const box = page.getByRole('searchbox');
	await box.pressSequentially('persecution', { delay: 40 });
	await expect(page).toHaveURL(/\?q=persecution$/);
	await expect(page.locator('mark').first()).toBeVisible();
	await expect(box).toHaveValue('persecution');
	await expect(box).toBeFocused();
});

test('a country with no page yet leads to its region', async ({ page }) => {
	await page.goto('/search?q=senegal');
	await page
		.locator('.hits')
		.getByRole('link', { name: /West Africa/ })
		.click();
	await expect(page).toHaveURL(/\/regions\/west-africa$/);
});

test('draft news is not in the results', async ({ page }) => {
	await page.goto('/search?q=plateau');
	// The history behind the news is found, and so is its timeline, but no story.
	await expect(page.locator('main a[href*="/guides/why-plateau"]').first()).toBeVisible();
	await expect(page.locator('main a[href*="/news/"]:not([href*="/news/timelines/"])')).toHaveCount(
		0
	);
});

test.describe('without scripts', () => {
	test.use({ javaScriptEnabled: false });
	test('search is a plain form', async ({ page }) => {
		await page.goto('/');
		await page.getByRole('link', { name: 'Search', exact: true }).click();
		await page.getByRole('searchbox').fill('kenya vs ghana');
		await page.getByRole('button', { name: 'Search' }).click();
		await expect(page.locator('article')).toHaveCount(2);
	});
});
