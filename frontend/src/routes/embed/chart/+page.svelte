<script lang="ts">
	import ChartView from '#lib/ChartView.svelte';
	import Embedded from '#lib/Embedded.svelte';
	import { choiceParams } from '#lib/builder.ts';
	import { drawn } from '#lib/drawn.ts';

	let { data } = $props();
	const { title, note } = $derived(drawn(data.choice, data.chart));
</script>

<Embedded
	{title}
	{note}
	sources={data.chart.sources}
	path="/chart-builder?{choiceParams(data.choice)}"
>
	<ChartView choice={data.choice} chart={data.chart} />
</Embedded>
