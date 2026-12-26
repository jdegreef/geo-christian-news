<script lang="ts">
	import { page } from '$app/state';
	import { cubicInOut } from 'svelte/easing';
	import { prefersReducedMotion, Tween } from 'svelte/motion';
	import Pills from '#lib/Pills.svelte';
	import map from '#lib/map.json';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { CountryCard } from '#lib/types.ts';

	let { countries }: { countries: CountryCard[] } = $props();

	type Region = keyof typeof map.views;
	const regions: [Region, () => string][] = [
		['africa', m.map_africa],
		['asia', m.map_asia],
		['europe', m.map_europe],
		['north-america', m.map_north_america],
		['south-america', m.map_south_america],
		['oceania', m.map_oceania]
	];
	const shapes: Record<
		string,
		{ region: string; x: number; y: number; small: boolean; d: string } | undefined
	> = map.countries;

	const open = $derived(
		countries.flatMap(({ slug, name }) => {
			const shape = shapes[slug];
			if (!shape) return [];
			const dot = shape.small ? `M${shape.x} ${shape.y}h0` : '';
			return [{ slug, name, ...shape, dot, href: localizeHref(`/countries/${slug}`) }];
		})
	);
	// All the other countries, drawn as one shape: nothing to open there yet.
	const closed = $derived.by(() => {
		const slugs = new Set(open.map((c) => c.slug));
		const others = Object.entries(shapes).filter(([slug]) => !slugs.has(slug));
		return map.rest + others.map(([, shape]) => shape!.d).join('');
	});

	// Only regions with a country to open.
	const shown = $derived(regions.filter(([region]) => open.some((c) => c.region === region)));
	const chosen = $derived(
		shown.find(([region]) => region === page.url.searchParams.get('map'))?.[0]
	);
	const choices = $derived([
		{ key: 'world', text: m.map_world(), href: '?', on: !chosen },
		...shown.map(([region, name]) => ({
			key: region,
			text: name(),
			href: `?map=${region}`,
			on: region === chosen
		}))
	]);

	const target = $derived(chosen ? map.views[chosen] : map.world);
	const view = Tween.of(() => target, {
		duration: () => (prefersReducedMotion.current ? 0 : 500),
		easing: cubicInOut
	});

	// Map units in one pixel, so names stay the same size however far the map is zoomed.
	let width = $state(1200);
	let height = $state(567);
	const unit = $derived(Math.max(view.current[2] / width, view.current[3] / height));

	let active = $state<string>();
</script>

{#if shown.length}
	<Pills label={m.map_choose()} items={choices} />
{/if}
<nav
	class={{ zoomed: chosen }}
	aria-label={m.map_title()}
	bind:clientWidth={width}
	bind:clientHeight={height}
>
	<svg viewBox={view.current.join(' ')}>
		<path class="closed" d={closed} />
		<!-- Wider places to tap, under the countries themselves. Where two overlap, the narrower
		     ring lies on top, so the nearer country opens. -->
		{#each [24, 16, 8] as ring (ring)}
			{#each open as country (country.slug)}
				<a href={country.href} tabindex="-1" aria-hidden="true">
					<path
						class={['reach', { small: country.small }]}
						stroke-width={ring}
						d={country.d + country.dot}
					/>
				</a>
			{/each}
		{/each}
		{#each open as country (country.slug)}
			<a
				href={country.href}
				aria-label={country.name}
				onpointerenter={() => (active = country.slug)}
				onpointerleave={() => (active = undefined)}
				onfocus={() => (active = country.slug)}
				onblur={() => (active = undefined)}
			>
				<path class="open" d={country.d} />
				{#if country.dot}<path class="dot" d={country.dot} />{/if}
			</a>
		{/each}
		{#each open as country (country.slug)}
			{#if chosen === country.region || active === country.slug}
				<text
					x={country.x}
					y={country.y}
					dy={country.small ? '-0.7em' : '0.35em'}
					font-size={13 * unit}
					stroke-width={3 * unit}
					aria-hidden="true"
				>
					{country.name}
				</text>
			{/if}
		{/each}
	</svg>
</nav>
<p class="small muted">
	<span class="key" data-chart></span>
	{m.map_key()}
	<a class="source" href="https://www.naturalearthdata.com/">{m.map_credit()}</a>
</p>

<style>
	nav {
		aspect-ratio: 9115 / 4309;
		margin-block: 1rem 0.75rem;
	}
	svg {
		display: block;
		width: 100%;
		height: 100%;
	}
	path {
		vector-effect: non-scaling-stroke;
		stroke-linejoin: round;
		stroke-linecap: round;
	}
	.closed {
		fill: var(--border);
		stroke: var(--bg);
		stroke-width: 0.75px;
	}
	.open {
		fill: var(--bar);
		/* An edge that stands out from the countries with no page yet. */
		stroke: var(--step-4);
		stroke-width: 1px;
		transition: fill var(--duration-fast);
	}
	.dot {
		stroke: var(--bar-strong);
		stroke-width: 8px;
	}
	a:hover .open {
		fill: var(--bar-strong);
	}
	a:focus {
		outline: none;
	}
	a:focus-visible .open {
		fill: var(--bar-strong);
		stroke: var(--accent);
		stroke-width: 2px;
	}
	a:focus-visible .dot {
		stroke: var(--accent);
	}
	.reach {
		display: none;
		fill: transparent;
		stroke: transparent;
		pointer-events: all;
	}
	.reach.small {
		display: inline;
	}
	text {
		fill: var(--text);
		stroke: var(--bg);
		paint-order: stroke;
		stroke-linejoin: round;
		font-family: var(--font-sans);
		font-weight: 600;
		text-anchor: middle;
		pointer-events: none;
	}
	p {
		max-width: none;
	}
	.key {
		display: inline-block;
		width: 0.8rem;
		height: 0.8rem;
		border: 1px solid var(--step-4);
		border-radius: 3px;
		background: var(--bar);
		vertical-align: -0.05rem;
	}
	/* A finger needs more room than a mouse. */
	@media (pointer: coarse) {
		.reach {
			display: inline;
		}
	}
	@media (max-width: 639.98px) {
		.zoomed {
			aspect-ratio: 1;
		}
	}
</style>
