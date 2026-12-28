<script lang="ts" module>
	import { m } from '#lib/paraglide/messages.js';
	import type { Line, Photo } from '#lib/types.ts';

	export const withSource = ({ text, source, country }: Line) =>
		`${country ? `${country.name}: ` : ''}${text}\n${m.source()}: ${source.publisher}, ${source.title}, ${source.url}`;
</script>

<script lang="ts">
	import { tick } from 'svelte';
	import { afterNavigate } from '$app/navigation';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import CopyButton from '#lib/CopyButton.svelte';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';

	let {
		facts,
		slug,
		linkable = false,
		limit = Infinity,
		step = Infinity
	}: {
		/** Each may carry a photo of its country. */
		facts: (Line & { photo?: Photo | null })[];
		/** The country they are about, unless each fact names its own. */
		slug?: string;
		/** Give each fact an id. Only for a page with one country on it. */
		linkable?: boolean;
		/** Show this many at first. */
		limit?: number;
		/** Show this many more each time the reader asks, or else all the rest. */
		step?: number;
	} = $props();

	let extra = $state(0);
	const shown = $derived(limit + extra);
	let list: HTMLElement;

	// A search result may point at a fact that is still folded away.
	afterNavigate(async ({ to }) => {
		const place = Number(to?.url.hash.match(/^#fact-(\d+)$/)?.[1]);
		if (linkable && place >= limit && place < facts.length) {
			extra = Infinity;
			await tick();
			list.children[place].scrollIntoView();
		}
	});
	async function showMore() {
		const first = shown;
		extra += step;
		await tick();
		(list.children[first] as HTMLElement).focus();
	}
</script>

<ul bind:this={list}>
	<!-- Two countries can have a fact in the same words. -->
	{#each facts as fact, i (`${fact.country?.slug}-${fact.place}`)}
		{const home = $derived(fact.country?.slug ?? slug)}
		<li class="card" id={linkable ? `fact-${i}` : undefined} hidden={i >= shown} tabindex="-1">
			{#if fact.photo}
				{const photo = $derived(fact.photo)}
				<figure>
					<img
						src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
						width={photo.width}
						height={photo.height}
						alt={photo.alt}
						style:object-position={photo.focus}
						loading="lazy"
					/>
					<figcaption class="muted">{photo.caption}. <PhotoCredit {photo} /></figcaption>
				</figure>
			{/if}
			{#if fact.country}
				<a class="eyebrow" href={localizeHref(`/countries/${fact.country.slug}`)}>
					{fact.country.name}
				</a>
			{/if}
			<p>{fact.text}</p>
			<a class="source" href={fact.source.url}>{fact.source.publisher}, {fact.source.title}</a>
			<div>
				<CopyButton text={withSource(fact)} label={m.copy()} />
				{#if home}
					<a class="btn" href={localizeHref(`/countries/${home}/share?fact=${fact.place}`)}>
						{m.share_make()}
					</a>
				{/if}
			</div>
		</li>
	{/each}
</ul>
{#if facts.length > shown}
	<button class="btn more" onclick={showMore}>
		{facts.length > shown + step
			? m.topic_show_more({ n: step })
			: m.search_show_all({ n: String(facts.length) })}
	</button>
{/if}

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1rem;
	}
	.more {
		margin-block-start: 1.5rem;
	}
	li[hidden] {
		display: none;
	}
	li {
		display: flex;
		flex-direction: column;
		align-items: start;
		gap: 0.75rem;
		padding: 1.25rem;
	}
	p {
		font: 500 1.125rem / 1.45 var(--font-display);
	}
	div {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		margin-block-start: auto;
	}
	figure {
		align-self: stretch;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 16 / 10;
		object-fit: cover;
		border-radius: var(--radius-sm);
		background: var(--surface-2);
	}
	figcaption {
		padding-block-start: 0.4rem;
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
	/* The fact a search result or a shared link points at. */
	li:target {
		outline: 2px solid var(--gold);
		outline-offset: 4px;
		border-radius: var(--radius-sm);
	}
</style>
