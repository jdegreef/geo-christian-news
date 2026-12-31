<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PhotoWall from '#lib/PhotoWall.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { src, srcset, wallHref } from '#lib/photos.ts';

	let { data } = $props();
	const photo = $derived(data.photo);
	const country = $derived(photo.country);
</script>

<PageHead title={photo.caption} description={photo.alt} listed={false} {photo} />

<article class="col">
	<img
		src={src(photo, 1600)}
		srcset={srcset(photo)}
		sizes="(min-width: 76rem) 73rem, 100vw"
		width={photo.width}
		height={photo.height}
		alt={photo.alt}
	/>
	<h1>{photo.caption}</h1>
	<p class="muted"><PhotoCredit {photo} /></p>
	<p class="links">
		<a class="btn" href={wallHref({})}>{m.photos_back()}</a>
		{#if country?.has_page}
			<a class="btn" href={localizeHref(`/countries/${country.slug}`)}>
				{m.photos_country({ country: country.name })}
			</a>
		{/if}
	</p>
</article>

{#if country && data.more.length}
	<section>
		<div class="section-head col">
			<h2>{m.photos_from({ place: country.name })}</h2>
			<a href={wallHref({ place: country.slug })}>{m.photos_all()}</a>
		</div>
		<PhotoWall photos={data.more} />
	</section>
{/if}

<style>
	article {
		display: grid;
		justify-items: center;
		gap: 0.75rem;
		padding-block: 1.5rem 3.5rem;
		text-align: center;
	}
	img {
		width: auto;
		height: auto;
		max-width: 100%;
		max-height: 78svh;
		border-radius: var(--radius-card);
	}
	h1 {
		margin-block-start: 0.75rem;
		font-size: var(--fs-h1);
	}
	.links {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		gap: 0.75rem;
		margin-block-start: 0.5rem;
	}
</style>
