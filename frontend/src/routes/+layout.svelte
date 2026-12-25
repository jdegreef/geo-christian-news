<script lang="ts">
	import '../app.css';
	import SiteFooter from '#lib/SiteFooter.svelte';
	import SiteHeader from '#lib/SiteHeader.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { children } = $props();
</script>

<a class="skip btn btn-solid" href="#content">{m.skip()}</a>
<SiteHeader />
<main id="content" tabindex="-1">{@render children()}</main>
<SiteFooter />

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
