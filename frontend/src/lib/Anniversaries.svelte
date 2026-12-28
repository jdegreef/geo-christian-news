<script lang="ts">
	import Linked from '#lib/Linked.svelte';
	import { calendarDay, dayOf } from '#lib/dates.svelte.ts';
	import type { Anniversary } from '#lib/types.ts';

	/** What happened on a day, or on several if `dated`, each with its sources. */
	let { events, dated = false }: { events: Anniversary[]; dated?: boolean } = $props();
</script>

<ul class={{ dated }}>
	{#each events as { date, year, text, sources }, i (i)}
		<li>
			<p class="when">
				{#if dated}
					<span class="small muted">
						{events[i - 1]?.date === date ? '' : calendarDay(dayOf(date) ?? 0)}
					</span>
				{/if}
				<b>{year}</b>
			</p>
			<p>
				<Linked words={text} />
				<span class="sources">
					{#each sources as { key, url, publisher }, n (key)}{n ? ', ' : ''}<a
							class="source"
							href={url}
						>
							{publisher}
						</a>{/each}
				</span>
			</p>
		</li>
	{/each}
</ul>

<style>
	ul {
		max-width: 52rem;
	}
	li {
		display: grid;
		grid-template-columns: 5rem minmax(0, 1fr);
		gap: 0.25rem 1rem;
		align-items: baseline;
		padding-block: 1rem;
		border-block-start: 1px solid var(--border);
	}
	b {
		color: var(--hue-ochre);
		font: 600 1.25rem / 1.25 var(--font-display);
	}
	.when > span {
		display: block;
	}
	.sources {
		display: block;
	}
	/* Room for the longest day, “September 30”, on one line. */
	.dated li {
		grid-template-columns: 6rem minmax(0, 1fr);
	}
	@media (min-width: 640px) {
		.dated li {
			grid-template-columns: 12rem minmax(0, 1fr);
		}
		.dated .when {
			display: grid;
			grid-template-columns: 1fr 3.5rem;
			align-items: baseline;
			gap: 0.5rem;
		}
	}
</style>
