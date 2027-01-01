<script lang="ts">
	import { page } from '$app/state';
	import NeedsMap from '#lib/NeedsMap.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import map from '#lib/map.json';
	import { LAYERS, NEEDS, need, read, step, STEPS, type Layer, type Reading } from '#lib/needs.ts';
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	/** How many countries to list before the rest are folded away. */
	const FIRST = 15;

	let { data } = $props();
	const layer = $derived<Layer>(
		LAYERS.find((l) => l === page.url.searchParams.get('show')) ?? 'together'
	);
	const texts: Record<Layer, { name: () => string; note: () => string }> = {
		together: { name: m.needs_together, note: m.needs_together_note },
		poverty: { name: m.needs_poverty, note: m.needs_poverty_note },
		literacy: { name: m.needs_literacy, note: m.needs_literacy_note },
		internet_share: { name: m.needs_internet_share, note: m.needs_internet_share_note },
		people_per_priest: { name: m.needs_people_per_priest, note: m.needs_people_per_priest_note }
	};
	const continents: [string, () => string][] = [
		['africa', m.map_africa],
		['america', m.needs_america],
		['asia', m.map_asia],
		['europe', m.map_europe],
		['oceania', m.map_oceania]
	];
	const pills = $derived(
		LAYERS.map((l) => ({
			key: l,
			text: texts[l].name(),
			href: localizeHref(l === 'together' ? '/needs' : `/needs?show=${l}`),
			on: l === layer
		}))
	);

	const plain = $derived(new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 1 }));
	const counts = [m.needs_none, m.needs_one, m.needs_two, m.needs_three];
	const amount = (n: number) => (layer === 'people_per_priest' ? plain.format(n) : percent(n));
	function say(reading: Reading | undefined) {
		if (!reading) return m.needs_unknown();
		if (layer === 'together') {
			const text = counts[reading.value]();
			return reading.atLeast ? m.needs_at_least({ n: text.toLowerCase() }) : text;
		}
		if (layer === 'people_per_priest') return m.needs_people({ n: plain.format(reading.value) });
		return `${percent(reading.value)}, ${reading.year}`;
	}

	const regionOf = (slug: string) =>
		(map.countries as Record<string, { region: string } | undefined>)[slug]?.region.replace(
			/^(north|south)-/,
			''
		) ?? '';
	const readings = $derived(
		data.places.map((place) => ({
			...place,
			reading: read(layer, place.figures, data.regions[regionOf(place.slug)])
		}))
	);
	const onMap = $derived(
		readings.map(({ slug, name, reading }) => ({
			slug,
			name,
			step: reading && step(layer, reading.value),
			text: say(reading)
		}))
	);
	const ranked = $derived(
		readings
			.flatMap(({ reading, ...place }) => (reading ? [{ ...place, reading }] : []))
			.sort((a, b) => b.reading.value - a.reading.value)
	);
	const allThree = $derived(ranked.filter((p) => p.reading.value === 3));

	const legend = $derived.by(() => {
		if (layer === 'together') return counts.map((text) => text());
		const [a, b, c] = STEPS[layer].map(amount);
		return [
			m.needs_under({ n: a }),
			m.needs_from_to({ from: a, to: b }),
			m.needs_from_to({ from: b, to: c }),
			m.needs_over({ n: c })
		];
	});
	const sources = $derived(
		(layer === 'together' ? NEEDS : [layer]).map((measure) => data.sources[measure])
	);
</script>

