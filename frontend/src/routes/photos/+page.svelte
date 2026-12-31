<script lang="ts">
	import { onMount, tick, untrack } from 'svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoAlbums from '#lib/PhotoAlbums.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PhotoWall from '#lib/PhotoWall.svelte';
	import Pills from '#lib/Pills.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { wallHref } from '#lib/photos.ts';
	import { PHOTOS } from '#lib/site.ts';
	import type { WallPhoto } from '#lib/types.ts';

	let { data } = $props();
	const gallery = $derived(data.gallery);

	const countries = $derived(gallery.regions.flatMap((region) => region.countries));
	const albumName = $derived(gallery.albums.find(({ slug }) => slug === data.album)?.name);
	const placeName = $derived(
		[...gallery.regions, ...countries].find(({ slug }) => slug === data.place)?.name
	);
	const title = $derived(
		albumName && placeName
			? `${albumName}: ${placeName}`
			: (albumName ?? (placeName ? m.photos_from({ place: placeName }) : m.nav_photos()))
	);
	const albums = $derived(gallery.albums.filter(({ count }) => count));
	const pills = $derived([
		{ key: '', text: m.photos_all(), href: wallHref({ place: data.place }), on: !data.album },
		...albums.map(({ slug, name }) => ({
			key: slug,
			text: name,
			href: wallHref({ album: slug, place: data.place }),
			on: slug === data.album
		}))
	]);

	// The wall grows as the reader nears its end. After a few times it waits for the button, so
	// the footer can be reached.
	const BY_ITSELF = 4;
	let more = $state<WallPhoto[]>([]);
	let last = $state(untrack(() => data.gallery.page));
	let grown = $state(0);
	let status = $state<'ready' | 'loading' | 'failed'>('ready');
	const photos = $derived([...gallery.photos, ...more]);
	// The photo of the week is above the wall, not on it.
	const total = $derived(gallery.total - (gallery.lead ? 1 : 0));
	const nextHref = $derived(wallHref({ album: data.album, place: data.place, page: last + 1 }));

	let before = untrack(() => data.gallery);
	$effect.pre(() => {
		if (data.gallery === before) return;
		before = data.gallery;
		more = [];
		last = data.gallery.page;
		grown = 0;
		status = 'ready';
	});

	async function grow() {
		if (status === 'loading' || last >= gallery.pages) return;
		const mine = gallery;
		status = 'loading';
		try {
			const query = nextHref.slice(nextHref.indexOf('?'));
			const response = await fetch(localizeHref('/photos/data') + query);
			if (!response.ok) throw new Error(String(response.status));
			const next: WallPhoto[] = await response.json();
			// The reader may have chosen another album in the meantime.
			if (mine !== gallery) return;
			more.push(...next);
			last += 1;
			status = 'ready';
		} catch {
			if (mine === gallery) status = 'failed';
		}
	}

	let live = $state(false);
	let end = $state<HTMLElement>();
	let near = false;
	async function growByItself() {
		while (near && grown < BY_ITSELF && status === 'ready' && last < gallery.pages) {
			grown += 1;
			await grow();
			await tick();
		}
	}
	onMount(() => {
		live = true;
	});
	$effect(() => {
		if (!end) return;
		const watch = new IntersectionObserver(
			([entry]) => {
				near = entry.isIntersecting;
				growByItself();
			},
			{ rootMargin: '1000px 0px' }
		);
		watch.observe(end);
		return () => watch.disconnect();
	});
	function onmore(event: MouseEvent) {
		if (event.metaKey || event.ctrlKey || event.shiftKey) return;
		event.preventDefault();
		grown = 0;
		if (status === 'failed') status = 'ready';
		grow();
	}

	// Coming back to the page brings back the photos that had loaded, and the reader's place.
	export const snapshot = {
		capture: () => ({ more: $state.snapshot(more), last, grown, y: scrollY }),
		restore: async (was: { more: WallPhoto[]; last: number; grown: number; y: number }) => {
			if (!was.more.length) return;
			({ more, last, grown } = was);
			await tick();
			scrollTo({ top: was.y, behavior: 'instant' });
		}
	};
</script>

<PageHead {title} description={m.photos_description()} listed={false} />

