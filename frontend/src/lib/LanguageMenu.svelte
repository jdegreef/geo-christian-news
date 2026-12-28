<script lang="ts">
	import { page } from '$app/state';
	import { LANGUAGE_NAMES, SHOWN_LANGUAGES, languagesOfPage } from '#lib/languages.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	let menu: HTMLDetailsElement;
	const here = $derived(languagesOfPage());
	const choices = $derived(
		SHOWN_LANGUAGES.map((locale) => ({
			locale,
			// A page that isn't in the other language yet leads to that language's home page.
			href: localizeHref(here.includes(locale) ? page.url.pathname + page.url.search : '/', {
				locale
			})
		}))
	);

	function onkeydown(event: KeyboardEvent) {
		if (menu.open && event.key === 'Escape') {
			menu.open = false;
			menu.querySelector('summary')?.focus();
		}
	}
	function onclick(event: MouseEvent) {
		if (menu.open && !menu.contains(event.target as Node)) menu.open = false;
	}
</script>

<svelte:window {onkeydown} {onclick} />

<details bind:this={menu}>
	<!-- The label holds the letters people see, so that saying them to a computer works. -->
	<summary aria-label="{getLocale().toUpperCase()}, {m.language()}: {LANGUAGE_NAMES[getLocale()]}">
		{getLocale().toUpperCase()}
	</summary>
	<ul>
		{#each choices as { locale, href } (locale)}
			<li>
				<!-- A full load, because the words on the page don't change by themselves. -->
				<a
					{href}
					lang={locale}
					hreflang={locale}
					aria-current={locale === getLocale() ? 'true' : undefined}
					data-sveltekit-reload
				>
					{LANGUAGE_NAMES[locale]}
				</a>
			</li>
		{/each}
	</ul>
</details>

<style>
	details {
		position: relative;
	}
	summary {
		display: grid;
		place-items: center;
		min-width: 44px;
		height: 44px;
		border-radius: var(--radius-sm);
		color: var(--muted);
		font-size: var(--fs-small);
		font-weight: 600;
		cursor: pointer;
		list-style: none;
	}
	summary::-webkit-details-marker {
		display: none;
	}
	summary:hover {
		color: var(--text);
		background: var(--surface);
	}
	ul {
		position: absolute;
		inset-block-start: calc(100% + 0.35rem);
		inset-inline-end: 0;
		min-width: 10rem;
		padding: 0.35rem;
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		background: var(--surface-2);
		box-shadow: var(--shadow-popover);
	}
	a {
		display: block;
		padding: 0.6rem 0.75rem;
		border-radius: var(--radius-sm);
		color: var(--text);
	}
	a:hover {
		background: var(--surface);
		text-decoration: none;
	}
	a[aria-current] {
		font-weight: 600;
	}
</style>
