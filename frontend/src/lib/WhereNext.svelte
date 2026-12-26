<script lang="ts">
	import CountryCards from '#lib/CountryCards.svelte';
	import Icon from '#lib/Icon.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { CountryCard, Named } from '#lib/types.ts';

	/** The end of a page about a country: the next one, its region, and the nearest ones. */
	let {
		next,
		nearest,
		region = null,
		page = ''
	}: {
		next: CountryCard | null;
		nearest: CountryCard[];
		region?: Named | null;
		/** The page under the next country's own to open, if it has it, such as "/history". */
		page?: string;
	} = $props();
</script>

{#if next}
	<section id="next" class="section">
		<div class="col">
			<div class="section-head">
				<h2>{m.next_title()}</h2>
				<p class="links">
					{#if region}
						<a class="btn" href={localizeHref(`/regions/${region.slug}`)}>
							{m.next_region({ name: region.name })}
						</a>
					{/if}
					<a class="btn btn-primary" href={localizeHref(`/countries/${next.slug}${page}`)}>
						{m.next_country({ name: next.name })}
						<Icon name="next" />
					</a>
				</p>
			</div>
			<h3>{m.next_nearest()}</h3>
			<CountryCards countries={nearest} />
		</div>
	</section>
{/if}

<style>
	.links {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
	}
	h3 {
		margin-block-end: 1rem;
	}
</style>