{#if gallery.lead && gallery.page === 1}
	<PhotoHero photos={[gallery.lead]} folder="{PHOTOS}/{gallery.lead.folder}">
		<p class="eyebrow">{m.photos_week()}</p>
		<h1>{title}</h1>
		<p class="lead">{m.photos_intro()}</p>
	</PhotoHero>
{/if}

<section class="col">
	{#if !gallery.lead || gallery.page > 1}<h1>{title}</h1>{/if}
	{#if !data.album && !data.place}
		<PhotoAlbums {albums} />
		{#if data.essays.length}
			<div class="essays">
				<h2>{m.essays_title()}</h2>
				<ul>
					{#each data.essays as { key, title } (key)}
						<li><a href={localizeHref(`/photo-essays/${key}`)}>{title}</a></li>
					{/each}
				</ul>
			</div>
		{/if}
	{:else}
		<Pills label={m.photos_albums()} items={pills} />
	{/if}
	<div class="choose">
		<!-- Choosing a place shows its photos at once. The button is for a page without scripts. -->
		<form data-sveltekit-noscroll data-sveltekit-keepfocus>
			{#if data.album}<input type="hidden" name="album" value={data.album} />{/if}
			<label>
				{m.photos_place()}
				<select name="place" onchange={(event) => event.currentTarget.form?.requestSubmit()}>
					<option value="" selected={!data.place}>{m.photos_anywhere()}</option>
					{#each gallery.regions as region (region.slug)}
						<optgroup label={region.name}>
							{#if region.countries.length > 1}
								<option value={region.slug} selected={region.slug === data.place}>
									{m.photos_region_all({ region: region.name })} ({region.count})
								</option>
							{/if}
							{#each region.countries as country (country.slug)}
								<option value={country.slug} selected={country.slug === data.place}>
									{country.name} ({country.count})
								</option>
							{/each}
						</optgroup>
					{/each}
				</select>
			</label>
			{#if !live}<button class="btn">{m.photos_show()}</button>{/if}
		</form>
		<p class="muted" role="status">
			{gallery.total === 1 ? m.photos_one() : m.photos_number({ n: gallery.total })}
		</p>
		{#if data.album || data.place}<a href={wallHref({})}>{m.photos_clear()}</a>{/if}
	</div>
</section>

<PhotoWall
	{photos}
	{total}
	more={grow}
	counts={data.place || data.album
		? undefined
		: Object.fromEntries(countries.map(({ slug, count }) => [slug, count]))}
/>

{#if last < gallery.pages}
	<div class="more" bind:this={end}>
		<a class="btn" href={nextHref} onclick={onmore}>{m.photos_more()}</a>
		<p class="small muted" role="status">
			{status === 'loading'
				? m.photos_loading()
				: status === 'failed'
					? m.photos_failed()
					: more.length
						? m.photos_showing({ n: photos.length, total })
						: ''}
		</p>
	</div>
{/if}

<style>
	section {
		display: grid;
		gap: 1.5rem;
		padding-block: 2rem 1.5rem;
	}
	.essays {
		display: grid;
		gap: 0.75rem;
	}
	.essays h2 {
		font-size: var(--fs-h3);
	}
	.essays ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.essays a {
		display: inline-flex;
		align-items: center;
		min-height: 44px;
		padding: 0.4rem 1rem;
		border: 1px solid var(--border);
		border-radius: var(--radius-pill);
		background: var(--surface);
		color: var(--text);
		font-weight: 600;
		font-size: var(--fs-small);
	}
	.essays a:hover {
		border-color: var(--accent);
		text-decoration: none;
	}
	.choose {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem 1.25rem;
	}
	.choose a {
		padding-block: 0.6rem;
		font-weight: 600;
	}
	form {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
	}
	label {
		display: flex;
		align-items: center;
		gap: 0.6rem;
		font-weight: 600;
	}
	select {
		max-width: 17rem;
		min-height: 44px;
		padding: 0.5rem 0.75rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		background: var(--surface);
		color: var(--text);
		font: inherit;
		font-weight: 400;
	}
	.more {
		display: grid;
		justify-items: center;
		gap: 0.75rem;
		padding: 2.5rem 1.25rem;
	}
</style>
