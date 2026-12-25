<script lang="ts">
	import Compare from '#lib/Compare.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { figure } from '#lib/types.ts';

	let { data } = $props();
	const compact = $derived(new Intl.NumberFormat(getLocale(), { notation: 'compact' }));
	const columns = [
		{
			measure: 'christians',
			year: 2020,
			name: () => m.christians({ year: '2020' }),
			show: (n: number) => compact.format(n)
		},
		{ measure: 'christian_share', year: 2020, name: m.measure_share, show: (n: number) => `${n}%` },
		{
			measure: 'christian_share',
			year: 2070,
			name: m.measure_projection,
			show: (n: number) => `${n}%`
		},
		{ measure: 'pressure', year: 2026, name: m.measure_pressure, show: (n: number) => `${n}/100` }
	];
</script>

<PageHead
	title={m.compare()}
	description={m.compare_intro()}
	listed={data.countries.some((c) => c.finished)}
/>
<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h1>{m.compare()}</h1>
				<p class="muted">{m.compare_intro()}</p>
			</div>
		</div>
		<Compare countries={data.countries} />
	</div>
</section>
<section class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2 id="every-number">{m.all_numbers()}</h2>
				<p class="muted">{m.all_numbers_intro()}</p>
			</div>
		</div>
		<!-- Focusable, so a keyboard can scroll it on a narrow screen. -->
		<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
		<div class="scroll card" role="region" aria-labelledby="every-number" tabindex="0">
			<table>
				<thead>
					<tr>
						<th scope="col">{m.country()}</th>
						{#each columns as column, i (i)}<th scope="col">{column.name()}</th>{/each}
					</tr>
				</thead>
				<tbody>
					{#each data.countries as country (country.slug)}
						<tr>
							<th scope="row">
								<a href={localizeHref(`/countries/${country.slug}`)}>{country.name}</a>
							</th>
							{#each columns as column, i (i)}
								{const found = $derived(figure(country.figures, column.measure, column.year))}
								<td>
									{#if found}
										<a class="source" href={found.source.url} title={found.source.publisher}>
											{column.show(found.value)}
										</a>
									{:else}
										<span class="small muted">
											{column.measure === 'pressure' ? m.no_score() : m.no_figure()}
										</span>
									{/if}
								</td>
							{/each}
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	</div>
</section>

<style>
	.scroll {
		overflow-x: auto;
	}
	table {
		width: 100%;
		min-width: 44rem;
		border-collapse: collapse;
		font-variant-numeric: tabular-nums;
	}
	th,
	td {
		padding: 0.8rem 1rem;
		border-block-end: 1px solid var(--border);
		text-align: start;
	}
	tbody tr:last-child > * {
		border-block-end: 0;
	}
	thead th {
		color: var(--muted);
		font-size: var(--fs-small);
		font-weight: 600;
		line-height: 1.4;
		vertical-align: bottom;
	}
	td .source {
		font-size: var(--fs-body);
		color: var(--text);
	}
</style>
