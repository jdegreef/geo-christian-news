<script lang="ts">
	import Feasts from '#lib/Feasts.svelte';
	import NewsMore from '#lib/NewsMore.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { dayOf, monthName } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
	const months = $derived([
		...Map.groupBy(data.feasts, ({ start }) => monthName(dayOf(start) ?? 0))
	]);
</script>

<PageHead title={m.year_title()} description={m.year_intro()} listed={false} />
<div class="section col">
	<h1>{m.year_title()}</h1>
	<p class="muted intro">{m.year_intro()}</p>
	{#each months as [month, feasts] (month)}
		<section>
			<h2>{month}</h2>
			<Feasts {feasts} />
		</section>
	{/each}
	<p class="small muted note">{m.year_note()}</p>
</div>
<div class="band"><NewsMore /></div>

<style>
	.intro {
		margin-block-start: 0.75rem;
	}
	section {
		margin-block-start: 2.75rem;
	}
	h2 {
		margin-block-end: 0.75rem;
	}
	.note {
		margin-block-start: 2rem;
	}
</style>
