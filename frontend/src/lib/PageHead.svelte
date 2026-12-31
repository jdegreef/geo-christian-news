<script lang="ts">
	import { page } from '$app/state';
	import { m } from '#lib/paraglide/messages.js';
	import { languagesOfPage } from '#lib/languages.ts';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { LISTED_LANGUAGES, SITE_URL } from '#lib/site.ts';
	import type { Photo } from '#lib/types.ts';

	/** `listed`: may search engines list this page? Not until it has finished content to show.
	 *  `published`: the date of a news story.
	 *  `photo`: what the page looks like when it is shared. Without one, our name stands for it. */
	let {
		title,
		description,
		listed = true,
		published,
		photo
	}: {
		title?: string;
		description?: string;
		listed?: boolean;
		published?: string;
		photo?: Photo | null;
	} = $props();

	const heading = $derived(title ?? m.site_name());
	const address = $derived(SITE_URL + page.url.pathname);
	const open = $derived(listed && LISTED_LANGUAGES.includes(getLocale()));
	/** The photo with its credit on it. A news story's says that it is a library photo. */
	const picture = $derived(
		photo
			? localizeHref(`/share/${photo.folder}/${photo.file}.jpg`) + (published ? '?library' : '')
			: '/share.png'
	);
	/** The same page in each language that search engines may list, this one included. */
	const translations = $derived(
		open
			? languagesOfPage()
					.filter((l) => LISTED_LANGUAGES.includes(l) && page.data.languages?.[l] !== false)
					.map((l) => ({ l, href: SITE_URL + localizeHref(page.url.pathname, { locale: l }) }))
			: []
	);
</script>

<svelte:head>
	<title>{title ? `${title} | ${m.site_name()}` : m.site_name()}</title>
	{#if description}<meta name="description" content={description} />{/if}
	{#if open}
		<link rel="canonical" href={address} />
		{#if translations.length > 1}
			{#each translations as { l, href } (l)}
				<link rel="alternate" hreflang={l} {href} />
			{/each}
		{/if}
	{:else}
		<meta name="robots" content="noindex" />
	{/if}
	<!-- What a messaging app or social site shows when someone shares the page. -->
	<meta property="og:type" content={published ? 'article' : 'website'} />
	{#if published}<meta property="article:published_time" content={published} />{/if}
	<meta property="og:site_name" content={m.site_name()} />
	<meta property="og:title" content={heading} />
	{#if description}<meta property="og:description" content={description} />{/if}
	<meta property="og:url" content={address} />
	<meta property="og:image" content={SITE_URL + picture} />
	<meta property="og:image:width" content="1200" />
	<meta property="og:image:height" content="630" />
	<meta property="og:image:alt" content={photo?.alt ?? `${m.site_name()}. ${m.tagline()}`} />
	<meta name="twitter:card" content="summary_large_image" />
</svelte:head>
