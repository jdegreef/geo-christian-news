<script lang="ts">
	import BookList from '#lib/BookList.svelte';
	import Contents from '#lib/Contents.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
</script>

<PageHead title={m.learn_reading()} description={m.learn_reading_intro()} listed={false} />
<section class="section band">
	<div class="col">
		<p><a href={localizeHref('/learn')}>{m.learn_all()}</a></p>
		<h1>{m.learn_reading()}</h1>
		<p class="lead">{m.learn_reading_intro()}</p>
	</div>
</section>
<div class="section col layout">
	<Contents parts={data.lists.map(({ key, title }) => ({ id: key, title }))} />
	<div>
		{#each data.lists as { key, title, summary, books } (key)}
			<section id={key}>
				<h2>{title}</h2>
				<p class="muted">{summary}</p>
				<BookList {books} />
			</section>
		{/each}
	</div>
</div>

<style>
	h1 {
		margin-block: 0.75rem;
	}
	.lead {
		font-size: 1.125rem;
	}
	.layout {
		display: grid;
		gap: 2.5rem;
	}
	@media (min-width: 900px) {
		.layout {
			grid-template-columns: 14rem minmax(0, 44rem);
			gap: 4rem;
		}
	}
	section + section {
		margin-block-start: 3.25rem;
	}
	h2 + p {
		margin-block: 0.35rem 0.75rem;
	}
</style>
