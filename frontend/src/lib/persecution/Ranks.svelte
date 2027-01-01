<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { PersecutionProfile } from '#lib/types.ts';

	/** A country's place on the list each year. Higher up is harder. */
	let { ranks }: { ranks: PersecutionProfile['ranks'] } = $props();

	const WIDTH = 640;
	const HEIGHT = 220;
	const x = (i: number) => 40 + (i * (WIDTH - 80)) / Math.max(1, ranks.length - 1);
	const y = (rank: number) => 34 + ((rank - 1) * (HEIGHT - 80)) / 49;
	/** Lines join only years that follow each other: a year off the list leaves a gap. */
	const lines = $derived(
		ranks.slice(1).flatMap(({ rank }, i) => {
			const before = ranks[i].rank;
			return rank && before ? [{ i, from: before, to: rank }] : [];
		})
	);
</script>

<!-- The figures are also in the words beside each point, and in the list for a screen reader. -->
<svg viewBox="0 0 {WIDTH} {HEIGHT}" aria-hidden="true">
	{#each lines as { i, from, to } (i)}
		<line data-chart x1={x(i)} y1={y(from)} x2={x(i + 1)} y2={y(to)} />
	{/each}
	{#each ranks as { year, rank }, i (year)}
		{#if rank}
			<circle data-chart cx={x(i)} cy={y(rank)} r="5" />
			<text class="rank" x={x(i)} y={y(rank) - 12}>{rank}</text>
		{:else}
			<text x={x(i)} y={HEIGHT - 40}>–</text>
		{/if}
		<text x={x(i)} y={HEIGHT - 8}>{year}</text>
	{/each}
</svg>
<ul class="unseen">
	{#each ranks as { year, rank } (year)}
		<li>{year}: {rank ?? m.persecution_off_list()}</li>
	{/each}
</ul>

<style>
	svg {
		display: block;
		width: 100%;
		max-width: 46rem;
	}
	line {
		stroke: var(--bar-strong);
		stroke-width: 2.5px;
	}
	circle {
		fill: var(--bar-strong);
		stroke: var(--bg);
		stroke-width: 2px;
	}
	text {
		fill: var(--muted);
		font: 400 15px var(--font-sans);
		text-anchor: middle;
	}
	/* The drawing shrinks with the screen, so its words must grow. */
	@media (max-width: 640px) {
		text {
			font-size: 26px;
		}
	}
	.rank {
		fill: var(--text);
		font-weight: 600;
	}
</style>
