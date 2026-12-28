<script lang="ts">
	import Embedded from '#lib/Embedded.svelte';
	import RegionBars from '#lib/RegionBars.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
</script>

<Embedded
	title={m.charts_regions()}
	note={m.then_share()}
	sources={data.chart.sources}
	path="/then-and-now"
>
	<RegionBars data={data.chart} />
</Embedded>
