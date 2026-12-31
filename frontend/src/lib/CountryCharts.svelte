<script lang="ts">
	import AgeBars from '#lib/AgeBars.svelte';
	import LineChart from '#lib/LineChart.svelte';
	import PlaceBars from '#lib/PlaceBars.svelte';
	import ReligionBars from '#lib/ReligionBars.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import Switch from '#lib/Switch.svelte';
	import { chartHref } from '#lib/builder.ts';
	import { hasSection } from '#lib/languages.ts';
	import { MEASURES } from '#lib/measures.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale } from '#lib/paraglide/runtime.js';
	import type { CountryCharts } from '#lib/types.ts';

	/** A country's religions, ages, neighbours and last 60 years, drawn. */
	let { charts }: { charts: CountryCharts } = $props();

	const { name, slug, religions, ages } = $derived(charts);
	const named = (measures: Record<string, unknown>) =>
		Object.keys(measures).map((key) => ({ key, text: MEASURES[key].name() }));

	// With one neighbour or none there is little to compare.
	const beside = $derived(
		Object.fromEntries(Object.entries(charts.neighbours).filter(([, { rows }]) => rows.length > 2))
	);
	let besideChosen = $state('');
	const besideKey = $derived(besideChosen in beside ? besideChosen : Object.keys(beside)[0]);
	let sinceChosen = $state('');
	const sinceKey = $derived(
		sinceChosen in charts.since ? sinceChosen : Object.keys(charts.since)[0]
	);

	const young = (side: Record<'men' | 'women', number[]>) =>
		Math.round([...side.men.slice(0, 3), ...side.women.slice(0, 3)].reduce((a, b) => a + b, 0));
	const builder = $derived(hasSection('/chart-builder', getLocale()));
</script>

<div class="charts">
	{#if religions}
		<section class="card">
			<h3>{m.charts_religions({ name })}</h3>
			<ReligionBars {religions} />
			<p class="small muted">{m.charts_projection()}</p>
			<SourceLine sources={religions.sources} />
		</section>
	{/if}
	{#if ages}
		<section class="card">
			<h3>{m.charts_ages({ name, year: String(ages.year) })}</h3>
			<p>{m.charts_young({ n: young(ages), world: young(ages.world) })}</p>
			<AgeBars {ages} />
			<SourceLine sources={ages.sources} />
		</section>
	{/if}
	{#if besideKey}
		{const { rows, sources } = $derived(beside[besideKey])}
		<section class="card">
			<h3>{m.charts_neighbours({ name })}</h3>
			<Switch
				label={m.choose_measure()}
				items={named(beside)}
				bind:chosen={() => besideKey, (key) => (besideChosen = key)}
			/>
			<PlaceBars
				rows={rows.map((row) => ({ ...row, note: String(row.year) }))}
				show={MEASURES[besideKey].show}
				current={slug}
			/>
			<SourceLine {sources} />
		</section>
	{/if}
	{#if sinceKey}
		{const { country, world, sources } = $derived(charts.since[sinceKey])}
		{const show = $derived(MEASURES[sinceKey].show)}
		<section class="card">
			<h3>{m.charts_since({ name, year: String(country[0].year) })}</h3>
			<Switch
				label={m.choose_measure()}
				items={named(charts.since)}
				bind:chosen={() => sinceKey, (key) => (sinceChosen = key)}
			/>
			<!-- The world has so many more people that a country's line beside it would lie flat. -->
			<LineChart
				lines={[
					{ name, color: 1, points: country },
					...(world.length && sinceKey !== 'population'
						? [{ name: m.map_world(), color: 0, points: world }]
						: [])
				]}
				{show}
				lifted={MEASURES[sinceKey].lifted}
				label={m.charts_from_to({
					name,
					measure: MEASURES[sinceKey].name(),
					from: show(country[0].value),
					first: String(country[0].year),
					to: show(country.at(-1)!.value),
					last: String(country.at(-1)!.year)
				})}
			/>
			<SourceLine {sources} />
			{#if builder}
				<p class="small">
					<a href={chartHref({ measure: sinceKey, places: [slug], world: true, view: 'time' })}>
						{m.charts_change()}
					</a>
				</p>
			{/if}
		</section>
	{/if}
</div>

<style>
	.charts {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(28rem, 100%), 1fr));
		gap: 1.5rem;
		margin-block-start: 2.5rem;
	}
	section {
		min-width: 0;
		padding: clamp(1.1rem, 2.5vw, 1.75rem);
	}
	h3 + p {
		margin-block-start: 0.4rem;
	}
	section > :global(p:last-child) {
		margin-block-start: 0.75rem;
	}
</style>
