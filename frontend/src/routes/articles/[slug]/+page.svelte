<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import Contents from '#lib/Contents.svelte';
	import Gallery from '#lib/Gallery.svelte';
	import Linked from '#lib/Linked.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import Picture from '#lib/Picture.svelte';
	import References from '#lib/References.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import { COLLECTIONS } from '#lib/collections.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { numbered } from '#lib/references.ts';
	import { PHOTOS } from '#lib/site.ts';
	import { placeName } from '#lib/types.ts';

	let { data } = $props();
	const article = $derived(data.article);
	const label = $derived(
		{
			person: m.articles_people,
			church: m.articles_churches,
			event: m.articles_events,
			place: m.articles_places,
			bible: m.articles_bibles,
			society: m.articles_societies,
			city: m.cities,
			building: m.buildings,
			sunday: m.sundays,
			document: m.articles_documents
		}[article.kind]()
	);
	const collection = $derived(COLLECTIONS.find((c) => c.kind === article.kind));
	/** A portrait, or a picture too small to fill the screen, goes beside the title, whole. */
	const framed = $derived(
		!!article.photo &&
			(article.photo.width / article.photo.height < 1.3 || article.photo.width < 1400)
	);
	const references = $derived(
		numbered([
			...article.facts.flatMap((fact) => fact.sources),
			...article.sections.flatMap((s) => s.passages.flatMap((p) => p.sources))
		])
	);
	const mentions = $derived(
		[
			{
				title: m.articles_links_articles(),
				links: article.linked_from.articles.map((a) => [`/articles/${a.key}`, a.title])
			},
			{
				title: m.articles_links_guides(),
				links: article.linked_from.guides.map((g) => [`/guides/${g.key}`, g.title])
			},
			{
				title: m.articles_links_countries(),
				links: article.linked_from.countries.map((c) => [`/countries/${c.slug}`, c.name])
			},
			{
				title: m.articles_links_histories(),
				links: article.linked_from.histories.map((c) => [`/countries/${c.slug}/history`, c.name])
			}
		].filter((group) => group.links.length)
	);
	const parts = $derived([
		{ id: 'facts', title: m.articles_facts() },
		...article.sections.map(({ title }, i) => ({ id: `part-${i}`, title })),
		...(article.gallery.length ? [{ id: 'photos', title: m.articles_gallery() }] : []),
		...(article.stories.length ? [{ id: 'news', title: m.articles_news() }] : []),
		{ id: 'references', title: m.history_references() },
		...(mentions.length ? [{ id: 'links', title: m.articles_links() }] : [])
	]);
</script>

