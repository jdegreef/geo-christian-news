<script lang="ts">
	import { calendarDay, dayOf, dayName, weekdayOf } from '#lib/dates.svelte.ts';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { placeName, type Feast } from '#lib/types.ts';

	/** Days in the church's year, in the order they fall. */
	let { feasts, heading = 'h3' }: { feasts: Feast[]; heading?: 'h3' | 'h4' } = $props();
	const number = (iso: string) => dayOf(iso) ?? 0;
</script>

<ol>
	{#each feasts as feast (feast.key + feast.start)}
		<li>
			<p class="when">
				<time datetime={feast.start}>{calendarDay(number(feast.start))}</time>
				<span class="small muted">
					{#if feast.end === feast.start}
						{dayName(weekdayOf(number(feast.start)))}
					{:else}
						– <time datetime={feast.end}>{calendarDay(number(feast.end))}</time>
					{/if}
				</span>
			</p>
			<div>
				<svelte:element this={heading} class="name">{feast.name}</svelte:element>
				<p class="small muted">{feast.kept_by}</p>
				<p>{feast.text}</p>
				<p class="small more">
					{#each feast.countries as place (place.slug)}
						{#if place.name}
							<a href={localizeHref(`/countries/${place.slug}`)}>{place.name}</a>
						{:else}
							<span>{placeName(place, getLocale())}</span>
						{/if}
					{/each}
					{#each feast.sources as { key, url, publisher, title } (key)}
						<a class="source" href={url} {title}>{publisher}</a>
					{/each}
				</p>
			</div>
		</li>
	{/each}
</ol>

<style>
	ol {
		max-width: 52rem;
	}
	li {
		display: grid;
		gap: 0.4rem 1.5rem;
		padding-block: 1.15rem;
		border-block-start: 1px solid var(--border);
	}
	@media (min-width: 640px) {
		li {
			grid-template-columns: 9rem minmax(0, 1fr);
		}
	}
	.when > time {
		display: block;
		color: var(--hue-ochre);
		font: 600 1.125rem / 1.4 var(--font-display);
	}
	.name {
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
	}
	.name ~ p + p {
		margin-block-start: 0.4rem;
	}
	.more {
		display: flex;
		flex-wrap: wrap;
		gap: 0.2rem 1rem;
	}
	.more a:not(.source) {
		font-weight: 600;
	}
</style>
