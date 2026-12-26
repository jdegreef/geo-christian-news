<script lang="ts">
	import CountryCards from '#lib/CountryCards.svelte';
	import FactList from '#lib/FactList.svelte';
	import OtherPlaces from '#lib/OtherPlaces.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import RegionMap from '#lib/RegionMap.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import Timeline from '#lib/Timeline.svelte';
	import { isoDay, longDay } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { timelineOf } from '#lib/timeline.ts';
	import { placeName, type WorldPlace } from '#lib/types.ts';

	let { data } = $props();
	const region = $derived(data.region);
	const place = $derived(region.in_sentence);
	const compact = $derived(
		new Intl.NumberFormat(getLocale(), {
			notation: 'compact',
			compactDisplay: 'long',
			maximumSignificantDigits: 3
		})
	);
	const lead = $derived(
		region.christians
			? m.region_lead({ n: compact.format(region.christians.value), name: place })
			: m.region_lead_none({ name: place })
	);
	const traditions = {
		catholic: m.region_catholic,
		protestant: m.region_protestant,
		orthodox: m.region_orthodox
	};
	const more = $derived(
		data.regions.map((r) => ({
			key: r.slug,
			text: r.name,
			href: localizeHref(`/regions/${r.slug}`),
			on: r.slug === region.slug
		}))
	);
</script>

