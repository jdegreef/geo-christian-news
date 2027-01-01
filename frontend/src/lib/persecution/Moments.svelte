<script lang="ts">
	import Linked from '#lib/Linked.svelte';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { PersecutionMoment } from '#lib/types.ts';

	/** The long history, oldest first, each line with its sources. */
	let { moments }: { moments: PersecutionMoment[] } = $props();
</script>

<ol>
	{#each moments as { year, when, place, country, text, sources } (year + when + place)}
		<li>
			<b>{when}</b>
			<div>
				<p class="eyebrow">
					{#if country}
						<a href={localizeHref(`/countries/${country}`)}>{place}</a>
					{:else}
						{place}
					{/if}
				</p>
				<p><Linked words={text} /></p>
				<p class="small">
					{#each sources as source, i (source.key)}{i ? ', ' : ''}<a
							class="source"
							href={source.url}
						>
							{source.publisher}
						</a>{/each}
				</p>
			</div>
		</li>
	{/each}
</ol>

<style>
	ol {
		max-width: 52rem;
		border-inline-start: 2px solid var(--border);
	}
	li {
		position: relative;
		display: grid;
		grid-template-columns: 8rem minmax(0, 1fr);
		gap: 0.25rem 1.25rem;
		align-items: baseline;
		padding: 0 0 2.25rem 1.75rem;
		padding-inline: 1.75rem 0;
	}
	li::before {
		content: '';
		position: absolute;
		inset-block-start: 0.45rem;
		inset-inline-start: calc(-0.35rem - 1px);
		width: 0.7rem;
		height: 0.7rem;
		border: 2px solid var(--gold);
		border-radius: 50%;
		background: var(--bg);
	}
	b {
		font: 600 1.125rem / 1.3 var(--font-display);
	}
	.eyebrow {
		color: var(--muted);
	}
	.small {
		margin-block-start: 0.35rem;
	}
	@media (max-width: 599.98px) {
		li {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>
