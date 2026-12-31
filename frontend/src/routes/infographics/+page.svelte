<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.info_title()} description={m.info_intro()} listed={false} />

<section class="section">
	<div class="col">
		<h1>{m.info_title()}</h1>
		<p class="intro">{m.info_intro()}</p>
		<h2>{m.info_explainers()}</h2>
		<PictureCards guides={data.pages.explainers} under="/infographics" />
	</div>
</section>

<section class="section band">
	<div class="col">
		<h2>{m.info_countries()}</h2>
		<ul>
			{#each data.pages.countries as { slug, name, photo } (slug)}
				<li>
					<a class="card" href={localizeHref(`/countries/${slug}/infographic`)}>
						{#if photo}
							<img
								src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
								width={photo.width}
								height={photo.height}
								alt=""
								style:object-position={photo.focus}
								loading="lazy"
							/>
						{/if}
						<h3>{name}</h3>
					</a>
					{#if photo}<p class="credit muted"><PhotoCredit {photo} /></p>{/if}
				</li>
			{/each}
		</ul>
	</div>
</section>

<style>
	.intro {
		margin-block: 1rem 2.5rem;
		font-size: 1.125rem;
	}
	h2 {
		margin-block-end: 1.5rem;
	}
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(9.5rem, 100%), 1fr));
		gap: 1.5rem 1.25rem;
	}
	.card {
		display: block;
		overflow: hidden;
		color: var(--text);
	}
	.card:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
		text-decoration: none;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 4 / 3;
		object-fit: cover;
		background: var(--surface-2);
	}
	h3 {
		padding: 0.75rem 0.9rem;
		font-size: var(--fs-body);
	}
	.credit {
		padding-block-start: 0.35rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
</style>
