<script lang="ts">
	import Anniversaries from '#lib/Anniversaries.svelte';
	import AskForm from '#lib/AskForm.svelte';
	import Compare from '#lib/Compare.svelte';
	import CountryCards from '#lib/CountryCards.svelte';
	import LinkCards from '#lib/LinkCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoCredit from '#lib/PhotoCredit.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PictureCards from '#lib/PictureCards.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import WorldMap from '#lib/WorldMap.svelte';
	import { dayOf, localDay } from '#lib/dates.svelte.ts';
	import { prayerOn } from '#lib/prayer.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { hasSection } from '#lib/languages.ts';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const today = localDay(() => data.day);
	const turn = $derived(prayerOn(data.prayers, today.current, data.day));
	const event = $derived(data.events.find(({ date }) => dayOf(date) === today.current));
	const numbers = [
		{ path: '/hundred', title: m.hundred_title(), summary: m.data_hundred_line() },
		{ path: '/then-and-now', title: m.then_title(), summary: m.data_then_line() },
		{ path: '/freedom', title: m.freedom_title(), summary: m.data_freedom_line() },
		{ path: '/data', title: m.data_title(), summary: m.data_intro() }
	];
</script>

<PageHead title={m.tagline()} description={m.home_intro()} />

<PhotoHero photos={data.photos} folder="{PHOTOS}/home">
	<h1>{m.tagline()}</h1>
	<p class="lead">{m.home_intro()}</p>
	<div class="actions">
		<a class="btn light" href={localizeHref('/countries')}>{m.home_explore()}</a>
		<a class="btn clear" href={localizeHref('/pray')}>{m.home_pray()}</a>
	</div>
</PhotoHero>

