<script lang="ts">
	import type { Choice } from '#lib/builder.ts';
	import LineChart from '#lib/LineChart.svelte';
	import PlaceBars from '#lib/PlaceBars.svelte';
	import { drawn } from '#lib/drawn.ts';
	import type { ChartData } from '#lib/types.ts';

	/** The chart a reader made, as bars for the newest figures or as lines over time. */
	let { choice, chart }: { choice: Choice; chart: ChartData } = $props();
	const it = $derived(drawn(choice, chart));
</script>

{#if it.time}
	<LineChart lines={it.lines} show={it.show} lifted={it.lifted} label={it.title} tall />
{:else}
	<PlaceBars rows={it.rows} show={it.show} />
{/if}
