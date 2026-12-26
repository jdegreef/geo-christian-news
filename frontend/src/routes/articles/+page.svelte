<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import QuestionList from '#lib/QuestionList.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
	const groups = $derived(
		[
			{ kind: 'person', title: m.articles_people() },
			{ kind: 'church', title: m.articles_churches() },
			{ kind: 'event', title: m.articles_events() }
		]
			.map((group) => ({ ...group, found: data.articles.filter((a) => a.kind === group.kind) }))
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
		{#each groups as { kind, title, found } (kind)}
			<section id={kind}>
				<h2>{title}</h2>
				<QuestionList guides={found} folder="articles" />
			</section>
		{/each}
	</div>
</section>

<style>
	.lead {
		max-width: 46rem;
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	section section {
		margin-block-start: 3.5rem;
	}
	h2 {
		margin-block-end: 1.25rem;
	}
</style>
