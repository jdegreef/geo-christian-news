<script lang="ts">
	import Anniversaries from '#lib/Anniversaries.svelte';
	import EmailSignup from '#lib/EmailSignup.svelte';
	import Feasts from '#lib/Feasts.svelte';
	import NewsMore from '#lib/NewsMore.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import StoryPlaces from '#lib/StoryPlaces.svelte';
	import { dateRange, dayOf, isoDay } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';
	import type { Story } from '#lib/types.ts';

	let { data, form } = $props();
	const week = $derived(data.week);
	const span = (monday: string) => dateRange(monday, isoDay((dayOf(monday) ?? 0) + 6));
	/** The briefing ends on its good news. */
	const main = $derived(week.stories.filter((story) => !story.good_news));
	const good = $derived(week.stories.filter((story) => story.good_news));
	const prayers = $derived(week.stories.filter((story) => story.prayer).slice(0, 3));
	const WORDS_A_MINUTE = 200;
	const minutes = $derived(
		Math.max(
			1,
			Math.round(
				week.stories
					.map(({ headline, summary, background }) => `${headline} ${summary} ${background}`)
					.join(' ')
					.split(/\s+/).length / WORDS_A_MINUTE
			)
		)
	);
</script>

{#snippet story(it: Story, open: boolean)}
	<li>
		<article>
			{#if open && it.photo}
				<figure>
					<img
						src="{PHOTOS}/{it.photo.folder}/{it.photo.file}-800.webp"
						width={it.photo.width}
						height={it.photo.height}
						alt={it.photo.alt}
						style:object-position={it.photo.focus}
					/>
					<figcaption class="muted"><PhotoCredit photo={it.photo} library /></figcaption>
				</figure>
			{/if}
			<StoryPlaces story={it} />
			<h3><a href={localizeHref(`/news/${it.key}`)}>{it.headline}</a></h3>
			<p>{it.summary}</p>
			{#if it.background}<p>{it.background}</p>{/if}
			{#if it.correction}<p><b>{m.news_correction()}</b> {it.correction}</p>{/if}
		</article>
	</li>
{/snippet}

<!-- Out of search engines, like all our news, until the owner decides there is enough. -->
<PageHead title={m.week_title()} description={m.week_intro()} listed={false} />

<div class="section col briefing">
	<header>
		<p class="eyebrow">{span(week.monday)}</p>
		<h1>{m.week_title()}</h1>
		{#if week.stories.length}
			<p class="muted">{m.week_read({ minutes: String(minutes) })}</p>
			<a class="btn no-print" href={localizeHref(`/news/week/${week.monday}/sheet`)}>
				{m.week_sheet()}
			</a>
		{:else}
			<p>{m.news_none()}</p>
		{/if}
	</header>

	{#if main.length}
		<section>
			<h2 class="unseen">{m.news_title()}</h2>
			<ol>
				{#each main as it, i (it.key)}{@render story(it, i === 0)}{/each}
			</ol>
		</section>
	{/if}
	{#if good.length}
		<section class="good">
			<h2>{m.week_good()}</h2>
			<ol>
				{#each good as it, i (it.key)}{@render story(it, i === 0)}{/each}
			</ol>
		</section>
	{/if}
	{#if prayers.length}
		<section>
			<h2>{m.week_pray()}</h2>
			<ul class="prayers">
				{#each prayers as { key, prayer } (key)}<li>{prayer}</li>{/each}
			</ul>
		</section>
	{/if}
	{#if week.also.length}
		<section>
			<h2>{m.week_also()}</h2>
			<ul class="also">
				{#each week.also as it (it.key)}
					<li><a href={localizeHref(`/news/${it.key}`)}>{it.headline}</a></li>
				{/each}
			</ul>
		</section>
	{/if}
</div>

{#if data.weekEmail}
	<section id="email" class="section col no-print">
		<EmailSignup {form} title={m.week_email_title()} intro={m.week_email_intro()} />
	</section>
{/if}

{#if week.on_this_day.length || week.coming_up.length}
	<section class="section band">
		<div class="col aside">
			{#if week.on_this_day.length}
				<div>
					<div class="section-head">
						<h2>{m.week_history()}</h2>
						<a href={localizeHref('/on-this-day')}>{m.day_title()}</a>
					</div>
					<Anniversaries events={week.on_this_day} dated />
				</div>
			{/if}
			{#if week.coming_up.length}
				<div>
					<div class="section-head">
						<h2>{m.week_next()}</h2>
						<a href={localizeHref('/church-calendar')}>{m.year_title()}</a>
					</div>
					<Feasts feasts={week.coming_up} />
				</div>
			{/if}
		</div>
	</section>
{/if}

{#if week.weeks.length > 1}
	<section class="section col no-print weeks">
		<h2>{m.week_others()}</h2>
		<ul>
			{#each week.weeks as monday (monday)}
				<li>
					<a
						class="btn"
						href={localizeHref(`/news/week/${monday}`)}
						aria-current={monday === week.monday ? 'page' : undefined}
					>
						{span(monday)}
					</a>
				</li>
			{/each}
		</ul>
	</section>
{/if}
<NewsMore />

<style>
	.briefing {
		display: grid;
		gap: 3rem;
		max-width: 48rem;
	}
	header p:not(.eyebrow),
	header .btn {
		margin-block-start: 0.75rem;
	}
	header .eyebrow {
		margin-block-end: 0.5rem;
		color: var(--muted);
	}
	ol {
		display: grid;
		gap: 2.25rem;
	}
	.good h2 {
		margin-block-end: 1.5rem;
		padding-block-start: 1.25rem;
		border-block-start: 2px solid var(--gold);
	}
	article {
		display: grid;
		gap: 0.6rem;
	}
	article p {
		font-size: 1.0625rem;
		line-height: 1.7;
	}
	h3 a {
		color: var(--text);
	}
	figure {
		margin-block-end: 0.75rem;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		aspect-ratio: 16 / 9;
		object-fit: cover;
		border-radius: var(--radius-card);
		background: var(--surface-2);
	}
	figcaption {
		margin-block-start: 0.4rem;
		font-size: var(--fs-eyebrow);
	}
	.prayers {
		display: grid;
		gap: 1rem;
		margin-block-start: 1.25rem;
	}
	.prayers li {
		padding-inline-start: 1.25rem;
		border-inline-start: 3px solid var(--gold);
		font: 500 1.1875rem / 1.5 var(--font-display);
	}
	.also {
		margin-block-start: 0.75rem;
	}
	.also a {
		display: block;
		padding-block: 0.6rem;
		border-block-end: 1px solid var(--border);
		font-weight: 600;
	}
	.aside {
		display: grid;
		gap: 4rem;
	}
	.weeks {
		padding-block-end: 0;
	}
	.weeks ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
		margin-block-start: 1rem;
	}
	.weeks [aria-current] {
		background: var(--accent-soft);
		border-color: var(--bar-strong);
	}
</style>
