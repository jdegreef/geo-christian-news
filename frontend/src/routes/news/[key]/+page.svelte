<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import CopyButton from '#lib/CopyButton.svelte';
	import CountryCards from '#lib/CountryCards.svelte';
	import EmailSignup from '#lib/EmailSignup.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PrayStory from '#lib/PrayStory.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import StoryPlaces from '#lib/StoryPlaces.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS, SITE_HOST } from '#lib/site.ts';
	import { placeName } from '#lib/types.ts';

	let { data, form } = $props();
	const story = $derived(data.story);
	const photo = $derived(story.photo);
	/** What explains the story, the closest first. */
	const explained = $derived([
		...story.behind.map(({ key, title }) => ({ path: `/guides/${key}`, title })),
		...story.timelines.map(({ key, title }) => ({ path: `/news/timelines/${key}`, title })),
		...story.articles.map(({ key, title }) => ({ path: `/articles/${key}`, title }))
	]);
	const address = $derived(`https://${SITE_HOST}${localizeHref(`/news/${story.key}`)}`);

	// Phones can hand the link straight to WhatsApp and the rest. Many computers can't.
	let canShare = $state(false);
	onMount(() => (canShare = 'share' in navigator));
	async function share() {
		try {
			await navigator.share({ title: story.headline, url: address });
		} catch {
			// The reader closed the share sheet, or it didn't open: the copy button is beside it.
		}
	}
</script>

<!-- Out of search engines, like the list of news, until the owner decides there is enough. -->
<PageHead
	title={story.headline}
	description={story.summary}
	published={story.date}
	listed={false}
	{photo}
/>

