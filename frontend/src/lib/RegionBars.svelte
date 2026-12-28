<script lang="ts">
	import { getLocale } from '#lib/paraglide/runtime.js';
	import type { RegionsThenAndNow } from '#lib/types.ts';

	/** Two bars for each part of the world: a century ago, and now. */
	let { data, by = 'share' }: { data: RegionsThenAndNow; by?: 'share' | 'christians' } = $props();

	const number = $derived(
		by === 'share'
			? new Intl.NumberFormat(getLocale(), { maximumFractionDigits: 0 })
			: new Intl.NumberFormat(getLocale(), {
					notation: 'compact',
					compactDisplay: 'long',
					maximumSignificantDigits: 3
				})
	);
	const show = (n: number) => (by === 'share' ? `${number.format(n)}%` : number.format(n));
	// The whole world's count would leave every region's bar too short to read.
	const rows = $derived(data.regions.filter((r) => by === 'share' || r.key !== 'world'));
	const full = $derived(
		by === 'share' ? 100 : Math.max(...rows.flatMap((r) => [r.then[by], r.now[by]]))
	);
</script>

<ul>
	{#each rows as region (region.key)}
		<li>
			<b>{region.name}</b>
			{#each ['then', 'now'] as const as when (when)}
				<div>
					<span class="muted">{data[when]}</span>
					<span class="track">
						<i data-chart class={when} style:width="{(region[when][by] / full) * 100}%"></i>
					</span>
					<span class="value">{show(region[when][by])}</span>
				</div>
			{/each}
		</li>
	{/each}
</ul>

<style>
	li {
		padding-block: 0.8rem;
		border-block-start: 1px solid var(--border);
	}
	div {
		display: grid;
		grid-template-columns: 2.75rem minmax(0, 1fr) 6.5rem;
		gap: 0.6rem;
		align-items: center;
		font-size: var(--fs-small);
		line-height: 1.6;
		font-variant-numeric: tabular-nums;
	}
	i {
		display: block;
		min-width: 2px;
		height: 0.7rem;
		border-start-end-radius: 4px;
		border-end-end-radius: 4px;
	}
	.then {
		background: var(--bar);
	}
	.now {
		background: var(--bar-strong);
	}
</style>
