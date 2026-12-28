<script lang="ts">
	import map from '#lib/map.json';
	import type { Named } from '#lib/types.ts';

	/** The world with some countries marked. Pressing one marks it, or takes the mark away: an
	 *  extra for a mouse or a finger, as the tick boxes below the map do the same. */
	let {
		countries,
		chosen,
		label,
		toggle
	}: {
		countries: Named[];
		chosen: string[];
		label: string;
		toggle: (slug: string) => void;
	} = $props();

	const shapes: Record<string, { x: number; y: number; small: boolean; d: string } | undefined> =
		map.countries;
</script>

<!-- svelte-ignore a11y_click_events_have_key_events -->
<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
<svg viewBox={map.world.join(' ')} role="img" aria-label={label} data-chart>
	<path d={map.rest} />
	{#each countries as { slug, name } (slug)}
		{const shape = $derived(shapes[slug])}
		{#if shape}
			<g
				role="presentation"
				data-slug={slug}
				class={{ on: chosen.includes(slug) }}
				onclick={() => toggle(slug)}
			>
				<title>{name}</title>
				<path d={shape.d} />
				{#if shape.small}<path class="dot" d="M{shape.x} {shape.y}h0" />{/if}
			</g>
		{/if}
	{/each}
</svg>

<style>
	svg {
		display: block;
		width: 100%;
		aspect-ratio: 9119 / 4309;
	}
	path {
		fill: var(--shade, var(--border));
		stroke: var(--bg);
		stroke-width: 0.75px;
		stroke-linejoin: round;
		vector-effect: non-scaling-stroke;
	}
	g {
		cursor: pointer;
	}
	g:hover {
		--shade: var(--step-1);
	}
	g.on {
		--shade: var(--step-3);
	}
	.dot {
		stroke: var(--shade, var(--border-strong));
		stroke-width: 5px;
		stroke-linecap: round;
	}
	.on .dot {
		stroke-width: 9px;
	}
</style>
