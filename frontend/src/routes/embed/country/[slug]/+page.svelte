<script lang="ts">
	import Embedded from '#lib/Embedded.svelte';
	import HundredPeople from '#lib/HundredPeople.svelte';

	let { data } = $props();
</script>

<Embedded title={data.name} sources={data.sources} path="/countries/{data.slug}">
	<div><HundredPeople name={data.name} christian={data.christian} muslim={data.muslim} /></div>
</Embedded>

<style>
	div {
		max-width: 22rem;
	}
</style>
