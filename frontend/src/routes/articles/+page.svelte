<script lang="ts">
	import JumpNav from '#lib/JumpNav.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
	const groups = $derived(
		[
			{ id: 'person', text: m.articles_people() },
			{ id: 'church', text: m.articles_churches() },
			{ id: 'event', text: m.articles_events() },
			{ id: 'document', text: m.articles_documents() },
			{ id: 'place', text: m.articles_places() },
			{ id: 'city', text: m.cities() },
			{ id: 'building', text: m.buildings() },
			{ id: 'sunday', text: m.sundays() },
			{ id: 'bible', text: m.articles_bibles() },
			{ id: 'society', text: m.articles_societies() }
		]
			.map((group) => ({ ...group, found: data.articles.filter((a) => a.kind === group.id) }))
			.filter((group) => group.found.length)
	);
</script>

<PageHead
	title={m.articles()}
	description={m.articles_intro()}
	listed={data.articles.some((a) => a.finished)}
/>

<section class="section">
	<div class="col">
		<h1>{m.articles()}</h1>
		<p class="lead">{m.articles_intro()}</p>
	</div>
</section>

<JumpNav items={groups} />

<div class="col groups">
	{#each groups as { id, text, found } (id)}
		<section {id}>
			<h2>{text}</h2>
			<PictureCards guides={found} under="/articles" />
		</section>
	{/each}
</div>

<style>
	.section {
		padding-block-end: 2rem;
	}
	.lead {
		max-width: 46rem;
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	.groups {
		display: grid;
		gap: 3.5rem;
		padding-block: 3rem 5rem;
	}
	h2 {
		margin-block-end: 1.25rem;
	}
</style>
