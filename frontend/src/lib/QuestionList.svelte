<script lang="ts">
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { ArticleCard, GuideCard } from '#lib/types.ts';

	/** Big questions, each with its short answer, or articles, each with its summary. */
	let {
		guides,
		folder = 'guides'
	}: { guides: (GuideCard | ArticleCard)[]; folder?: 'guides' | 'articles' } = $props();
</script>

<ul>
	{#each guides as { key, title, summary } (key)}
		<li>
			<h3><a href={localizeHref(`/${folder}/${key}`)}>{title}</a></h3>
			<p class="muted">{summary}</p>
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(22rem, 100%), 1fr));
		column-gap: 3rem;
	}
	li {
		position: relative;
		padding-block: 1.4rem;
		border-block-start: 1px solid var(--border);
	}
	a {
		color: var(--text);
	}
	/* The whole row leads to the answer. */
	a::after {
		content: '';
		position: absolute;
		inset: 0;
	}
	li:hover a {
		color: var(--accent);
	}
	p {
		margin-block-start: 0.35rem;
	}
</style>
