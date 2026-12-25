<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';

	/** `listed`: may search engines list this page? Not until it has finished content to show. */
	let {
		title,
		description,
		listed = true
	}: { title?: string; description?: string; listed?: boolean } = $props();
</script>

<svelte:head>
	<title>{title ? `${title} | ${m.site_name()}` : m.site_name()}</title>
	{#if description}<meta name="description" content={description} />{/if}
	{#if !listed}<meta name="robots" content="noindex" />{/if}
</svelte:head>