{#if data.start}
	<section class="start section band">
		<div class="col">
			<div>
				<p class="eyebrow">{m.guides_start()}</p>
				<h2>{data.start.title}</h2>
				<p>{data.start.summary}</p>
				<a class="btn" href={localizeHref(`/guides/${data.start.key}`)}>{m.guides_read()}</a>
			</div>
			<nav aria-labelledby="home-questions">
				<h2 class="eyebrow" id="home-questions">{m.guides_questions()}</h2>
				<ul>
					{#each data.questions as { key, title } (key)}
						<li><a href={localizeHref(`/guides/${key}`)}>{title}</a></li>
					{/each}
					<li><a class="all" href={localizeHref('/guides')}>{m.guides_all()}</a></li>
					<li><a class="all" href={localizeHref('/articles')}>{m.articles_all()}</a></li>
				</ul>
				<h2 class="eyebrow ask">{m.ask_title()}</h2>
				<AskForm />
			</nav>
		</div>
	</section>
{/if}

{#if data.news.length}
	<section class="section">
		<div class="col">
			<div class="section-head">
				<h2>{m.news_latest()}</h2>
				<a href={localizeHref('/news')}>{m.news_all()}</a>
			</div>
			<StoryList stories={data.news} places />
			<p class="more">
				{m.home_week()}: <a href={localizeHref('/news/week')}>{m.week_title()}</a>
			</p>
		</div>
	</section>
{/if}

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.nav_countries()}</h2>
				<p class="muted">{m.countries_intro()}</p>
			</div>
			<a href={localizeHref('/countries?by=region')}>{m.browse_by_region()}</a>
		</div>
		<div class="map">
			<WorldMap countries={data.countries} />
			{#if hasSection('/spread', getLocale())}
				<a href={localizeHref('/spread')}>{m.spread_link()}</a>
			{/if}
		</div>
		<div class="cards"><CountryCards countries={data.shown} /></div>
		<a class="btn" href={localizeHref('/countries')}>
			{m.home_all_countries({ n: data.countries.length })}
		</a>
	</div>
</section>

{#if turn}
	<section class="pray section band">
		<div class="col">
			<div>
				<h2 class="eyebrow">{m.pray_title({ name: turn.in_sentence })}</h2>
				<p class="title">{turn.title}</p>
				<p class="text">{turn.text}</p>
				<a class="btn" href={localizeHref('/pray')}>{m.home_pray()}</a>
				{#if hasSection('/learn', getLocale())}
					<p class="more">
						<a href={localizeHref('/learn/thirty-days')}>{m.home_journey()}</a>
					</p>
				{/if}
			</div>
			{#if event}
				<div>
					<h2 class="eyebrow">{m.day_title()}</h2>
					<Anniversaries events={[event]} />
					<a href={localizeHref('/on-this-day')}>{m.day_next()}</a>
				</div>
			{/if}
		</div>
	</section>
{/if}

{#if data.persecution}
	{const { photo, minute } = $derived(data.persecution)}
	<section class="persecution section">
		<div class="col">
			{#if photo}
				<img
					src="{PHOTOS}/{photo.folder}/{photo.file}-800.webp"
					alt={photo.alt}
					width="800"
					height="533"
					loading="lazy"
					style:object-position={photo.focus}
				/>
			{/if}
			<div>
				<h2>{m.persecution_title()}</h2>
				<p class="text">{m.persecution_lead()}</p>
				<p>{minute}</p>
				<a class="btn" href={localizeHref('/persecution')}>{m.persecution_open()}</a>
				{#if photo}<p class="small muted credit"><PhotoCredit {photo} /></p>{/if}
			</div>
		</div>
	</section>
{/if}

{#if data.worship.length}
	<section class="section">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.worship_title()}</h2>
					<p class="muted">{m.worship_intro()}</p>
				</div>
				<a href={localizeHref('/worship')}>{m.worship_all()}</a>
			</div>
			<PictureCards row guides={data.worship} under="" />
		</div>
	</section>
{/if}

{#if data.courses.length}
	<section class="section band">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.learn_title()}</h2>
					<p class="muted">{m.learn_intro()}</p>
				</div>
				<a href={localizeHref('/learn')}>{m.home_learn()}</a>
			</div>
			<PictureCards row guides={data.courses} under="/learn" />
		</div>
	</section>
{/if}

{#if data.essays.length}
	<section class="section">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.essays_title()}</h2>
					<p class="muted">{m.essays_intro()}</p>
				</div>
				<a href={localizeHref('/photo-essays')}>{m.essays_all()}</a>
			</div>
			<PictureCards row guides={data.essays} under="/photo-essays" />
		</div>
	</section>
{/if}

{#if data.stories.length}
	<section class="section">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.guides_stories()}</h2>
					<p class="muted">{m.guides_stories_intro()}</p>
				</div>
				<a href={localizeHref('/family-tree')}>{m.tree_link()}</a>
			</div>
			<PictureCards row guides={data.stories} />
		</div>
	</section>
{/if}

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.nav_topics()}</h2>
				<p class="muted">{m.topics_intro()}</p>
			</div>
			<a href={localizeHref('/topics')}>{m.topics_all()}</a>
		</div>
		<ul class="topics">
			{#each data.topics as topic (topic.slug)}
				<li><a class="btn" href={localizeHref(`/topics/${topic.slug}`)}>{topic.name}</a></li>
			{/each}
		</ul>
	</div>
</section>

<section class="section band">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.compare()}</h2>
				<p class="muted">{m.compare_intro()}</p>
			</div>
			<a href={localizeHref('/compare')}>{m.see_compare()}</a>
		</div>
		<Compare countries={data.shown} />
		{#if hasSection('/data', getLocale())}
			<div class="numbers"><LinkCards cards={numbers} /></div>
		{/if}
	</div>
</section>

<style>
	.topics {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
	}
	.map {
		margin-block-end: 2rem;
	}
	/* Wide enough for two rows of three. */
	.cards {
		--card-width: 18rem;
		margin-block-end: 1.5rem;
	}
	.persecution .col {
		display: grid;
		gap: 2rem clamp(2rem, 5vw, 4rem);
		align-items: center;
	}
	.persecution img {
		display: block;
		width: 100%;
		height: auto;
		border-radius: var(--radius-card);
	}
	.persecution .text {
		margin-block: 0.75rem;
		font: 400 1.3rem / 1.45 var(--font-display);
	}
	.persecution .btn {
		margin-block: 1.25rem 0.75rem;
	}
	@media (min-width: 800px) {
		.persecution .col {
			grid-template-columns: 1fr 1fr;
		}
	}
	.numbers {
		margin-block-start: 2.5rem;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-block-start: 1.5rem;
	}
	.light {
		background: #f8f1e4;
		border-color: #f8f1e4;
		color: #221c15;
	}
	.light:hover {
		background: #ffffff;
	}
	.clear {
		background: rgb(18 14 9 / 0.45);
		border-color: rgb(248 241 228 / 0.7);
		color: #f8f1e4;
	}
	.clear:hover {
		background: rgb(18 14 9 / 0.75);
	}
	.start .col,
	.pray .col {
		display: grid;
		gap: 2.5rem;
	}
	@media (min-width: 800px) {
		.start .col,
		.pray .col:has(> :nth-child(2)) {
			grid-template-columns: 1.3fr 1fr;
			gap: 4rem;
		}
	}
	.start .eyebrow {
		color: var(--muted);
	}
	.start h2:not(.eyebrow) {
		margin-block: 0.5rem 0.75rem;
	}
	.start .btn {
		margin-block-start: 1.25rem;
	}
	.start ul {
		margin-block-start: 0.4rem;
	}
	.start li a {
		display: block;
		padding-block: 0.7rem;
		border-block-end: 1px solid var(--border);
		color: var(--text);
		font: 600 1.0625rem / 1.4 var(--font-display);
	}
	.start li a.all {
		border: 0;
		color: var(--accent);
		font: 600 var(--fs-small) / 1.5 var(--font-sans);
	}
	.start .ask {
		margin-block: 1.5rem 0.6rem;
	}
	.more {
		margin-block-start: 1.25rem;
	}
	.pray .eyebrow {
		color: var(--accent);
	}
	.title {
		margin-block: 0.6rem 0.5rem;
		font: 600 var(--fs-display) / 1.15 var(--font-display);
		letter-spacing: -0.018em;
	}
	.text {
		font-size: 1.125rem;
	}
	.pray .btn {
		margin-block-start: 1.25rem;
	}
</style>
