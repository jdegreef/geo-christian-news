<script lang="ts">
	import { page } from '$app/state';
	import Compare from '#lib/Compare.svelte';
	import FindPills from '#lib/FindPills.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { MORE } from '#lib/nav.ts';
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import type { Figure } from '#lib/types.ts';

	/** How many countries to show before the reader has chosen any. */
	const FIRST = 5;

	let { data } = $props();
	const wanted = $derived((page.url.searchParams.get('c') ?? '').split(','));
	const picked = $derived.by(() => {
		const found = data.countries.filter((c) => wanted.includes(c.slug));
		return found.length ? found : data.countries.slice(0, FIRST);
	});
	const pills = $derived(
		data.countries.map((country) => {
			const on = picked.includes(country);
			const after = data.countries.filter((c) => (c === country ? !on : picked.includes(c)));
			return {
				key: country.slug,
				text: country.name,
				on,
				href: localizeHref(`/compare?c=${after.map((c) => c.slug).join(',')}`)
			};
		})
	);

	/** A browser does not scroll to a focused link that only the measures' names cover. */
	function showLink({ target }: FocusEvent) {
		if (target instanceof HTMLAnchorElement && target.matches(':focus-visible'))
			target.scrollIntoView({ block: 'nearest', inline: 'nearest' });
	}

	const compact = $derived(new Intl.NumberFormat(getLocale(), { notation: 'compact' }));
	const plain = $derived(new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 1 }));
	const count = (n: number) => compact.format(n);
	const decimal = (n: number) => plain.format(n);

	/** Without a year, a row shows each country's latest figure. */
	const groups: {
		name: () => string;
		rows: { measure: string; year?: number; name: () => string; show: (n: number) => string }[];
	}[] = [
		{
			name: m.group_church,
			rows: [
				{ measure: 'christians', name: m.row_christians, show: count },
				{ measure: 'weekly_churchgoers', name: m.row_churchgoers, show: percent },
				{ measure: 'christian_share', year: 2010, name: m.row_share, show: percent },
				{ measure: 'christian_share', year: 2020, name: m.row_share, show: percent },
				{ measure: 'christian_share', year: 2070, name: m.row_projection, show: percent },
				{ measure: 'muslim_share', name: m.row_muslim, show: percent },
				{ measure: 'pressure', name: m.row_pressure, show: decimal }
			]
		},
		{
			name: m.group_life,
			rows: [
				{ measure: 'population', name: m.row_population, show: count },
				{ measure: 'child_share', name: m.row_children, show: percent },
				{ measure: 'life_expectancy', name: m.row_life, show: decimal },
				{ measure: 'literacy', name: m.row_literacy, show: percent },
				{ measure: 'urban_share', name: m.row_urban, show: percent },
				{ measure: 'internet_share', name: m.row_internet, show: percent }
			]
		}
	];

	/** Every source's figure for the year: when sources disagree, all of them are shown. */
	function cell(figures: Figure[], measure: string, year?: number) {
		const all = figures.filter((f) => f.measure === measure);
		const shown = year ?? Math.max(...all.map((f) => f.year));
		return all.filter((f) => f.year === shown);
	}
</script>

<PageHead title={m.compare()} description={m.compare_intro()} listed={false} />
<section class="section">
	<div class="col">
		<h1>{m.compare()}</h1>
		<p class="muted">{m.compare_intro()}</p>
		<details class="card choose">
			<summary>
				{m.compare_choose()}
				<span class="small muted">{picked.map((c) => c.name).join(', ')}</span>
			</summary>
			<div class="list">
				<p class="small muted">{m.compare_choose_help()}</p>
				<FindPills label={m.compare_choose()} items={pills} />
			</div>
		</details>
		<Compare countries={picked} />
	</div>
