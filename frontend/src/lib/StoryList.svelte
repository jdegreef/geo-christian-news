<script lang="ts">
	import { shortDate } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { placeName, type Story } from '#lib/types.ts';

	/** `places`: name each story's countries. `heading`: the level that fits the page. */
	let {
		stories,
		places = false,
		heading = 'h3'
	}: { stories: Story[]; places?: boolean; heading?: 'h2' | 'h3' } = $props();
</script>

<ul>
	{#each stories as story (story.key)}
		<li class="card" id="news-{story.key}">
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
			<svelte:element this={heading} class="headline">{story.headline}</svelte:element>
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
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		gap: 1rem;
	}
	li {
		display: grid;
		gap: 0.6rem;
		padding: 1.25rem;
	}
	li > p {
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
	/* The story a search result or a shared link points at. */
	li:target {
		outline: 2px solid var(--gold);
		outline-offset: 4px;
	}
</style>
