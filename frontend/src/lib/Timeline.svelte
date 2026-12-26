<script lang="ts">
	import type { Moment } from '#lib/timeline.ts';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	/** Dated lines from more than one place, oldest first, each with its sources. */
	let { moments }: { moments: Moment[] } = $props();
</script>

<ol>
	{#each moments as moment (moment.text)}
		<li>
			<b>{moment.when}</b>
			<p>
				<span class="eyebrow">
					{#if moment.slug}
						<a href={localizeHref(`/countries/${moment.slug}`)}>{moment.place}</a>
					{:else}
						{moment.place}
					{/if}
				</span>
				{moment.text}
				{#each moment.sources as source, i (source.key)}{i ? ', ' : ''}<a
						class="source"
						href={source.url}
					>
						{source.publisher}
					</a>{/each}
			</p>
		</li>
	{/each}
</ol>

<style>
	ol {
		max-width: 52rem;
	}
	li {
		display: grid;
		grid-template-columns: 6.5rem minmax(0, 1fr);
		gap: 1rem;
		align-items: baseline;
		padding-block: 1rem;
		border-block-start: 1px solid var(--border);
	}
	b {
		color: var(--hue-ochre);
		font: 600 1.125rem / 1.25 var(--font-display);
	}
	.eyebrow {
		display: block;
		color: var(--muted);
	}
</style>
