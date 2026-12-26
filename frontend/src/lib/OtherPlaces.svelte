<script lang="ts">
	import { isoDay } from '#lib/dates.svelte.ts';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	/** Countries with no page yet. Each opens its day in "Pray for the world". */
	let {
		label,
		places
	}: { label: string; places: { slug: string; name: string; day: number | null }[] } = $props();
</script>

{#if places.length}
	<p class="small muted">{label}</p>
	<ul>
		{#each places as place (place.slug)}
			<li>
				{#if place.day}
					<a href={localizeHref(`/pray?day=${isoDay(place.day)}`)}>{place.name}</a>
				{:else}
					{place.name}
				{/if}
			</li>
		{/each}
	</ul>
{/if}

<style>
	ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0 1.1rem;
	}
	li {
		font-size: var(--fs-small);
	}
	/* Tall enough for a finger. */
	a {
		display: inline-block;
		padding-block: 0.4rem;
	}
</style>
