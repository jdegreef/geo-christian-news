<script lang="ts">
	import FactList from '#lib/FactList.svelte';
	import JumpNav from '#lib/JumpNav.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import Pills from '#lib/Pills.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import Timeline from '#lib/Timeline.svelte';
	import { hasSection } from '#lib/languages.ts';
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import { timelineOf } from '#lib/timeline.ts';

	/** How much of a long list to show before the rest is folded away. */
	const FIRST = 10;
	const FIRST_PRAYERS = 6;

	let { data } = $props();
	const topic = $derived(data.topic);
	const moments = $derived(timelineOf(topic.milestones, topic.history));

	/** Another page on the site that goes further into the subject. */
	const further: Record<string, { path: string; text: () => string } | undefined> = {
		bible: { path: '/needs?show=literacy', text: m.topic_see_literacy },
		mission: { path: '/spread', text: m.topic_see_spread },
		worship: { path: '/pray', text: m.topic_see_pray },
		unity: { path: '/countries?by=tradition', text: m.topic_see_tradition },
		care: { path: '/needs', text: m.topic_see_needs },
		persecution: { path: '/persecution', text: m.topic_see_persecution }
	};
	const more = $derived.by(() => {
		const found = further[topic.slug];
		return found && hasSection(found.path, getLocale()) ? found : undefined;
	});

	const plain = $derived(new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 1 }));
	const rankings: Record<
		string,
		{ name: () => string; note: () => string; show: (n: number) => string } | undefined
	> = {
		pressure: {
			name: m.topic_ranking_pressure,
			note: m.rank_pressure_note,
			show: (n) => plain.format(n)
		},
		christian_growth: {
			name: m.topic_ranking_christian_growth,
			note: m.rank_christian_growth_note,
			show: (n) => m.rank_growth_value({ share: percent(n) })
		}
	};
	const ranked = $derived(data.ranking && rankings[data.ranking.measure]);

	const jumps = $derived(
		[
			{ id: 'news', text: m.nav_news(), show: topic.stories.length },
			{ id: 'ranking', text: m.rank_title(), show: ranked },
			{ id: 'facts', text: m.nav_facts(), show: topic.facts.length },
			{ id: 'history', text: m.search_history(), show: moments.length },
			{ id: 'pray', text: m.nav_pray(), show: topic.prayers.length },
			{ id: 'topics', text: m.topic_more(), show: true }
		].filter((jump) => jump.show)
	);
	const pills = $derived(
		data.topics.map(({ slug, name }) => ({
			key: slug,
			text: name,
			href: localizeHref(`/topics/${slug}`),
			on: slug === topic.slug
		}))
	);
</script>

