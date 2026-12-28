<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { sourcesOf, type Line } from '#lib/types.ts';

	let { data } = $props();
	const country = $derived(data.country);
	const name = $derived(country.name);

	const long = $derived(
		new Intl.NumberFormat(getLocale(), {
			notation: 'compact',
			compactDisplay: 'long',
			maximumSignificantDigits: 3
		})
	);
	const plain = $derived(new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 1 }));
	const today = $derived(
		country.figures.map((f) => {
			const year = String(f.year);
			if (f.measure === 'christian_share')
				return { value: `${plain.format(f.value)}%`, label: m.christian_share({ year }) };
			const label = f.measure === 'christians' ? m.then_christians : m.population;
			return { value: long.format(f.value), label: label({ year }) };
		})
	);
	const sources = $derived(sourcesOf(country.then ? [country.then] : [], country.figures));
</script>

{#snippet lines(items: Line[])}
	<ol>
		{#each items as line (line.place)}
			<li>
				<b>{line.label}</b>
				<p>
					{line.text}
					<a class="source" href={line.source.url}>{line.source.publisher}</a>
				</p>
			</li>
		{/each}
	</ol>
{/snippet}

<!-- Out of search engines until the owner opens it. -->
<PageHead
	title={m.then_country_title({ name })}
	description={m.then_country_intro({ name })}
	listed={false}
/>
<div class="section col">
	<h1>{m.then_country_title({ name })}</h1>
	<p class="muted intro">{m.then_country_intro({ name })}</p>
	<div class="two">
		<section>
			<h2>{m.then_before()}</h2>
			{#if country.then}
				<p class="big">
					<b>{long.format(country.then.christians)}</b>
					{m.then_christians({ year: String(country.then.year) })}
				</p>
			{:else}
				<p class="small muted none">{m.then_no_figure()}</p>
			{/if}
			{#if country.before.length}
				{@render lines(country.before)}
			{:else}
				<p>{m.then_no_before({ name })}</p>
			{/if}
		</section>
		<section>
			<h2>{m.then_today()}</h2>
			{#each today as { value, label } (label)}
				<p class="big"><b>{value}</b> {label}</p>
			{/each}
			{#if country.since.length}
				<h3>{m.then_since()}</h3>
				{@render lines(country.since)}
			{/if}
		</section>
	</div>
	<SourceLine {sources} />
	<p class="small muted">{m.sources_note()}</p>
	<p class="links">
		<a class="btn btn-primary" href={localizeHref(`/countries/${country.slug}`)}>
			{m.then_country_page({ name })}
		</a>
		<a class="btn" href={localizeHref(`/freedom/${country.slug}`)}>
			{m.freedom_country_title({ name })}
		</a>
		<a class="btn" href={localizeHref('/then-and-now')}>{m.then_all()}</a>
	</p>
</div>

<style>
	.intro {
		margin-block: 0.5rem 2.5rem;
	}
	.two {
		display: grid;
		gap: 2.5rem 4rem;
		margin-block-end: 2rem;
	}
	.big {
		margin-block-start: 0.6rem;
	}
	.big b {
		margin-inline-end: 0.3rem;
		font: 600 1.75rem / 1.2 var(--font-display);
	}
	.none {
		margin-block-start: 0.75rem;
	}
	h3 {
		margin-block-start: 1.75rem;
	}
	ol {
		margin-block-start: 1rem;
	}
	li {
		display: grid;
		grid-template-columns: 5.5rem minmax(0, 1fr);
		gap: 1rem;
		padding-block: 0.8rem;
		border-block-start: 1px solid var(--border);
	}
	li b {
		color: var(--hue-ochre);
		line-height: 1.65;
	}
	.links {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		max-width: none;
		margin-block-start: 2rem;
	}
	@media (min-width: 800px) {
		.two {
			grid-template-columns: 1fr 1fr;
		}
	}
</style>