</section>
<section class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2 id="side-by-side">{m.side_by_side()}</h2>
				<p class="muted">{m.side_by_side_intro()}</p>
			</div>
		</div>
		<!-- Focusable, so a keyboard can scroll it on a narrow screen. -->
		<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
		<div
			class="scroll card"
			role="region"
			aria-labelledby="side-by-side"
			tabindex="0"
			onfocusin={showLink}
		>
			<table style:min-width="{11 + picked.length * 7}rem">
				<thead>
					<tr>
						<th scope="col">{m.measure_col()}</th>
						{#each picked as country (country.slug)}
							<th scope="col">
								<a href={localizeHref(`/countries/${country.slug}`)}>{country.name}</a>
							</th>
						{/each}
					</tr>
				</thead>
				{#each groups as group, g (g)}
					<tbody>
						<tr class="group">
							<th scope="rowgroup" colspan={picked.length + 1}><span>{group.name()}</span></th>
						</tr>
						{#each group.rows as row, r (r)}
							<tr>
								<th scope="row">{row.name()}</th>
								{#each picked as country (country.slug)}
									<td>
										{#each cell(country.figures, row.measure, row.year) as f (f.source.key)}
											<a
												class="source"
												href={f.source.url}
												title="{f.source.publisher}, {f.source.title}"
											>
												{row.show(f.value)}
											</a>
											<span class="small muted">{f.year}</span>
										{:else}
											<span class="small muted">
												{row.measure === 'pressure' ? m.no_score() : m.no_figure()}
											</span>
										{/each}
									</td>
								{/each}
							</tr>
						{/each}
					</tbody>
				{/each}
			</table>
		</div>
		<p class="small muted notes">{m.note_2070()} {m.note_pressure()}</p>
		<p class="small muted">{m.sources_note()}</p>
	</div>
</section>
<section class="section">
	<div class="col">
		<h2>{m.more_ways()}</h2>
		<ul>
			{#each MORE as { path, label, intro } (path)}
				<li>
					<h3><a href={localizeHref(path)}>{label()}</a></h3>
					<p class="muted">{intro()}</p>
				</li>
			{/each}
		</ul>
	</div>
</section>

<style>
	.choose {
		margin-block: 1.75rem 2rem;
	}
	summary {
		padding: 0.75rem 1.25rem;
		font-weight: 600;
		cursor: pointer;
	}
	summary span {
		display: block;
		font-weight: 400;
	}
	.list {
		padding: 0.25rem 1.25rem 1.25rem;
	}
	.list > p {
		margin-block-end: 0.75rem;
	}
	.scroll {
		--names: min(11rem, 45vw);
		overflow-x: auto;
		/* Keeps a link from hiding behind the measures' names, with showLink. */
		scroll-padding-inline-start: var(--names);
	}
	table {
		width: 100%;
		border-collapse: separate;
		border-spacing: 0;
		font-variant-numeric: tabular-nums;
	}
	th,
	td {
		padding: 0.7rem 1rem;
		border-block-end: 1px solid var(--border);
		text-align: start;
		vertical-align: top;
	}
	tbody:last-child tr:last-child > * {
		border-block-end: 0;
	}
	/* The measure's name stays in view while the countries scroll. */
	tr > th:first-child {
		position: sticky;
		inset-inline-start: 0;
		width: var(--names);
		min-width: var(--names);
		background: var(--surface);
		font-size: var(--fs-small);
		font-weight: 600;
		line-height: 1.4;
	}
	tr.group > th:first-child {
		position: static;
		width: auto;
		background: var(--surface-2);
		color: var(--muted);
	}
	.group span {
		position: sticky;
		inset-inline-start: 1rem;
	}
	td .source {
		display: block;
		width: fit-content;
		font-size: var(--fs-body);
		color: var(--text);
	}
	.notes {
		margin-block: 1rem 0.25rem;
	}
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(18rem, 100%), 1fr));
		gap: 1.5rem 2.5rem;
		margin-block-start: 1.25rem;
	}
</style>
