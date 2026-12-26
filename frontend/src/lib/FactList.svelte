<script lang="ts" module>
	import { m } from '#lib/paraglide/messages.js';
	import type { Line } from '#lib/types.ts';

	export const withSource = ({ text, source }: Line) =>
		`${text}\n${m.source()}: ${source.publisher}, ${source.title}, ${source.url}`;
</script>

<script lang="ts">
	import CopyButton from '#lib/CopyButton.svelte';

	let {
		facts,
		linkable = false
	}: {
		facts: Line[];
		/** Give each fact an id. Only for a page with one country on it. */
		linkable?: boolean;
	} = $props();
</script>

<ul>
	{#each facts as fact, i (fact.text)}
		<li class="card" id={linkable ? `fact-${i}` : undefined}>
			<p>{fact.text}</p>
			<a class="source" href={fact.source.url}>{fact.source.publisher}, {fact.source.title}</a>
			<div><CopyButton text={withSource(fact)} label={m.copy()} /></div>
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1rem;
	}
	li {
		display: flex;
		flex-direction: column;
		align-items: start;
		gap: 0.75rem;
		padding: 1.25rem;
	}
	p {
		font: 500 1.125rem / 1.45 var(--font-display);
	}
	div {
		margin-block-start: auto;
	}
	/* The fact a search result or a shared link points at. */
	li:target {
		outline: 2px solid var(--gold);
		outline-offset: 4px;
		border-radius: var(--radius-sm);
	}
</style>
