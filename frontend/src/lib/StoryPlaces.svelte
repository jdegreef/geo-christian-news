<script lang="ts">
	import { shortDate } from '#lib/dates.svelte.ts';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { placeName, type Story } from '#lib/types.ts';

	/** The line above a headline: the date, and the story's countries, each leading to its news. */
	let { story, places = true }: { story: Story; places?: boolean } = $props();
</script>

<p class="eyebrow">
	<time datetime={story.date}>{shortDate(story.date)}</time>
	{#if places}
		{#each story.countries as place (place.slug)}
			<a href={localizeHref(`/news?country=${place.slug}`)}>{placeName(place, getLocale())}</a>
		{/each}
	{/if}
</p>

<style>
	p {
		display: flex;
		flex-wrap: wrap;
		gap: 0.15rem 0.9rem;
	}
	time {
		color: var(--muted);
	}
	/* Above a link that covers the whole card. */
	a {
		position: relative;
		z-index: 1;
		color: var(--hue-oxblood);
	}
</style>