<article class="col">
	<header>
		<p class="back small"><a href={localizeHref('/news')}>{m.news_title()}</a></p>
		<StoryPlaces {story} />
		<h1>{story.headline}</h1>
	</header>

	{#if photo}
		<figure>
			<img
				src="{PHOTOS}/{photo.folder}/{photo.file}-1600.webp"
				srcset="{PHOTOS}/{photo.folder}/{photo.file}-800.webp 800w, {PHOTOS}/{photo.folder}/{photo.file}-1600.webp 1600w"
				sizes="(min-width: 76rem) 73rem, 100vw"
				width={photo.width}
				height={photo.height}
				alt={photo.alt}
				style:object-position={photo.focus}
			/>
			<figcaption class="small muted">
				{photo.caption}. {m.news_photo_note()}
				<PhotoCredit {photo} />
			</figcaption>
		</figure>
	{/if}

	<div class="layout">
		<div class="text">
			{#if story.correction}
				<section class="card correction">
					<h2>{m.news_correction()}</h2>
					<p>{story.correction}</p>
				</section>
			{/if}
			<p class="summary">{story.summary}</p>
			{#if story.background}
				<section>
					<h2>{m.news_background()}</h2>
					<p>{story.background}</p>
				</section>
			{/if}
			{#if story.prayer}
				<section class="prayer">
					<h2 class="eyebrow">{m.news_prayer()}</h2>
					<p>{story.prayer}</p>
					<PrayStory {story} />
				</section>
			{/if}
			<section>
				<h2>{m.news_reports()}</h2>
				<ul class="reports">
					{#each story.links as link (link.url)}
						<li><a href={link.url}>{link.publisher}</a></li>
					{/each}
				</ul>
				<p class="small">
					<a href={localizeHref('/news/how-we-check')}>{m.check_link()}</a>
				</p>
				<p class="small no-print">
					<a
						href="{localizeHref('/report')}?page={encodeURIComponent(page.url.pathname)}"
						rel="nofollow"
					>
						{m.report_title()}
					</a>
				</p>
			</section>
		</div>

		<aside>
			<section class="no-print">
				<h2 class="eyebrow">{m.news_share()}</h2>
				<div class="actions">
					{#if canShare}<button class="btn" onclick={share}>{m.share_send()}</button>{/if}
					<CopyButton text={address} label={m.news_copy_link()} />
				</div>
			</section>
			{#if story.countries.length}
				<section>
					<h2 class="eyebrow">{m.news_places()}</h2>
					{#if data.countries.length}<CountryCards countries={data.countries} />{/if}
					<ul class="links">
						{#each story.countries as place (place.slug)}
							<li>
								<a href={localizeHref(`/news?country=${place.slug}`)}>
									{m.news_country_link({ name: placeName(place, getLocale()) ?? place.iso2 })}
								</a>
							</li>
						{/each}
					</ul>
				</section>
			{/if}
			{#if explained.length || story.topics.length}
				<section>
					<h2 class="eyebrow">{m.news_explained()}</h2>
					<ul class="links">
						{#each explained as { path, title } (path)}
							<li><a href={localizeHref(path)}>{title}</a></li>
						{/each}
						{#each story.topics as { slug, name } (slug)}
							<li><a href={localizeHref(`/topics/${slug}`)}>{name}</a></li>
						{/each}
					</ul>
				</section>
			{/if}
		</aside>
	</div>
</article>

{#if data.weekEmail}
	<section id="email" class="signup col no-print">
		<EmailSignup {form} title={m.week_email_title()} intro={m.week_email_intro()} />
	</section>
{/if}

{#if data.more.length}
	<section class="section band no-print">
		<div class="col">
			<div class="section-head">
				<h2>{m.news_more()}</h2>
				<a href={localizeHref('/news')}>{m.news_all()}</a>
			</div>
			<StoryList stories={data.more} places />
		</div>
	</section>
{/if}

<style>
	article {
		padding-block: clamp(1.5rem, 4vw, 3rem) clamp(3.5rem, 7vw, 5.5rem);
	}
	.signup {
		padding-block-end: clamp(3.5rem, 7vw, 5.5rem);
	}
	.back {
		margin-block-end: 1.75rem;
	}
	h1 {
		max-width: 24ch;
		margin-block-start: 0.75rem;
		font-size: clamp(2rem, 5vw, 3.25rem);
	}
	figure {
		margin-block-start: 2rem;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		max-height: 36rem;
		aspect-ratio: 3 / 2;
		object-fit: cover;
		border-radius: var(--radius-card);
		background: var(--surface-2);
	}
	figcaption {
		margin-block-start: 0.6rem;
	}
	.layout {
		display: grid;
		gap: 3rem;
		margin-block-start: 2.5rem;
	}
	@media (min-width: 900px) {
		.layout {
			grid-template-columns: minmax(0, 42rem) 18rem;
			justify-content: space-between;
			gap: 4rem;
		}
	}
	.text,
	aside {
		display: grid;
		align-content: start;
		gap: 2.25rem;
	}
	.text section > h2:not(.eyebrow) {
		margin-block-end: 0.6rem;
		font-size: var(--fs-h3);
	}
	.text p {
		max-width: none;
		font-size: 1.0625rem;
		line-height: 1.75;
	}
	.text .summary {
		font: 400 clamp(1.25rem, 2.2vw, 1.4375rem) / 1.55 var(--font-display);
	}
	.text .small {
		font-size: var(--fs-small);
	}
	.correction {
		padding: 1.25rem;
	}
	.prayer {
		padding-inline-start: 1.5rem;
		border-inline-start: 3px solid var(--gold);
	}
	.prayer :global(.btn) {
		margin-block-start: 1rem;
	}
	.prayer h2 {
		color: var(--muted);
	}
	.text .prayer p {
		margin-block-start: 0.4rem;
		font: 500 1.25rem / 1.5 var(--font-display);
	}
	.reports li a {
		display: inline-block;
		padding-block: 0.35rem;
		text-decoration: underline;
		text-underline-offset: 3px;
	}
	.reports + p {
		margin-block-start: 0.5rem;
	}
	aside h2 {
		margin-block-end: 0.75rem;
		color: var(--muted);
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
	}
	.links {
		margin-block-start: 0.5rem;
	}
	.links a {
		display: block;
		padding-block: 0.45rem;
		font-size: var(--fs-small);
		font-weight: 600;
	}
</style>