{#snippet country(place: { slug: string; name: string; hasPage: boolean })}
	{#if place.hasPage}
		<a href={localizeHref(`/countries/${place.slug}`)}>{place.name}</a>
	{:else}
		{place.name}
	{/if}
{/snippet}

{#snippet table(rows: typeof ranked)}
	<table>
		<thead>
			<tr>
				<th scope="col">{m.country()}</th>
				<th scope="col">{texts[layer].name()}</th>
				<th scope="col">{m.needs_year()}</th>
			</tr>
		</thead>
		<tbody>
			{#each rows as row (row.slug)}
				<tr>
					<th scope="row">{@render country(row)}</th>
					<td>{percent(row.reading.value)}</td>
					<td class="muted">{row.reading.year}</td>
				</tr>
			{/each}
		</tbody>
	</table>
{/snippet}

<!-- Out of search engines until the owner has seen it. -->
<PageHead title={m.needs_title()} description={m.needs_intro()} listed={false} />
<div class="section col">
	<h1>{m.needs_title()}</h1>
	<p class="muted intro">{m.needs_intro()}</p>
	<Pills label={m.needs_choose()} items={pills} />
	<p class="note">{texts[layer].note()}</p>
	<NeedsMap places={onMap} label="{m.map_title()}: {texts[layer].name()}" hint={m.needs_hint()} />
	<ul class="legend small">
		{#each legend as text, i (i)}
			<li><i data-chart style:background="var(--step-{i + 1})"></i>{text}</li>
		{/each}
		<li><i data-chart style:background="var(--border)"></i>{m.needs_unknown()}</li>
	</ul>
	<p class="small muted">
		{m.source()}
		{#each sources as source, i (source.key)}
			{i ? '; ' : ''}<a class="source" href={source.url}>{source.publisher}, {source.title}</a>
		{/each}.
		<a class="source" href="https://www.naturalearthdata.com/">{m.map_credit()}</a>
	</p>

	{#if layer === 'together'}
		<h2>{m.needs_all_three()}</h2>
		<p class="small muted">{m.needs_old()}</p>
		<!-- Focusable, so a keyboard can scroll it on a narrow screen. -->
		<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
		<div class="scroll" role="region" aria-label={m.needs_all_three()} tabindex="0">
			<table>
				<thead>
					<tr>
						<th scope="col">{m.country()}</th>
						{#each NEEDS as measure (measure)}<th scope="col">{texts[measure].name()}</th>{/each}
					</tr>
				</thead>
				<tbody>
					{#each allThree as row (row.slug)}
						<tr>
							<th scope="row">{@render country(row)}</th>
							{#each NEEDS as measure (measure)}
								{const f = $derived(need(row.figures, measure))}
								<td>
									{#if f}{percent(f.value)} <span class="small muted">{f.year}</span>{/if}
								</td>
							{/each}
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
		<details>
			<summary>{m.needs_every()}</summary>
			<table>
				<thead>
					<tr>
						<th scope="col">{m.country()}</th>
						<th scope="col">{texts.together.name()}</th>
					</tr>
				</thead>
				<tbody>
					{#each onMap as row (row.slug)}
						<tr>
							<th scope="row">{row.name}</th>
							<td>{row.text}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</details>
	{:else if layer === 'people_per_priest'}
		<h2>{m.needs_by_continent()}</h2>
		<table>
			<tbody>
				{#each continents as [key, name] (key)}
					<tr>
						<th scope="row">{name()}</th>
						<td>{m.needs_people({ n: plain.format(data.regions[key].value) })}</td>
						<td class="muted">{data.regions[key].year}</td>
					</tr>
				{/each}
			</tbody>
		</table>
	{:else}
		<h2>{m.needs_highest()}</h2>
		<p class="small muted">{m.needs_old()}</p>
		{@render table(ranked.slice(0, FIRST))}
		<details>
			<summary>{m.needs_rest({ n: ranked.length - FIRST })}</summary>
			{@render table(ranked.slice(FIRST))}
		</details>
	{/if}

	<h2>{m.needs_gaps_title()}</h2>
	<p>{m.needs_gaps()}</p>
</div>

<style>
	.intro {
		margin-block: 0.5rem 1.5rem;
	}
	.note {
		margin-block-start: 1.25rem;
	}
	.legend {
		display: flex;
		flex-wrap: wrap;
		gap: 0.35rem 1.25rem;
		margin-block: 0.75rem;
	}
	.legend i {
		display: inline-block;
		width: 0.85rem;
		height: 0.85rem;
		margin-inline-end: 0.4rem;
		border-radius: 3px;
		vertical-align: -0.08rem;
	}
	h2 {
		margin-block: 2.75rem 0.5rem;
	}
	.scroll {
		overflow-x: auto;
	}
	.scroll table {
		max-width: none;
	}
	table {
		width: 100%;
		max-width: 46rem;
		margin-block-start: 1rem;
		border-collapse: collapse;
		font-variant-numeric: tabular-nums;
	}
	th,
	td {
		padding-block: 0.6rem;
		padding-inline-end: 1rem;
		border-block-end: 1px solid var(--border);
		text-align: start;
	}
	thead th {
		font-size: var(--fs-small);
		color: var(--muted);
	}
	summary {
		padding-block: 0.9rem;
		font-weight: 600;
		color: var(--accent);
		cursor: pointer;
	}
</style>
