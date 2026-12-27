<script lang="ts">
	import { shortDate } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { placeName, type Story } from '#lib/types.ts';

	/** A whole story. On its own page the headline is the `h1`; anywhere else it leads there. */
	let {
		story,
		places = false,
		heading
	}: { story: Story; places?: boolean; heading: 'h1' | 'h2' | 'h3' } = $props();
</script>

<article>
	<p class="eyebrow">
		<time datetime={story.date}>{shortDate(story.date)}</time>
		{#if places}
			{#each story.countries as place (place.slug)}
				{#if place.name}
					<a href={localizeHref(`/countries/${place.slug}`)}>{place.name}</a>
				{:else}
					<span>{placeName(place, getLocale())}</span>
				{/if}
			{/each}
		{/if}
	</p>
	<svelte:element this={heading} class={{ headline: heading !== 'h1' }}>
		{#if heading === 'h1'}
			{story.headline}
		{:else}
			<a href={localizeHref(`/news/${story.key}`)}>{story.headline}</a>
		{/if}
	</svelte:element>
	<p>{story.summary}</p>
	{#if story.background}
		<p><b>{m.news_background()}</b> {story.background}</p>
	{/if}
	{#if story.articles.length}
		<p>
			<b>{m.news_articles()}</b>
			{#each story.articles as { key, title }, i (key)}{i ? ', ' : ''}<a
					href={localizeHref(`/articles/${key}`)}
				>
					{title}
				</a>{/each}
		</p>
	{/if}
	{#if story.prayer}
		<p><b>{m.news_prayer()}</b> {story.prayer}</p>
	{/if}
	{#if story.correction}
		<p><b>{m.news_correction()}</b> {story.correction}</p>
	{/if}
	<p class="small muted">
		{m.read_more()}
		{#each story.links as link, i (link.url)}{i ? ', ' : ''}<a class="source" href={link.url}>
				{link.publisher}
			</a>{/each}
	</p>
</article>

<style>
	article {
		display: grid;
		gap: 0.6rem;
	}
	p {
		max-width: 46rem;
	}
	.eyebrow {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 1rem;
	}
	time {
		color: var(--hue-oxblood);
	}
	.headline {
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
	}
	.headline a {
		color: inherit;
		text-decoration: underline;
		text-decoration-color: var(--border-strong);
		text-decoration-thickness: 1px;
		text-underline-offset: 4px;
	}
	h1 {
		margin-block-end: 0.4rem;
	}
</style>
