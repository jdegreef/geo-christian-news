<script lang="ts">
	import { page } from '$app/state';
	import { m } from '#lib/paraglide/messages.js';
	import { SITE_URL } from '#lib/site.ts';

	/** `listed`: may search engines list this page? Not until it has finished content to show. */
	let {
		title,
		description,
		listed = true
	}: { title?: string; description?: string; listed?: boolean } = $props();

	const heading = $derived(title ?? m.site_name());
	const address = $derived(SITE_URL + page.url.pathname);
</script>

<svelte:head>
	<title>{title ? `${title} | ${m.site_name()}` : m.site_name()}</title>
	{#if description}<meta name="description" content={description} />{/if}
	{#if listed}
		<link rel="canonical" href={address} />
	{:else}
		<meta name="robots" content="noindex" />
	{/if}
	<!-- What a messaging app or social site shows when someone shares the page. -->
	<meta property="og:type" content="website" />
	<meta property="og:site_name" content={m.site_name()} />
	<meta property="og:title" content={heading} />
	{#if description}<meta property="og:description" content={description} />{/if}
	<meta property="og:url" content={address} />
	<meta property="og:image" content="{SITE_URL}/share.png" />
	<meta property="og:image:width" content="1200" />
	<meta property="og:image:height" content="630" />
	<meta property="og:image:alt" content="{m.site_name()}. {m.tagline()}" />
	<meta name="twitter:card" content="summary_large_image" />
</svelte:head>