{#snippet words()}
	<p class="eyebrow">{label}</p>
	<h1>{article.title}</h1>
	<p class="lead">{article.summary}</p>
{/snippet}

<PageHead
	title={article.title}
	description={article.summary}
	listed={article.finished}
	photo={article.photo}
/>

{#if article.photo && !framed}
	<PhotoHero photos={[article.photo]} folder="{PHOTOS}/{article.photo.folder}" children={words} />
{:else}
	<section class="section band">
		<div class={['col', 'plain', { framed }]}>
			<div>{@render words()}</div>
			{#if article.photo}<Picture photo={article.photo} aside={false} eager />{/if}
		</div>
	</section>
{/if}

<div class="section col layout">
	<Contents {parts} />

	<article>
		<section id="facts" class="card">
			<h2>{m.articles_facts()}</h2>
			<dl>
				{#each article.facts as fact (fact.label)}
					<div>
						<dt>{fact.label}</dt>
						<dd>{fact.text}<Cite sources={fact.sources} {references} /></dd>
					</div>
				{/each}
				{#if article.countries.length}
					<div>
						<dt>{m.articles_countries()}</dt>
						<dd>
							{#each article.countries as place, i (place.slug)}{i ? ', ' : ''}{#if place.name}<a
										href={localizeHref(`/countries/${place.slug}`)}
									>
										{place.name}
									</a>{:else}{placeName(place, getLocale())}{/if}{/each}
						</dd>
					</div>
				{/if}
				{#if article.tradition}
					<div>
						<dt>{m.articles_tradition()}</dt>
						<dd>
							<a href={localizeHref(`/guides/${article.tradition.key}`)}>
								{article.tradition.title}
							</a>
						</dd>
					</div>
				{/if}
				{#if article.people.length}
					<div>
						<dt>{m.articles_related()}</dt>
						<dd>
							{#each article.people as { key, title }, i (key)}{i ? ', ' : ''}<a
									href={localizeHref(`/articles/${key}`)}
								>
									{title}
								</a>{/each}
						</dd>
					</div>
				{/if}
			</dl>
		</section>

		{#each article.sections as section, i (i)}
			<section id="part-{i}" class="words">
				<h2>{section.title}</h2>
				{#if section.photo}<Picture photo={section.photo} />{/if}
				{#each section.passages as passage (passage)}
					{#if passage.quoted}
						<figure class="quote">
							<blockquote><Linked words={passage.text} /></blockquote>
							<figcaption>
								{passage.quoted}<Cite sources={passage.sources} {references} />
							</figcaption>
						</figure>
					{:else}
						<p><Linked words={passage.text} /><Cite sources={passage.sources} {references} /></p>
					{/if}
				{/each}
			</section>
		{/each}

		{#if article.gallery.length}
			<section id="photos" class="spaced">
				<h2>{m.articles_gallery()}</h2>
				<Gallery photos={article.gallery} label={m.articles_gallery()} />
			</section>
		{/if}

		{#if article.stories.length}
			<section id="news" class="spaced">
				<h2>{m.articles_news()}</h2>
				<StoryList stories={article.stories} places />
			</section>
		{/if}

		<References {references} />

		{#if mentions.length}
			<section id="links">
				<h2>{m.articles_links()}</h2>
				<p class="small muted">{m.articles_links_note({ title: article.title })}</p>
				<dl>
					{#each mentions as { title, links } (title)}
						<div>
							<dt>{title}</dt>
							<dd>
								{#each links as [path, name], i (path)}{i ? ', ' : ''}<a href={localizeHref(path)}>
										{name}
									</a>{/each}
							</dd>
						</div>
					{/each}
				</dl>
			</section>
		{/if}
		<p>
			<a href={localizeHref(collection?.path ?? '/articles')}>
				{collection?.all() ?? m.articles_all()}
			</a>
		</p>
	</article>
</div>

<style>
	.plain .lead {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	.framed {
		display: grid;
		align-items: center;
		gap: 1.5rem 4rem;
	}
	.framed > :global(figure) {
		max-width: min(100%, calc(var(--ratio) * 27rem));
		margin-block: 0;
	}
	@media (min-width: 768px) {
		.framed {
			grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
		}
		.framed > :global(figure) {
			justify-self: end;
		}
	}
	.layout {
		display: grid;
		gap: 2.5rem;
	}
	@media (min-width: 900px) {
		.layout {
			grid-template-columns: 14rem minmax(0, 44rem);
			gap: 4rem;
		}
	}
	article > :global(* + *) {
		margin-block-start: 3.25rem;
	}
	.card {
		padding: 1.5rem;
	}
	/* Keeps a photo at the side inside its own part. */
	.words {
		display: flow-root;
	}
	.words p {
		margin-block-start: 1rem;
		font-size: 1.0625rem;
		line-height: 1.75;
	}
	.quote {
		margin-block: 1.5rem;
		margin-inline: 0;
		padding-inline-start: 1.25rem;
		border-inline-start: 2px solid var(--border);
	}
	blockquote {
		margin: 0;
		font-size: 1.125rem;
		line-height: 1.7;
		white-space: pre-line;
	}
	figcaption {
		margin-block-start: 0.5rem;
		color: var(--muted);
		font-size: var(--fs-small);
	}
	.spaced h2 {
		margin-block-end: 1.25rem;
	}
	dl {
		margin-block: 1rem 0;
	}
	dl > div {
		display: grid;
		gap: 0.15rem 1.25rem;
		padding-block: 0.7rem;
		border-block-start: 1px solid var(--border);
	}
	@media (min-width: 600px) {
		dl > div {
			grid-template-columns: 9rem minmax(0, 1fr);
		}
	}
	dt {
		color: var(--muted);
		font-size: var(--fs-small);
		line-height: 1.6;
	}
	dd {
		margin: 0;
	}
	dd > a {
		text-decoration: underline;
		text-underline-offset: 0.15em;
	}
</style>