{#snippet words()}
	<p class="eyebrow">{m.topic_eyebrow()}</p>
	<h1>{topic.name}</h1>
	<p class="lead">{topic.headline}</p>
{/snippet}

{#snippet prayers(list: typeof topic.prayers)}
	<ul class="prayers">
		{#each list as prayer (prayer.country.slug + prayer.title)}
			<li class="card">
				<a class="eyebrow" href={localizeHref(`/countries/${prayer.country.slug}#pray`)}>
					{prayer.country.name}
				</a>
				<h3>{prayer.title}</h3>
				<p>{prayer.text}</p>
			</li>
		{/each}
	</ul>
{/snippet}

<PageHead
	title={topic.name}
	description={topic.summary}
	listed={topic.finished}
	photo={topic.photo}
/>

{#if topic.photo}
	<PhotoHero photos={[topic.photo]} folder="{PHOTOS}/{topic.photo.folder}" children={words} />
{:else}
	<section class="section band"><div class="col">{@render words()}</div></section>
{/if}

<JumpNav items={jumps} />

<section class="intro col">
	<p>{topic.summary}</p>
	{#if more}<a class="btn" href={localizeHref(more.path)}>{more.text()}</a>{/if}
</section>

{#if topic.stories.length}
	<section id="news" class="section">
		<div class="col">
			<div class="section-head">
				<h2>{m.news()}</h2>
				<a href={localizeHref('/news')}>{m.news_all()}</a>
			</div>
			<StoryList stories={topic.stories} places />
		</div>
	</section>
{/if}

{#if data.ranking && ranked}
	<section id="ranking" class="section">
		<div class="col">
			<div class="section-head">
				<h2>{ranked.name()}</h2>
				<a href={localizeHref(`/rankings?by=${data.ranking.measure}`)}>{m.topic_ranking_all()}</a>
			</div>
			<ol class="ranking">
				{#each data.ranking.rows as row (row.slug)}
					<li>
						<span class="muted">{row.rank}</span>
						<span>
							{#if row.hasPage}
								<a href={localizeHref(`/countries/${row.slug}`)}>{row.name}</a>
							{:else}
								{row.name}
							{/if}
						</span>
						<b>{ranked.show(row.value)}</b>
					</li>
				{/each}
			</ol>
			<p class="small muted">
				{ranked.note()}
				<a class="source" href={data.ranking.source.url}>
					{data.ranking.source.publisher}, {data.ranking.source.title}
				</a>
			</p>
		</div>
	</section>
{/if}

{#if topic.facts.length}
	<section id="facts" class="section band">
		<div class="col">
			<div class="section-head">
				<h2>{m.topic_facts()}</h2>
				<a href={localizeHref('/facts')}>{m.facts_more()}</a>
			</div>
			<FactList facts={topic.facts} limit={6} />
		</div>
	</section>
{/if}

{#if moments.length}
	<section id="history" class="section">
		<div class="col">
			<div class="section-head"><h2>{m.topic_history()}</h2></div>
			<Timeline moments={moments.slice(0, FIRST)} />
			{#if moments.length > FIRST}
				<details>
					<summary>{m.topic_show_more({ n: moments.length - FIRST })}</summary>
					<Timeline moments={moments.slice(FIRST)} />
				</details>
			{/if}
		</div>
	</section>
{/if}

{#if topic.prayers.length}
	<section id="pray" class="section band">
		<div class="col">
			<div class="section-head"><h2>{m.topic_pray()}</h2></div>
			{@render prayers(topic.prayers.slice(0, FIRST_PRAYERS))}
			{#if topic.prayers.length > FIRST_PRAYERS}
				<details>
					<summary>{m.topic_show_more({ n: topic.prayers.length - FIRST_PRAYERS })}</summary>
					{@render prayers(topic.prayers.slice(FIRST_PRAYERS))}
				</details>
			{/if}
		</div>
	</section>
{/if}

<section id="topics" class="section">
	<div class="col">
		<div class="section-head"><h2>{m.topic_more()}</h2></div>
		<Pills label={m.topic_more()} items={pills} />
		<p class="small muted note">{m.sources_note()}</p>
	</div>
</section>

<style>
	h1 {
		margin-block-start: 0.4rem;
	}
	.intro {
		padding-block-start: clamp(3rem, 6vw, 5rem);
	}
	.intro p {
		max-width: 44ch;
		font: 400 clamp(1.25rem, 2.4vw, 1.625rem) / 1.45 var(--font-display);
	}
	.intro .btn {
		margin-block-start: 1.75rem;
	}
	.ranking {
		margin-block-end: 1.25rem;
	}
	/* Read down the first column, then the second. */
	@media (min-width: 900px) {
		.ranking {
			columns: 2;
			column-gap: 4rem;
		}
	}
	.ranking li {
		break-inside: avoid;
		display: grid;
		grid-template-columns: 2rem 1fr auto;
		gap: 0.75rem;
		padding-block: 0.6rem;
		border-block-end: 1px solid var(--border);
		font-variant-numeric: tabular-nums;
	}
	.prayers {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1rem;
	}
	.prayers li {
		padding: 1.25rem;
	}
	h3 {
		margin-block: 0.25rem 0.4rem;
	}
	summary {
		padding-block: 1rem;
		font-weight: 600;
		color: var(--accent);
		cursor: pointer;
	}
	.note {
		margin-block-start: 1.5rem;
	}
</style>
