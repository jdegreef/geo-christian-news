<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import { percent } from '#lib/numbers.ts';
	import { figure, type CountryCard } from '#lib/types.ts';

	let { countries, current }: { countries: CountryCard[]; current?: string } = $props();

	const measures = [
		{
			key: 'christian_share',
			year: 2020,
			name: m.measure_share,
			note: m.note_share,
			show: percent
		},
		{
			key: 'christian_share',
			year: 2070,
			name: m.measure_projection,
			note: m.note_projection,
			show: percent
		},
		{ key: 'pressure', year: 2026, name: m.measure_pressure, note: m.note_pressure, show: String }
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
			<span><i data-chart style:width="{row.figure?.value ?? 0}%"></i></span>
			<span>{row.figure ? measure.show(row.figure.value) : m.no_score()}</span>
		</li>
	{/each}
</ul>
<p class="small muted">
	{measure.note()}
	{#if source}<a class="source" href={source.url}>{source.publisher}</a>{/if}
</p>

<style>
	.pick {
		display: inline-flex;
		flex-wrap: wrap;
		gap: 0.25rem;
		margin-block-end: 1.25rem;
		padding: 0.25rem;
		border: 1px solid var(--border);
		border-radius: var(--radius-card);
		background: var(--surface-2);
	}
	button {
		min-height: 44px;
		padding: 0.4rem 0.9rem;
		border: 0;
		border-radius: var(--radius-sm);
		background: none;
		color: var(--muted);
		font: 600 var(--fs-small) / 1.4 var(--font-sans);
		cursor: pointer;
	}
	button:hover {
		color: var(--text);
	}
	button[aria-pressed='true'] {
		background: var(--surface);
		color: var(--accent);
		box-shadow: 0 0 0 1px var(--accent-soft-border);
	}
	li {
		display: grid;
		grid-template-columns: 7.5em minmax(0, 1fr) 4.8em;
		gap: 0.75rem;
		align-items: center;
		padding-block: 0.45rem;
	}
	i {
		display: block;
		height: 1.1rem;
		border-radius: var(--radius-pill);
		background: var(--bar);
	}
	.on {
		font-weight: 700;
	}
	.on i {
		background: var(--bar-strong);
	}
	li span:last-child {
		text-align: end;
		font-variant-numeric: tabular-nums;
	}
	p {
		margin-block-start: 1rem;
	}
</style>
