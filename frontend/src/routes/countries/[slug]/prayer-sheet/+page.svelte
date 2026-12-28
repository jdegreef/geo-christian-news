<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import Sheet from '#lib/Sheet.svelte';
	import { dayName } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
	const country = $derived(data.country);
	const photo = $derived(country.photos.at(0));
	const title = $derived(m.pack_week({ name: country.name }));
</script>

<PageHead {title} listed={false} />
<Sheet
	back="/countries/{country.slug}/pack"
	label={m.pack_title({ name: country.name })}
	more="/countries/{country.slug}"
>
	<header>
		<h1>{title}</h1>
		{#if photo}
			<figure>
				<img
					src="/photos/{country.slug}/{photo.file}-1600.webp"
					alt={photo.alt}
					width={photo.width}
					height={photo.height}
					style:object-position={photo.focus}
				/>
				<figcaption>{photo.caption}. <PhotoCredit {photo} /></figcaption>
			</figure>
		{/if}
	</header>
	<ol>
		{#each country.prayers as prayer (prayer.weekday)}
			<li>
				<p class="day">{dayName(prayer.weekday)}</p>
				<div>
					<h2>{prayer.title}</h2>
					<p>{prayer.text}</p>
				</div>
			</li>
		{/each}
	</ol>
</Sheet>

<style>
	header {
		display: grid;
		gap: 1.25rem;
		align-items: center;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 16 / 9;
		object-fit: cover;
		border-radius: var(--radius-sm);
	}
	figcaption {
		margin-block-start: 0.4rem;
		color: var(--muted);
		font-size: 0.75rem;
	}
	@media (min-width: 560px) {
		header {
			grid-template-columns: 1fr 1fr;
		}
	}
	ol {
		margin-block-start: 1.25rem;
	}
	li {
		display: grid;
		grid-template-columns: 7rem minmax(0, 1fr);
		gap: 1rem;
		align-items: baseline;
		padding-block: 0.8rem;
		border-block-start: 1px solid var(--border);
	}
	.day {
		color: var(--hue-ochre);
		font-weight: 600;
	}
	h2 {
		margin-block-end: 0.15rem;
		font-size: 1.125rem;
	}
	@media print {
		header {
			grid-template-columns: 1fr 78mm;
		}
		ol {
			font-size: 11pt;
		}
	}
</style>
