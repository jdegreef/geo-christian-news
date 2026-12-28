<script lang="ts">
	import Embedded from '#lib/Embedded.svelte';
	import PeopleRows from '#lib/PeopleRows.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
	const set = $derived(data.set);
</script>

<Embedded
	title="{m.hundred_title()}: {set.title}, {set.year}"
	note={set.note}
	sources={set.sources}
	path="/hundred"
>
	<PeopleRows groups={set.groups} />
</Embedded>
