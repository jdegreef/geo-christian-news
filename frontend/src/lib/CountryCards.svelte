<script lang="ts">
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import { figure, type CountryCard } from '#lib/types.ts';

	/** `heading`: the level that fits the page. */
	let { countries, heading = 'h3' }: { countries: CountryCard[]; heading?: 'h2' | 'h3' } = $props();
</script>

<ul>
	{#each countries as country (country.slug)}
		{const share = $derived(figure(country.figures, 'christian_share', 2020))}
		<li class="card">
			{#if country.photo}
				<img
					src="{PHOTOS}/{country.slug}/{country.photo.file}-800.webp"
					width={country.photo.width}
					height={country.photo.height}
					alt={country.photo.alt}
					style:object-position={country.photo.focus}
					loading="lazy"
				/>
			{/if}
			<div class="words">
				<svelte:element this={heading} class="name">
					<a href={localizeHref(`/countries/${country.slug}`)}>{country.name}</a>
				</svelte:element>
				{#if country.headline}<p class="muted">{country.headline}</p>{/if}
				{#if share}
					<p class="share small">
						<span class="track"><span data-chart style:width="{share.value}%"></span></span>
						{m.christian_share_short({ share: percent(share.value), year: String(share.year) })}
					</p>
				{/if}
				{#if country.photo}
					<p class="credit muted"><PhotoCredit photo={country.photo} /></p>
				{/if}
			</div>
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(var(--card-width, 13rem), 100%), 1fr));
		gap: 1.25rem;
	}
	li {
		position: relative;
		display: flex;
		flex-direction: column;
		overflow: hidden;
		transition:
			border-color var(--duration-fast),
			box-shadow var(--duration-fast);
	}
	li:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 3 / 2;
		object-fit: cover;
		background: var(--surface-2);
	}
	.words {
		display: flex;
		flex: 1;
		flex-direction: column;
		gap: 0.4rem;
		padding: 1rem 1.25rem;
	}
	.name {
		font-size: var(--fs-h3);
		line-height: 1.3;
	}
	.name a {
		color: var(--text);
	}
	/* The whole card is the link. */
	.name a::after {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: var(--radius-card);
	}
	.name a:focus-visible {
		outline: none;
	}
	.name a:focus-visible::after {
		outline: 2px solid var(--accent);
		outline-offset: -2px;
	}
	.share {
		margin-block-start: auto;
		padding-block-start: 0.6rem;
	}
	.track {
		display: block;
		height: 6px;
		margin-block-end: 0.4rem;
		border-radius: var(--radius-pill);
		background: var(--surface-2);
		overflow: hidden;
	}
	.track span {
		display: block;
		height: 100%;
		background: var(--bar-strong);
	}
	/* Above the link that covers the card, so the credit's own links work. */
	.credit {
		position: relative;
		z-index: 1;
		align-self: start;
		font-size: var(--fs-eyebrow);
		line-height: 1.5;
	}
	/* On a phone the photo sits beside the words, so the list stays short. */
	@media (max-width: 639.98px) {
		li:has(img) {
			flex-direction: row;
		}
		img {
			flex: none;
			width: 7rem;
			height: auto;
			aspect-ratio: auto;
		}
		.words {
			padding: 1rem;
		}
	}
</style>
