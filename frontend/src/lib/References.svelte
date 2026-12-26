<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { numbered } from '#lib/references.ts';

	/** The list that the numbers in the text lead to. */
	let { references }: { references: ReturnType<typeof numbered> } = $props();
</script>

<section id="references">
	<h2>{m.history_references()}</h2>
	<p class="small muted">{m.history_references_note()}</p>
	<ol>
		{#each references.values() as { n, source } (source.key)}
			<li id="ref-{n}">
				<a class="source" href={source.url}>{source.publisher}, {source.title}</a>
			</li>
		{/each}
	</ol>
</section>

<style>
	ol {
		margin-block-start: 1rem;
		padding-inline-start: 1.75rem;
		list-style: decimal;
	}
	li {
		padding-block: 0.3rem;
		font-size: var(--fs-small);
		overflow-wrap: anywhere;
	}
	li:target {
		outline: 2px solid var(--gold);
		outline-offset: 4px;
		border-radius: var(--radius-sm);
	}
</style>
