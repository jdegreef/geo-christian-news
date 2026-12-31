<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import Linked from '#lib/Linked.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PhotoViewer from '#lib/PhotoViewer.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import References from '#lib/References.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { photoHref, src, srcset } from '#lib/photos.ts';
	import { numbered } from '#lib/references.ts';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const essay = $derived(data.essay);
	const photos = $derived(essay.pictures.map(({ photo }) => photo));
	const references = $derived(numbered(essay.pictures.flatMap(({ sources }) => sources)));

	/** The place of the picture that is open on the whole screen, or -1. */
	let open = $state(-1);
	const at = (place: number) => photos[(place + photos.length) % photos.length];
	function onclick(event: MouseEvent, place: number) {
		if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
		event.preventDefault();
		open = place;
	}
</script>

<PageHead
	title={essay.title}
	description={essay.summary}
	listed={essay.finished}
	photo={essay.photo}
/>

{#if essay.photo}
	<PhotoHero photos={[essay.photo]} folder="{PHOTOS}/{essay.photo.folder}">
		<p class="eyebrow">{m.essays_title()}</p>
		<h1>{essay.title}</h1>
		<p class="lead">{essay.summary}</p>
	</PhotoHero>
{/if}

<ol>
	{#each essay.pictures as { title, text, sources, photo }, i (photo.file)}
		<li id="picture-{i + 1}">
			<!-- With scripts the photo opens on the whole screen; without them, on its own page. -->
			<a class="photo" href={photoHref(photo)} onclick={(event) => onclick(event, i)}>
				<img
					src={src(photo, 1600)}
					srcset={srcset(photo)}
					sizes="(min-width: 1200px) 1120px, 100vw"
					width={photo.width}
					height={photo.height}
					style:--shape={photo.width / photo.height}
					alt={photo.alt}
					loading="lazy"
				/>
			</a>
			<div class="words">
				<p class="eyebrow">{m.photo_count({ n: i + 1, total: photos.length })}</p>
				<h2>{title}</h2>
				<p class="text"><Linked words={text} /><Cite {sources} {references} /></p>
				<p class="credit muted">
					{photo.caption}. <PhotoCredit {photo} />
					{#if photo.country}
						<br /><a href={localizeHref(`/countries/${photo.country.slug}`)}>
							{m.photos_country({ country: photo.country.name })}
						</a>
					{/if}
				</p>
			</div>
		</li>
	{/each}
</ol>

<PhotoViewer
	photo={open < 0 ? undefined : photos[open]}
	place={open + 1}
	total={photos.length}
	before={open < 0 ? undefined : at(open - 1)}
	after={open < 0 ? undefined : at(open + 1)}
	onmove={(by) => (open = (open + by + photos.length) % photos.length)}
	onclose={() => (open = -1)}
/>

<div class="section col"><References {references} /></div>

<section class="section band">
	<div class="col">
		<div class="section-head"><h2>{m.essays_all()}</h2></div>
		<PictureCards guides={data.others} under="/photo-essays" />
	</div>
</section>

<style>
	ol {
		display: grid;
		gap: clamp(3rem, 8vw, 5.5rem);
		margin: 0;
		padding: clamp(2.5rem, 7vw, 4.5rem) 0;
		list-style: none;
	}
	li {
		display: grid;
		justify-items: center;
		gap: 1.25rem;
		min-width: 0;
		scroll-margin-block-start: 5rem;
	}
	/* The photo keeps its shape: a wide one fills the screen's width, a tall one its height. Its
	   size is known before it arrives, so the page does not jump. */
	img {
		display: block;
		width: min(100vw, 1120px, 86vh * var(--shape));
		height: auto;
		aspect-ratio: var(--shape);
	}
	.words {
		width: 100%;
		max-width: 42rem;
		padding-inline: 1.25rem;
	}
	h2 {
		margin-block: 0.35rem 0.6rem;
	}
	.text {
		font-size: 1.0625rem;
		line-height: 1.75;
	}
	.credit {
		margin-block-start: 0.75rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.6;
	}
	.credit a {
		color: inherit;
		text-decoration: underline;
		text-underline-offset: 3px;
	}
	@media (min-width: 1200px) {
		img {
			border-radius: var(--radius-card);
		}
	}
</style>
