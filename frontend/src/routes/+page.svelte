<script lang="ts">
	import Compare from '#lib/Compare.svelte';
	import CountryCards from '#lib/CountryCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import WorldMap from '#lib/WorldMap.svelte';
	import { localDay } from '#lib/dates.svelte.ts';
	import { prayerOn } from '#lib/prayer.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const today = localDay(() => data.day);
	const turn = $derived(prayerOn(data.prayers, today.current, data.day));
</script>

<PageHead title={m.tagline()} description={m.home_intro()} />

<PhotoHero photos={data.photos} folder="{PHOTOS}/home">
	<h1>{m.tagline()}</h1>
	<p class="lead">{m.home_intro()}</p>
	<div class="actions">
		<a class="btn light" href={localizeHref('/countries')}>{m.home_explore()}</a>
		<a class="btn clear" href={localizeHref('/pray')}>{m.home_pray()}</a>
	</div>
</PhotoHero>

{#if data.news.length}
	<section class="section">
		<div class="col">
			<div class="section-head">
				<h2>{m.news_latest()}</h2>
				<a href={localizeHref('/news')}>{m.news_all()}</a>
			</div>
			<StoryList stories={data.news} places />
		</div>
	</section>
{/if}

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.nav_countries()}</h2>
				<p class="muted">{m.countries_intro()}</p>
			</div>
			<a href={localizeHref('/countries?by=region')}>{m.browse_by_region()}</a>
			<a href={localizeHref('/countries')}>{m.see_countries()}</a>
		</div>
		<div class="map">
			<WorldMap countries={data.countries} />
			<a href={localizeHref('/spread')}>{m.spread_link()}</a>
		</div>
		<CountryCards countries={data.countries} />
	</div>
</section>

{#if turn}
	<section class="pray section band">
		<div class="col">
			<h2 class="eyebrow">{m.pray_title({ name: turn.in_sentence })}</h2>
			<p class="title">{turn.title}</p>
			<p class="text">{turn.text}</p>
			<a class="btn" href={localizeHref('/pray')}>{m.home_pray()}</a>
		</div>
	</section>
{/if}

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.nav_topics()}</h2>
				<p class="muted">{m.topics_intro()}</p>
			</div>
			<a href={localizeHref('/topics')}>{m.topics_all()}</a>
		</div>
		<ul class="topics">
			{#each data.topics as topic (topic.slug)}
				<li><a class="btn" href={localizeHref(`/topics/${topic.slug}`)}>{topic.name}</a></li>
			{/each}
		</ul>
	</div>
</section>

<section class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.compare()}</h2>
				<p class="muted">{m.compare_intro()}</p>
			</div>
			<a href={localizeHref('/compare')}>{m.see_compare()}</a>
		</div>
		<Compare countries={data.countries} />
	</div>
</section>

<style>
	.topics {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
	}
	.map {
		margin-block-end: 2rem;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-block-start: 1.5rem;
	}
	.light {
		background: #f8f1e4;
		border-color: #f8f1e4;
		color: #221c15;
	}
	.light:hover {
		background: #ffffff;
	}
	.clear {
		background: rgb(18 14 9 / 0.45);
		border-color: rgb(248 241 228 / 0.7);
		color: #f8f1e4;
	}
	.clear:hover {
		background: rgb(18 14 9 / 0.75);
	}
	.pray .eyebrow {
		color: var(--accent);
	}
	.title {
		margin-block: 0.6rem 0.5rem;
		font: 600 var(--fs-display) / 1.15 var(--font-display);
		letter-spacing: -0.018em;
	}
	.text {
		font-size: 1.125rem;
	}
	.pray .btn {
		margin-block-start: 1.25rem;
	}
</style>
