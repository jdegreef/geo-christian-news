<script lang="ts">
	import { page } from '$app/state';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import type { Ranking } from '#lib/types.ts';

	let { data } = $props();

	const count = $derived(
		new Intl.NumberFormat(getLocale(), {
			notation: 'compact',
			compactDisplay: 'long',
			maximumFractionDigits: 0
		})
	);
	const plain = $derived(new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 1 }));
	/** `full`: the value of a bar that fills its row. Without one, the top country's does. */
	const kinds: Record<
		Ranking['measure'],
		{ name: () => string; note: () => string; show: (n: number) => string; full?: number }
	> = {
		christians: {
			name: m.rank_christians,
			note: m.rank_christians_note,
			show: (n) => count.format(n)
		},
		christian_growth: {
			name: m.rank_christian_growth,
			note: m.rank_christian_growth_note,
			show: (n) => m.rank_growth_value({ share: percent(n) })
		},
		christian_share: {
			name: m.rank_christian_share,
			note: m.rank_christian_share_note,
			show: percent,
			full: 100
		},
		pressure: {
			name: m.rank_pressure,
			note: m.rank_pressure_note,
			show: (n) => plain.format(n),
			full: 100
		}
	};

	const ranking = $derived(
		data.rankings.find((r) => r.measure === page.url.searchParams.get('by')) ?? data.rankings[0]
	);
	const kind = $derived(kinds[ranking.measure]);
	const full = $derived(kind.full ?? ranking.rows[0].value);
	const pills = $derived(
		data.rankings.map((r) => ({
			key: r.measure,
			text: kinds[r.measure].name(),
			href: localizeHref(`/rankings?by=${r.measure}`),
			on: r === ranking
		}))
	);
</script>

<!-- Out of search engines until the owner has seen it. -->
<PageHead title={m.rank_title()} description={m.rank_intro()} listed={false} />
<div class="section col">
	<h1>{m.rank_title()}</h1>
	<p class="muted intro">{m.rank_intro()}</p>
	<Pills label={m.rank_choose()} items={pills} />
	<h2>{kind.name()}</h2>
	<p class="muted">{kind.note()}</p>
	<ol>
		{#each ranking.rows as row (row.slug)}
			<li>
				<span class="rank">{row.rank}</span>
				<span class="name">
					{#if row.hasPage}
						<a href={localizeHref(`/countries/${row.slug}`)}>{row.name}</a>
					{:else}
						{row.name}
					{/if}
				</span>
				<span class="value">{kind.show(row.value)}</span>
				<span class="bar"><i data-chart style:width="{(row.value / full) * 100}%"></i></span>
			</li>
		{/each}
	</ol>
	<p class="small muted">
		{m.source()}:
		<a class="source" href={ranking.source.url}>
			{ranking.source.publisher}, {ranking.source.title}
		</a>
	</p>
	<p class="small muted">{m.sources_note()}</p>
</div>

<style>
	.intro {
		margin-block: 0.5rem 1.5rem;
	}
	h2 {
		margin-block: 2.5rem 0.5rem;
	}
	ol {
		max-width: 52rem;
		margin-block: 1.5rem;
	}
	li {
		display: grid;
		grid-template-columns: 2rem minmax(0, 13rem) minmax(0, 1fr) minmax(0, 6.5rem);
		grid-template-areas: 'rank name bar value';
		gap: 0.3rem 0.75rem;
		align-items: center;
		padding-block: 0.6rem;
		border-block-end: 1px solid var(--border);
	}
	.rank {
		grid-area: rank;
		color: var(--muted);
		font-variant-numeric: tabular-nums;
	}
	.name {
		grid-area: name;
		font-weight: 600;
		line-height: 1.35;
	}
	.value {
		grid-area: value;
		text-align: end;
		font-variant-numeric: tabular-nums;
	}
	.bar {
		grid-area: bar;
	}
	i {
		display: block;
		height: 0.7rem;
		border-start-end-radius: 4px;
		border-end-end-radius: 4px;
		background: var(--bar-strong);
	}
	@media (max-width: 639.98px) {
		li {
			grid-template-columns: 1.75rem minmax(0, 1fr) auto;
			grid-template-areas: 'rank name value' '. bar bar';
		}
		i {
			height: 0.45rem;
		}
	}
</style>
