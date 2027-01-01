<script lang="ts">
	import { afterNavigate } from '$app/navigation';
	import { page } from '$app/state';
	import Icon from '#lib/Icon.svelte';
	import Listen from '#lib/Listen.svelte';
	import Search from '#lib/Search.svelte';
	import LanguageMenu from '#lib/LanguageMenu.svelte';
	import { SHOWN_LANGUAGES, hasSection } from '#lib/languages.ts';
	import SiteLogo from '#lib/SiteLogo.svelte';
	import { SECTIONS } from '#lib/nav.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	let open = $state(false);
	let nav: HTMLElement;
	let toggle: HTMLButtonElement;

	const isActive = ({ path, holds = [] }: (typeof SECTIONS)[number]) =>
		[path, ...holds].some((part) => page.route.id?.startsWith(part));

	afterNavigate(() => {
		open = false;
	});
	function onkeydown(event: KeyboardEvent) {
		if (open && event.key === 'Escape') {
			open = false;
			toggle.focus();
		}
	}
	function onclick(event: MouseEvent) {
		if (open && !nav.contains(event.target as Node)) open = false;
	}
</script>

<svelte:window {onkeydown} {onclick} />

<nav aria-label={m.main_nav()} bind:this={nav}>
	<div class="bar col">
		<a class="brand" href={localizeHref('/')}>
			<SiteLogo />
		</a>
		<div id="site-menu" class={['links', { open }]}>
			{#each SECTIONS.filter(({ path }) => hasSection(path, getLocale())) as section (section.path)}
				<a
					href={localizeHref(section.path)}
					aria-current={isActive(section) ? 'page' : undefined}
					style:--section-hue="var(--hue-{section.hue})"
				>
					<Icon name={section.icon} />{section.label()}
				</a>
			{/each}
		</div>
		<div class="navctl">
			<Search />
			<Listen />
			{#if SHOWN_LANGUAGES.length > 1}<LanguageMenu />{/if}
			<button
				class="toggle"
				aria-label={m.menu()}
				aria-expanded={open}
				aria-controls="site-menu"
				bind:this={toggle}
				onclick={() => (open = !open)}
			>
				<Icon name={open ? 'close' : 'menu'} size={22} />
			</button>
		</div>
	</div>
</nav>

<style>
	nav {
		position: sticky;
		top: 0;
		z-index: var(--z-chrome);
		background: var(--surface-2);
		border-block-end: 1px solid var(--border);
	}
	.bar {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		grid-template-rows: 4.1rem;
		gap: 0 0.9rem;
	}
	.brand {
		justify-self: start;
		padding-block: 0.25rem;
	}
	.links {
		display: flex;
		justify-content: center;
		gap: 0.25rem;
	}
	.links a {
		display: inline-flex;
		align-items: center;
		gap: 0.4rem;
		min-height: 44px;
		padding: 0.35rem 0.6rem;
		border-radius: var(--radius-pill);
		color: var(--muted);
		white-space: nowrap;
	}
	.links a:hover {
		color: var(--text);
		background: var(--surface);
		text-decoration: none;
	}
	.links a[aria-current] {
		color: var(--text);
		font-weight: 600;
		background: linear-gradient(var(--section-hue), var(--section-hue)) no-repeat center bottom /
			calc(100% - 1.2rem) 2px;
	}
	.links a:hover :global(svg),
	.links a[aria-current] :global(svg) {
		color: var(--section-hue);
	}
	.navctl {
		display: flex;
		align-items: center;
		justify-content: end;
		gap: 0.5rem;
	}
	.toggle {
		display: none;
		width: 44px;
		height: 44px;
		place-items: center;
		margin-inline-end: -0.6rem;
		border: 0;
		border-radius: var(--radius-sm);
		background: none;
		color: var(--text);
		cursor: pointer;
	}
	/* Eight links with icons would squeeze the logo and the search. */
	@media (min-width: 1100px) {
		.links :global(svg) {
			display: none;
		}
	}
	@media (max-width: 1099.98px) {
		.bar {
			grid-template-columns: 1fr auto;
		}
		.toggle {
			display: grid;
		}
		/* The buttons are wide enough already, and the name needs the room. */
		.navctl {
			gap: 0;
		}
		.links {
			display: none;
			grid-row: 2;
			grid-column: 1 / -1;
			flex-direction: column;
			padding-block: 0.5rem 1rem;
			border-block-start: 1px solid var(--border);
		}
		/* On a short screen the menu scrolls by itself, because the bar stays put. */
		.links.open {
			display: flex;
			max-height: calc(100dvh - 4.1rem);
			overflow-y: auto;
		}
		.links a {
			gap: 0.75rem;
			min-height: 48px;
			border-radius: var(--radius-sm);
		}
		.links a[aria-current] {
			background: var(--surface);
			box-shadow: inset 0 0 0 1.5px var(--section-hue);
		}
	}
</style>
