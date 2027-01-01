<script lang="ts">
	import NeedsMap from '#lib/NeedsMap.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import type { PersecutionCountries } from '#lib/types.ts';
	import { LEGEND, scoreStep } from './score.ts';

	/** The 50 countries on Open Doors' list, shaded by their score. */
	let { countries }: { countries: PersecutionCountries['countries'] } = $props();
	const places = $derived(
		countries.map(({ slug, name, score }) => ({
			slug,
			name,
			step: scoreStep(score),
			text: m.persecution_score({ n: score })
		}))
	);
</script>

<NeedsMap {places} label={m.persecution_map()} hint={m.persecution_map_hint()} />
<ul class="small">
	{#each LEGEND as { step, text } (step)}
		<li><i data-chart data-step={step}></i>{text()}</li>
	{/each}
</ul>

<style>
	ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.4rem 1.5rem;
		margin-block: 0.75rem 1.25rem;
	}
	i {
		display: inline-block;
		width: 0.9rem;
		height: 0.9rem;
		margin-inline-end: 0.5rem;
		border-radius: 3px;
		vertical-align: -0.1rem;
	}
	i[data-step='1'] {
		background: var(--step-1);
	}
	i[data-step='2'] {
		background: var(--step-2);
	}
	i[data-step='3'] {
		background: var(--step-3);
	}
	i[data-step='4'] {
		background: var(--step-4);
	}
</style>
