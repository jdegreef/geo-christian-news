<script lang="ts">
	import { MEASURES } from '#lib/measures.ts';
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import type { CountryCharts, Religion } from '#lib/types.ts';

	/** A country's religions in each year, as bars of one length and a table under them. */
	let { religions }: { religions: NonNullable<CountryCharts['religions']> } = $props();

	const words: [Religion, () => string][] = [
		['christian', m.faith_christian],
		['muslim', m.faith_muslim],
		['none', m.faith_none],
		['hindu', m.faith_hindu],
		['buddhist', m.faith_buddhist]
	];
	const share = (key: Religion, year: number) =>
		religions.years[year].values[religions.names.indexOf(key)];
	const every = $derived(religions.years.map((_, i) => i));

	// One that never reaches 1% is too thin to see, so it is counted with the others.
	const rows = $derived.by(() => {
		const own = words.filter(([key]) => every.some((i) => (share(key, i) ?? 0) >= 1));
		const named = own.map(([key, name]) => ({
			key: key as string,
			name: name(),
			values: every.map((i) => share(key, i))
		}));
		const rest = every.map((i) => {
			const others = religions.names.filter((key) => !own.some(([mine]) => mine === key));
			const known = others.map((key) => share(key, i));
			return known.every((v) => v === null)
				? null
				: known.reduce((a: number, b) => a + (b ?? 0), 0);
		});
		return [...named, { key: 'other', name: m.faith_other(), values: rest }];
	});
	const show = MEASURES.christian_share.show;
</script>

<div class="bars" aria-hidden="true">
	{#each religions.years as { year }, i (year)}
		<span class="small">{year}</span>
		<div>
			{#each rows as row (row.key)}
				{#if row.values[i]}
					<i data-chart style:flex-grow={row.values[i]} style:background="var(--faith-{row.key})"
					></i>
				{/if}
			{/each}
		</div>
	{/each}
</div>
<table class="small">
	<thead>
		<tr>
			<th scope="col"><span class="unseen">{m.charts_religion()}</span></th>
			{#each religions.years as { year } (year)}<th scope="col">{year}</th>{/each}
		</tr>
	</thead>
	<tbody>
		{#each rows as row (row.key)}
			<tr>
				<th scope="row">
					<i data-chart style:background="var(--faith-{row.key})"></i>{row.name}
				</th>
				{#each row.values as value, i (i)}
					<td>{value === 0 ? percent(0) : show(value)}</td>
				{/each}
			</tr>
		{/each}
	</tbody>
</table>

<style>
	.bars {
		display: grid;
		grid-template-columns: auto 1fr;
		gap: 0.6rem 0.75rem;
		align-items: center;
		margin-block: 1rem;
		color: var(--muted);
	}
	.bars div {
		display: flex;
		gap: 2px;
	}
	.bars i {
		flex: 1 1 0;
		height: 1.6rem;
	}
	.bars i:first-child {
		border-start-start-radius: 4px;
		border-end-start-radius: 4px;
	}
	.bars i:last-child {
		border-start-end-radius: 4px;
		border-end-end-radius: 4px;
	}
	table {
		width: 100%;
		margin-block-end: 1rem;
		border-collapse: collapse;
		font-variant-numeric: tabular-nums;
	}
	th,
	td {
		padding-block: 0.35rem;
		border-block-end: 1px solid var(--border);
		text-align: end;
	}
	thead th {
		color: var(--muted);
	}
	tbody th {
		font-weight: 500;
		text-align: start;
	}
	th i {
		display: inline-block;
		width: 0.8rem;
		height: 0.8rem;
		margin-inline-end: 0.5rem;
		border-radius: 3px;
		vertical-align: -0.05rem;
	}
</style>
