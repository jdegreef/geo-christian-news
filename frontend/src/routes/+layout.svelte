<script lang="ts">
	import { page } from '$app/state';
	import '../app.css';
	import SiteFooter from '#lib/SiteFooter.svelte';
	import SiteHeader from '#lib/SiteHeader.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { children } = $props();
	/** A chart inside someone else's page comes without our menu and footer. */
	const embedded = $derived(page.route.id?.startsWith('/embed/'));
</script>

{#if embedded}
	<!-- Named, to tell it from the main part of the page around it. -->
	<main aria-label={m.site_name()}>{@render children()}</main>
{:else}
	<a class="skip btn btn-solid" href="#content">{m.skip()}</a>
	<SiteHeader />
	<main id="content" tabindex="-1">{@render children()}</main>
	<SiteFooter />
{/if}

<style>
	main {
		min-height: 60svh;
		outline: none;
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
