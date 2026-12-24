<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import { figure, type CountryCard } from '#lib/types.ts';

	let { countries, current }: { countries: CountryCard[]; current?: string } = $props();

	const measures = [
		{ key: 'christian_share', year: 2020, name: m.measure_share, note: m.note_share, unit: '%' },
		{
			key: 'christian_share',
			year: 2070,
			name: m.measure_projection,
			note: m.note_projection,
			unit: '%'
		},
		{ key: 'pressure', year: 2026, name: m.measure_pressure, note: m.note_pressure, unit: '' }
	];
	let chosen = $state(0);
	const measure = $derived(measures[chosen]);
	const rows = $derived(
		countries
			.map((c) => ({ ...c, figure: figure(c.figures, measure.key, measure.year) }))
			.sort((a, b) => (b.figure?.value ?? -1) - (a.figure?.value ?? -1))
	);
	const source = $derived(rows.find((r) => r.figure)?.figure?.source);
</script>

<div class="pick" role="group" aria-label={m.choose_measure()}>
	{#each measures as option, i (i)}
		<button aria-pressed={i === chosen} onclick={() => (chosen = i)}>{option.name()}</button>
	{/each}
</div>
<ul>
	{#each rows as row (row.slug)}
		<li class={{ on: row.slug === current }}>
			<span>{row.name}</span>
			<span><i style:width="{row.figure?.value ?? 0}%"></i></span>
			<span>{row.figure ? `${row.figure.value}${measure.unit}` : m.no_score()}</span>
		</li>
	{/each}
</ul>
<p>
	{measure.note()}
	{#if source}<a href={source.url}>{source.publisher}</a>{/if}
</p>

<style>
	.pick {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
		margin-block-end: 20px;
	}
	li {
		display: grid;
		grid-template-columns: 7em minmax(0, 1fr) 4.6em;
		gap: 12px;
		align-items: center;
		padding-block: 7px;
	}
	i {
		display: block;
		height: 22px;
		background: var(--mid);
	}
	.on {
		font-weight: 700;
	}
	.on i {
		background: var(--hot);
	}
	li span:last-child {
		text-align: end;
		font-variant-numeric: tabular-nums;
	}
	p {
		margin-block-start: 18px;
	}
</style>
