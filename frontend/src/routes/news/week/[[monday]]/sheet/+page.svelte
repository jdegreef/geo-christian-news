<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import Sheet from '#lib/Sheet.svelte';
	import StoryPlaces from '#lib/StoryPlaces.svelte';
	import { dateRange, dayOf, isoDay } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import type { Story } from '#lib/types.ts';

	/** The week's news on one side of paper, for a church to print and hand out. */
	let { data } = $props();
	const week = $derived(data.week);
	const span = $derived(dateRange(week.monday, isoDay((dayOf(week.monday) ?? 0) + 6)));
	const MOST = 5;
	const GOOD = 2;
	/** Up to five stories, with two kept for good news. A week short of one kind has more of the other. */
	const chosen = $derived.by(() => {
		const good = week.stories.filter((story) => story.good_news);
		const news = week.stories.filter((story) => !story.good_news);
		const first = news.slice(0, MOST - Math.min(GOOD, good.length));
		return { news: first, good: good.slice(0, MOST - first.length) };
	});
	const all = $derived([...chosen.news, ...chosen.good]);
	const prayers = $derived(all.filter((story) => story.prayer).slice(0, 3));
</script>

{#snippet stories(list: Story[])}
	{#each list as story (story.key)}
		<article>
			<StoryPlaces {story} />
			<h3>{story.headline}</h3>
			<p>{story.summary}</p>
			<!-- Paper has no links, so it names who reported the story. -->
			<p class="from">
				{m.sheet_from({ names: [...new Set(story.links.map((l) => l.publisher))].join('; ') })}
			</p>
		</article>
	{/each}
{/snippet}

<PageHead title={m.week_title()} listed={false} />
<Sheet back="/news/week/{week.monday}" label={m.week_title()} more="/news/week/{week.monday}">
	<header>
		<h1>{m.week_title()}</h1>
		<p>{span}</p>
	</header>
	{@render stories(chosen.news)}
	{#if chosen.good.length}
		<h2>{m.week_good()}</h2>
		{@render stories(chosen.good)}
	{/if}
	{#if prayers.length}
		<section>
			<h2>{m.week_pray()}</h2>
			<ul>
				{#each prayers as { key, prayer } (key)}<li>{prayer}</li>{/each}
			</ul>
		</section>
	{/if}
</Sheet>

<style>
	header {
		margin-block-end: 0.5rem;
	}
	h1 {
		font-size: 1.875rem;
	}
	header p,
	.from {
		color: var(--muted);
	}
	h2 {
		margin-block: 0.75rem 0.5rem;
		font-size: 1.125rem;
	}
	h3 {
		margin-block: 0.15rem 0.2rem;
		font-size: 1.0625rem;
		line-height: 1.3;
	}
	article {
		padding-block: 0.7rem;
		border-block-start: 1px solid var(--border);
		break-inside: avoid;
	}
	article p {
		max-width: none;
	}
	.from {
		margin-block-start: 0.2rem;
		font-size: 0.75rem;
	}
	section {
		margin-block-start: 0.5rem;
		padding-block-start: 0.1rem;
		border-block-start: 2px solid var(--gold);
		break-inside: avoid;
	}
	li {
		margin-block-end: 0.3rem;
	}
	@media print {
		/* One side of paper, on US Letter as well as the taller A4. */
		article {
			padding-block: 0.3rem;
			font-size: 9.5pt;
			line-height: 1.4;
		}
		h1 {
			font-size: 1.5rem;
		}
		h2 {
			margin-block: 0.4rem 0.3rem;
		}
		li {
			margin-block-end: 0.1rem;
		}
	}
</style>
