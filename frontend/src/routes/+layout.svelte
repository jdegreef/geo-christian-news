<script lang="ts">
	import '../app.css';
	import SiteFooter from '#lib/SiteFooter.svelte';
	import SiteHeader from '#lib/SiteHeader.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale } from '#lib/paraglide/runtime.js';
	import { LISTED_LANGUAGES } from '#lib/site.ts';

	let { children } = $props();
</script>

<a class="skip btn btn-solid" href="#content">{m.skip()}</a>
<SiteHeader />
{#if !LISTED_LANGUAGES.includes(getLocale())}
	<aside class="unchecked small no-print">{m.translation_unchecked()}</aside>
{/if}
<main id="content" tabindex="-1">{@render children()}</main>
<SiteFooter />

<style>
	main {
		min-height: 60svh;
		outline: none;
	}
	.unchecked {
		max-width: none;
		padding: 0.5rem 1rem;
		border-block-end: 1px solid var(--border);
		background: var(--surface);
		color: var(--muted);
		text-align: center;
	}
	.skip {
		position: fixed;
		z-index: var(--z-skip);
		inset-block-start: 0.5rem;
		inset-inline-start: 0.5rem;
	}
	.skip:not(:focus) {
		transform: translateY(-200%);
	}
</style>
