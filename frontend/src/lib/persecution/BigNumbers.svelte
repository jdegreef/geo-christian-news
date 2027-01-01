<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { BigNumber } from '#lib/types.ts';

	/** Large numbers, each with what it counts and who counted it. `topic`: the page behind it. */
	let { figures }: { figures: (BigNumber & { topic?: string })[] } = $props();
</script>

<ul>
	{#each figures as { n, text, source, topic } (text)}
		<li>
			<b>{n}</b>
			<p>{text}.</p>
			<p class="small muted">
				{m.source()} <a class="source" href={source.url}>{source.publisher}, {source.title}</a>
			</p>
			{#if topic}
				<a class="small more" href={localizeHref(`/persecution/${topic}`)}>
					{m.persecution_behind()}<span class="unseen"> {n}</span>
				</a>
			{/if}
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(17rem, 100%), 1fr));
		gap: 2rem 2.5rem;
	}
	li {
		padding-block-start: 1rem;
		border-block-start: 2px solid var(--gold);
	}
	b {
		display: block;
		margin-block-end: 0.4rem;
		font: 600 clamp(2rem, 4vw, 2.6rem) / 1.1 var(--font-display);
	}
	.small {
		margin-block-start: 0.5rem;
	}
	.more {
		display: inline-block;
		padding-block: 0.4rem;
		font-weight: 600;
	}
</style>
