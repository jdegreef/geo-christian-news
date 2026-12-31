<script lang="ts">
	import EmailSignup from '#lib/EmailSignup.svelte';
	import NewsMore from '#lib/NewsMore.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import StoryCard from '#lib/StoryCard.svelte';
	import StoryList from '#lib/StoryList.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';
	import { placeName, type Place } from '#lib/types.ts';

	let { data, form } = $props();
	const nameOf = (place: Place) => placeName(place, getLocale()) ?? place.iso2;
	const stories = $derived(data.stories);
	const chosen = $derived(data.place ?? data.subject);
	const title = $derived(
		data.place
			? m.news_from({ name: nameOf(data.place) })
			: data.subject
				? m.news_about_topic({ name: data.subject.name })
				: m.news_title()
	);
	/** The front page: the newest story, three beside it, six cards, and a list of the rest. */
	const front = $derived({
		lead: stories.at(0),
		beside: stories.slice(1, 4),
		cards: stories.slice(4, 10),
		earlier: stories.slice(10)
	});
	const prayers = $derived(stories.filter((story) => story.prayer).slice(0, 3));
	const pills = $derived([
		{ key: '', text: m.news_all(), href: localizeHref('/news'), on: !chosen },
		...data.topics.map(({ slug, name }) => ({
			key: slug,
			text: name,
			href: localizeHref(`/news?topic=${slug}`),
			on: slug === data.subject?.slug
		}))
	]);
</script>

<!-- Out of search engines until the owner decides there is enough news to list. -->
<PageHead {title} description={m.news_intro()} listed={false} />

<div class="top col">
	<header>
		<h1>{title}</h1>
		{#if data.place?.name}
			<a class="btn" href={localizeHref(`/countries/${data.place.slug}`)}>
				{m.news_country_page({ name: nameOf(data.place) })}
			</a>
		{:else if !chosen}
			<p class="muted">
				{m.news_intro()}
				<a href={localizeHref('/news/how-we-check')}>{m.check_link()}</a>
			</p>
		{/if}
	</header>
	{#if stories.length}
		<div class="choose">
			<Pills label={m.news_choose_topic()} items={pills} />
			<a class="jump" href="#countries">{m.news_by_country()}</a>
		</div>
	{/if}
</div>

{#if chosen}
	<section class="col stories"><StoryList {stories} places heading="h2" /></section>
{:else if front.lead}
	<section class="col stories">
		<div class={['front', { alone: !front.beside.length }]}>
			<StoryCard story={front.lead} size="lead" heading="h2" />
			{#if front.beside.length}
				<ul class="beside">
					{#each front.beside as story (story.key)}
						<li><StoryCard {story} size="row" heading="h2" /></li>
					{/each}
				</ul>
			{/if}
		</div>
	</section>
	{#if front.cards.length}
		<section class="col stories">
			<div class="section-head"><h2>{m.news_more()}</h2></div>
			<StoryList stories={front.cards} places />
		</section>
	{/if}
	{#if prayers.length}
		<section class="section band">
			<div class="col">
				<div class="section-head">
					<div>
						<h2>{m.news_pray()}</h2>
						<p class="muted">{m.news_pray_note()}</p>
					</div>
					<a href={localizeHref('/pray')}>{m.home_pray()}</a>
				</div>
				<ul class="prayers">
					{#each prayers as story (story.key)}
						<li>
							<p>{story.prayer}</p>
							<a href={localizeHref(`/news/${story.key}`)}>{story.headline}</a>
						</li>
					{/each}
				</ul>
			</div>
		</section>
	{/if}
	{#if data.weekEmail}
		<section id="email" class="section col no-print">
			<EmailSignup {form} title={m.week_email_title()} intro={m.week_email_intro()} />
		</section>
	{/if}
	<NewsMore />
	{#if front.earlier.length}
		<section class="section col">
			<div class="section-head"><h2>{m.news_earlier()}</h2></div>
			<ul class="earlier">
				{#each front.earlier as story (story.key)}
					<li><StoryCard {story} size="row" /></li>
				{/each}
			</ul>
		</section>
	{/if}
{:else}
	<p class="col stories">
		{m.news_none()} <a href={localizeHref('/countries')}>{m.home_explore()}</a>
	</p>
{/if}

{#if data.places.length}
	<section id="countries" class="section band">
		<div class="col">
			<div class="section-head">
				<div>
					<h2>{m.news_by_country()}</h2>
					<p class="muted">{m.news_by_country_note()}</p>
				</div>
			</div>
			<ul class="places">
				{#each data.places as place (place.slug)}
					<li>
						<a
							class="btn"
							href={localizeHref(`/news?country=${place.slug}`)}
							aria-current={place.slug === data.place?.slug ? 'true' : undefined}
						>
							{nameOf(place)}
							<span class="count" aria-hidden="true">{place.count}</span>
							<span class="unseen">{m.news_country_count({ n: String(place.count) })}</span>
						</a>
					</li>
				{/each}
			</ul>
		</div>
	</section>
{/if}

<style>
	.top {
		padding-block-start: clamp(2.5rem, 5vw, 4rem);
	}
	header .btn,
	header p {
		margin-block-start: 0.9rem;
	}
	.choose {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 0.5rem 1.5rem;
		margin-block-start: 1.5rem;
		padding-block-start: 1.5rem;
		border-block-start: 1px solid var(--border);
	}
	/* On a phone the subjects are one row that slides sideways, so the news starts sooner. */
	@media (max-width: 639.98px) {
		.choose {
			display: grid;
		}
		.choose :global(nav) {
			flex-wrap: nowrap;
			overflow-x: auto;
			margin-inline: -1.25rem;
			padding: 4px 1.25rem;
			scrollbar-width: none;
		}
		.choose :global(nav a) {
			flex: none;
		}
	}
	.jump {
		padding-block: 0.6rem;
		font-size: var(--fs-small);
		font-weight: 600;
	}
	.stories {
		padding-block: 2rem clamp(2.5rem, 5vw, 4rem);
	}
	.front {
		display: grid;
		gap: 2.5rem;
	}
	.beside {
		display: grid;
		align-content: start;
	}
	.beside li {
		padding-block: 1.25rem;
		border-block-start: 1px solid var(--border);
	}
	@media (min-width: 900px) {
		.front:not(.alone) {
			grid-template-columns: 1.7fr 1fr;
			gap: 3rem;
		}
		.beside li:first-child {
			padding-block-start: 0;
			border: 0;
		}
	}
	.prayers {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(17rem, 100%), 1fr));
		gap: 2rem 3rem;
	}
	.prayers li {
		padding-block-start: 1.1rem;
		border-block-start: 2px solid var(--gold);
	}
	.prayers p {
		margin-block-end: 0.75rem;
		font: 500 1.1875rem / 1.5 var(--font-display);
	}
	.prayers a {
		font-size: var(--fs-small);
		font-weight: 600;
	}
	.earlier {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(26rem, 100%), 1fr));
		gap: 2rem 3rem;
	}
	.places {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
	}
	.places .btn {
		background: var(--surface);
	}
	.places [aria-current] {
		background: var(--accent-soft);
		border-color: var(--bar-strong);
		color: var(--accent);
	}
	.count {
		color: var(--muted);
		font-size: var(--fs-small);
	}
</style>
