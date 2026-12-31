<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import { COLLECTIONS } from '#lib/collections.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import { placeName, type PlacedArticle } from '#lib/types.ts';

	let { data } = $props();
	const collection = $derived(COLLECTIONS.find((c) => c.kind === data.kind)!);
	const groups = $derived(
		(collection.groups ?? [])
			.map((group) => ({
				...group,
				// Those without a photo come last, so that they leave no gaps between the pictures.
				articles: data.articles
					.filter((a) => collection.groups?.find((g) => g.fits(a)) === group)
					.toSorted((a, b) => Number(!a.photo) - Number(!b.photo))
			}))
			.filter((group) => group.articles.length)
	);
	const others = $derived(COLLECTIONS.filter((c) => c.kind !== data.kind));
</script>

{#snippet cards(articles: PlacedArticle[], Heading: 'h2' | 'h3')}
	<ul>
		{#each articles as { key, title, summary, photo, countries } (key)}
			<li>
				{#if photo}
					<img
						src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
						width={photo.width}
						height={photo.height}
						alt={photo.alt}
						style:object-position={photo.focus}
						loading="lazy"
					/>
				{/if}
				<p class="eyebrow">
					{countries.map((c) => c.name ?? placeName(c, getLocale())).join(', ')}
				</p>
				<svelte:element this={Heading} class="title">
					<a href={localizeHref(`/articles/${key}`)}>{title}</a>
				</svelte:element>
				<p class="muted">{summary}</p>
				{#if photo}<p class="credit muted"><PhotoCredit {photo} /></p>{/if}
			</li>
		{/each}
	</ul>
{/snippet}

<PageHead
	title={collection.title()}
	description={collection.intro()}
	listed={data.articles.some((a) => a.finished)}
/>

<section class="section">
	<div class="col">
		<h1>{collection.title()}</h1>
		<p class="lead">{collection.intro()}</p>
		{#if collection.note}<p class="note small muted">{collection.note()}</p>{/if}

		{#each groups as { id, title, articles } (id)}
			<section {id} class="group">
				<h2>{title()}</h2>
				{@render cards(articles, 'h3')}
			</section>
		{:else}
			{@render cards(data.articles, 'h2')}
		{/each}

		<p class="others">
			{m.nav_see_also()}
			{#each others as { path, title }, i (path)}{i ? ', ' : ''}<a href={localizeHref(path)}>
					{title()}
				</a>{/each}
		</p>
	</div>
</section>

<style>
	.lead {
		max-width: 46rem;
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	.note {
		max-width: 46rem;
		margin-block-start: 0.5rem;
	}
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 2.75rem 2rem;
		margin-block: 2.5rem 3.5rem;
	}
	li {
		position: relative;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		margin-block-end: 1rem;
		aspect-ratio: 3 / 2;
		object-fit: cover;
		border-radius: var(--radius-card);
		background: var(--surface-2);
	}
	.eyebrow {
		color: var(--muted);
	}
	.group {
		margin-block-start: 3rem;
	}
	.title {
		margin-block: 0.25rem 0.4rem;
		font-size: var(--fs-h3);
		line-height: 1.3;
	}
	.title a {
		color: var(--text);
	}
	/* The whole card leads to the page. */
	.title a::after {
		content: '';
		position: absolute;
		inset: 0;
	}
	li:hover .title a {
		color: var(--accent);
	}
	/* Above the link that covers the card, so the credit's own links work. */
	.credit {
		position: relative;
		z-index: 1;
		width: fit-content;
		margin-block-start: 0.5rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.5;
	}
	.others a {
		text-decoration: underline;
		text-underline-offset: 0.15em;
	}
</style>