{#snippet named(at: WorldPlace)}
	{#if at.has_page}
		<a href={localizeHref(`/countries/${at.slug}`)}>{at.name}</a>
	{:else}
		{placeName(at, getLocale())}
	{/if}
{/snippet}

<PageHead title={region.name} description={lead} listed={region.finished} />

<section class="section band">
	<div class="col top">
		<div>
			<p class="eyebrow">{m.region_eyebrow()}</p>
			<h1>{region.name}</h1>
			<p class="lead">{lead}</p>
			{#if region.population}
				<dl>
					<div>
						<dt>{compact.format(region.population.value)}</dt>
						<dd>
							{m.population({ year: String(region.population.year) })}
							<a class="source" href={region.population.source.url}>
								{region.population.source.publisher}
							</a>
						</dd>
					</div>
					{#if region.christians}
						<div>
							<dt>{compact.format(region.christians.value)}</dt>
							<dd>
								{m.christians({ year: String(region.christians.year) })}
								<a class="source" href={region.christians.source.url}>
									{region.christians.source.publisher}
								</a>
							</dd>
						</div>
					{/if}
				</dl>
			{/if}
		</div>
		<div><RegionMap {region} /></div>
	</div>
</section>

<section class="section">
	<div class="col">
		<div class="section-head"><h2>{m.region_countries({ name: place })}</h2></div>
		{#if data.countries.length}<CountryCards countries={data.countries} />{/if}
		<div class="others"><OtherPlaces label={m.browse_others()} places={data.others} /></div>
	</div>
</section>

{#if region.stories.length}
	<section class="section band">
		<div class="col">
			<div class="section-head">
				<h2>{m.news()}</h2>
				<a href={localizeHref('/news')}>{m.news_all()}</a>
			</div>
			<StoryList stories={region.stories} places />
		</div>
	</section>
{/if}

{#if region.christians || region.pressure.length}
	<section class={['section', { band: !region.stories.length }]}>
		<div class="col lists">
			{#if region.christians}
				<div>
					<h2>{m.region_largest()}</h2>
					<ol>
						{#each region.largest as at (at.slug)}
							<li><span>{@render named(at)}</span><b>{compact.format(at.value)}</b></li>
						{/each}
					</ol>
					<p class="small muted">
						{m.region_sum({ n: region.christians.countries, total: region.places.length })}
						<a class="source" href={region.christians.source.url}>
							{region.christians.source.publisher}, {region.christians.source.title}
						</a>
					</p>
				</div>
			{/if}
			{#if region.traditions.length}
				<div>
					<h2>{m.region_traditions()}</h2>
					<ol>
						{#each region.traditions as t (t.tradition)}
							<li>{traditions[t.tradition]({ n: t.countries })}</li>
						{/each}
					</ol>
					<p class="small muted">
						{m.region_tradition_note()}
						<a class="source" href={region.traditions[0].source.url}>
							{region.traditions[0].source.publisher}, {region.traditions[0].source.title}
						</a>
						<br /><a href={localizeHref('/countries?by=tradition')}>{m.topic_see_tradition()}</a>
					</p>
				</div>
			{/if}
			{#if region.pressure.length}
				<div>
					<h2>{m.region_pressure()}</h2>
					<ol>
						{#each region.pressure as at (at.slug)}
							<li><span>{@render named(at)}</span><b>{m.region_place({ n: at.rank })}</b></li>
						{/each}
					</ol>
					<p class="small muted">
						{m.region_pressure_note({ name: place })}
						<a class="source" href={region.pressure[0].source.url}>
							{region.pressure[0].source.publisher}, {region.pressure[0].source.title}
						</a>
					</p>
				</div>
			{/if}
			<p class="small muted wide">{m.sources_note()}</p>
		</div>
	</section>
{/if}

{#if region.prayer}
	<section class="section pray">
		<div class="col">
			<h2>{m.region_pray({ name: place })}</h2>
			<p class="eyebrow">
				{m.pray_today_for({ name: region.prayer.in_sentence })}, {longDay(region.prayer.day)}
			</p>
			<h3>{region.prayer.title}</h3>
			<p>{region.prayer.text}</p>
			<a class="btn" href={localizeHref(`/pray?day=${isoDay(region.prayer.day)}`)}>
				{m.pray_today_for({ name: region.prayer.in_sentence })}
			</a>
		</div>
	</section>
{/if}

{#if region.milestones.length}
	<section class="section band">
		<div class="col">
			<div class="section-head">
				<h2>{m.region_story({ name: place })}</h2>
				<a href={localizeHref('/spread')}>{m.topic_see_spread()}</a>
			</div>
			<Timeline moments={timelineOf(region.milestones)} />
		</div>
	</section>
{/if}

{#if region.facts.length}
	<section class="section">
		<div class="col">
			<div class="section-head">
				<h2>{m.region_facts({ name: place })}</h2>
				<a href={localizeHref('/facts')}>{m.facts_more()}</a>
			</div>
			<FactList facts={region.facts} limit={6} />
		</div>
	</section>
{/if}

<section class="section band">
	<div class="col">
		<div class="section-head"><h2>{m.region_more()}</h2></div>
		<Pills label={m.region_more()} items={more} />
		<p class="small muted borders">{m.region_borders()}</p>
	</div>
</section>

<style>
	.top {
		display: grid;
		gap: 2rem;
		align-items: center;
	}
	@media (min-width: 900px) {
		.top {
			grid-template-columns: 1fr 1.15fr;
		}
	}
	h1 {
		margin-block: 0.4rem 1rem;
		font-size: clamp(2.5rem, 6vw, 4.25rem);
		line-height: 1.05;
	}
	.top .eyebrow,
	.pray .eyebrow {
		color: var(--muted);
	}
	.lead {
		font: 400 clamp(1.25rem, 2.2vw, 1.5rem) / 1.45 var(--font-display);
	}
	dl {
		display: flex;
		flex-wrap: wrap;
		gap: 1.25rem 2.5rem;
		margin-block: 1.75rem 0;
	}
	dt {
		font: 600 1.75rem / 1.2 var(--font-display);
		color: var(--accent);
	}
	dd {
		margin: 0;
		line-height: 1.5;
	}
	dd .source {
		display: block;
	}
	.others {
		margin-block-start: 1.75rem;
	}
	.lists {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(17rem, 100%), 1fr));
		gap: 2.5rem;
	}
	.lists h2 {
		font-size: var(--fs-h3);
	}
	.lists ol {
		margin-block: 0.75rem;
	}
	.lists li {
		display: flex;
		justify-content: space-between;
		gap: 1rem;
		padding-block: 0.55rem;
		border-block-end: 1px solid var(--border);
	}
	.lists b {
		font-weight: 600;
		font-variant-numeric: tabular-nums;
	}
	.wide {
		grid-column: 1 / -1;
		max-width: none;
	}
	.pray h2 {
		margin-block-end: 1.25rem;
	}
	.pray h3 {
		margin-block: 0.3rem 0.4rem;
	}
	.pray .btn {
		margin-block-start: 1.25rem;
	}
	.borders {
		margin-block-start: 1.25rem;
	}
</style>
