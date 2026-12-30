<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import map from '#lib/map.json';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { numbered } from '#lib/references.ts';
	import type { GuideMap } from '#lib/types.ts';

	/** Countries picked out on a map, close up, with all their names below it. */
	let { spot, references }: { spot: GuideMap; references: ReturnType<typeof numbered> } = $props();

	type Shape = { x: number; y: number; small: boolean; d: string };
	const shapes: Record<string, Shape | undefined> = map.countries;

	const picked = $derived(
		spot.places.flatMap(({ slug }) => {
			const shape = shapes[slug];
			return shape ? [shape] : [];
		})
	);
	const land = $derived.by(() => {
		const slugs = new Set(spot.places.map((place) => place.slug));
		const others = Object.entries(shapes).filter(([slug]) => !slugs.has(slug));
		return map.rest + others.map(([, shape]) => shape!.d).join('');
	});
	/** The part of the world around them, never too close and never past the map's edge. */
	const view = $derived.by(() => {
		const [, , WIDE, HIGH] = map.world;
		const fit = (values: number[], least: number, most: number) => {
			const [low, high] = [Math.min(...values), Math.max(...values)];
			const size = Math.min(most, Math.max(least, high - low + 1100));
			return [Math.min(Math.max(0, (low + high - size) / 2), most - size), size];
		};
		const [x, width] = fit(
			picked.map((shape) => shape.x),
			2600,
			WIDE
		);
		const [y, height] = fit(
			picked.map((shape) => shape.y),
			Math.min(HIGH, width * 0.5),
			HIGH
		);
		return [x, y, width, height];
	});
</script>

<figure class="card">
	<figcaption><b>{spot.title}</b><Cite sources={[spot.source]} {references} /></figcaption>
	<svg viewBox={view.join(' ')} aria-hidden="true">
		<path class="land" d={land} />
		<path class="place" d={picked.map((shape) => shape.d).join('')} />
		<path class="dot" d={picked.map(({ small, x, y }) => (small ? `M${x} ${y}h0` : '')).join('')} />
	</svg>
	<ul>
		{#each spot.places as { slug, name, has_page } (slug)}
			<li>
				{#if has_page}<a href={localizeHref(`/countries/${slug}`)}>{name}</a>{:else}{name}{/if}
			</li>
		{/each}
	</ul>
	<p class="muted"><a href="https://www.naturalearthdata.com/">{m.map_credit()}</a></p>
</figure>

<style>
	figure {
		margin-block-start: 1.75rem;
		padding: 1.25rem 1.5rem;
	}
	svg {
		display: block;
		width: 100%;
		max-height: 24rem;
		margin-block: 0.75rem;
		border-radius: var(--radius-card);
	}
	path {
		vector-effect: non-scaling-stroke;
		stroke-linejoin: round;
		stroke-linecap: round;
		stroke: var(--surface);
		stroke-width: 0.75px;
	}
	.land {
		fill: var(--border-strong);
		fill-opacity: 0.3;
	}
	.place {
		fill: var(--bar-strong);
	}
	.dot {
		stroke: var(--bar-strong);
		stroke-width: 8px;
	}
	ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.3rem 1rem;
		font-size: var(--fs-small);
	}
	figure p {
		margin-block-start: 0.6rem;
		font-size: var(--fs-eyebrow);
	}
</style>
