<script lang="ts">
	import map from '#lib/map.json';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { project } from '#lib/project.ts';
	import type { RegionPage } from '#lib/types.ts';

	/** A region with its countries shaded. Those with a page are darker, and open. */
	let { region }: { region: RegionPage } = $props();

	type Shape = { x: number; y: number; small: boolean; d: string };
	const shapes: Record<string, Shape | undefined> = map.countries;

	const inside = $derived(
		region.places.flatMap((place) => {
			const shape = shapes[place.slug];
			if (!shape) return [];
			return [{ ...place, d: shape.d, dot: shape.small ? `M${shape.x} ${shape.y}h0` : '' }];
		})
	);
	const pages = $derived(inside.filter((place) => place.has_page));
	const others = $derived(inside.filter((place) => !place.has_page));
	const land = $derived.by(() => {
		const slugs = new Set(inside.map((place) => place.slug));
		const rest = Object.entries(shapes).filter(([slug]) => !slugs.has(slug));
		return map.rest + rest.map(([, shape]) => shape!.d).join('');
	});
	/** The box around the region. Its sides curve on this map, so their middles count too. */
	const view = $derived.by(() => {
		const [west, south, east, north] = region.view;
		const points = [
			south,
			(south + north) / 2,
			north,
			...(south < 0 && north > 0 ? [0] : [])
		].flatMap((latitude) => [project(latitude, west), project(latitude, east)]);
		const xs = points.map((p) => p.x);
		const ys = points.map((p) => p.y);
		const [left, top] = [Math.min(...xs), Math.min(...ys)];
		return [left, top, Math.max(...xs) - left, Math.max(...ys) - top];
	});
</script>

<!-- The list of countries on the page has the same links, so this is one picture to a screen reader. -->
<svg viewBox={view.join(' ')} role="img" aria-label={m.region_map({ name: region.name })}>
	<path class="land" d={land} />
	<path class="inside" d={others.map((place) => place.d).join('')} />
	<path class="dot" d={others.map((place) => place.dot).join('')} />
	{#each pages as place (place.slug)}
		<a href={localizeHref(`/countries/${place.slug}`)} tabindex="-1">
			<path class="page" d={place.d} />
			{#if place.dot}<path class="dot page" d={place.dot} />{/if}
		</a>
	{/each}
</svg>
<p class="small muted">
	{#if pages.length}<span class="key"></span> {m.region_map_key()}{/if}
	<a class="source" href="https://www.naturalearthdata.com/">{m.map_credit()}</a>
</p>

<style>
	svg {
		display: block;
		width: 100%;
		max-height: 26rem;
	}
	path {
		vector-effect: non-scaling-stroke;
		stroke-linejoin: round;
		stroke-linecap: round;
		stroke: var(--band);
		stroke-width: 0.75px;
	}
	.land {
		fill: var(--border-strong);
		fill-opacity: 0.25;
	}
	.inside {
		fill: var(--bar);
	}
	.page {
		fill: var(--bar-strong);
	}
	.dot {
		stroke: var(--bar);
		stroke-width: 7px;
	}
	.dot.page {
		stroke: var(--bar-strong);
	}
	a:hover .page {
		fill: var(--accent);
	}
	p {
		margin-block-start: 0.5rem;
	}
	.key {
		display: inline-block;
		width: 0.8rem;
		height: 0.8rem;
		border-radius: 3px;
		background: var(--bar-strong);
		vertical-align: -0.05rem;
	}
</style>
