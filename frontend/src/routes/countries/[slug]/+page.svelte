<script lang="ts">
	import { onMount } from 'svelte';
	import Compare from '#lib/Compare.svelte';
	import HundredPeople from '#lib/HundredPeople.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale } from '#lib/paraglide/runtime.js';
	import { figure, type Line, type Source } from '#lib/types.ts';

	let { data } = $props();
	const country = $derived(data.country);
	const share = $derived(figure(country.figures, 'christian_share', 2020));
	const muslims = $derived(figure(country.figures, 'muslim_share', 2020));

	const number = $derived(new Intl.NumberFormat(getLocale(), { notation: 'compact' }));
	const order = ['christians', 'christian_share', 'christian_growth', 'muslim_growth'];
	const numbers = $derived(
		country.figures
			.toSorted((a, b) => order.indexOf(a.measure) - order.indexOf(b.measure))
			.flatMap((f) => {
				const year = String(f.year);
				switch (f.measure) {
					case 'christians':
						return { f, value: number.format(f.value), label: m.christians({ year }) };
					case 'christian_share':
						return {
							f,
							value: `${f.value}%`,
							label: f.projection ? m.projected_share({ year }) : m.christian_share({ year })
						};
					case 'christian_growth':
						return { f, value: `+${f.value}%`, label: m.christian_growth({ year }) };
					case 'muslim_growth':
						return { f, value: `+${f.value}%`, label: m.muslim_growth({ year }) };
					default:
						return [];
				}
			})
	);

	const sources = $derived([
		...new Map<string, Source>(
			[...country.figures, ...country.history, ...country.facts].map((x) => [
				x.source.key,
				x.source
			])
		).values()
	]);

	// The server guesses the day in UTC; the reader's own clock corrects it.
	let localDay = $state<number>();
	onMount(() => {
		localDay = new Date().getDay();
	});
	const weekday = $derived(localDay ?? data.weekday);
	// 4 January 1970 was a Sunday.
	const dayName = (day: number) =>
		new Intl.DateTimeFormat(getLocale(), { weekday: 'long', timeZone: 'UTC' }).format(
			Date.UTC(1970, 0, 4 + day)
		);
	const shortDate = (iso: string) =>
		new Intl.DateTimeFormat(getLocale(), { dateStyle: 'medium', timeZone: 'UTC' }).format(
			new Date(iso)
		);

	let copied = $state<string>();
	let blocked = $state(false);
	async function copy({ text, source }: Line) {
		try {
			await navigator.clipboard.writeText(
				`${text}\n${m.source()}: ${source.publisher}, ${source.title}, ${source.url}`
			);
			copied = text;
			blocked = false;
		} catch {
			copied = undefined;
			blocked = true;
		}
	}
</script>

<svelte:head>
	<title>{country.name} | {m.site_name()}</title>
	{#if country.summary}<meta name="description" content={country.summary} />{/if}
	{#if !country.finished}<meta name="robots" content="noindex" />{/if}
</svelte:head>

<section class="band deep">
	<div class="in hero">
		<div>
			<h1>{country.headline || country.name}</h1>
			{#if country.summary}<p>{country.summary}</p>{/if}
		</div>
		{#if share && muslims}
			<HundredPeople name={country.name} christian={share.value} muslim={muslims.value} />
		{/if}
	</div>
</section>

<section class="band">
	<div class="in">
		<h2>{m.numbers()}</h2>
		<ul class="figs">
			{#each numbers as n (n.label)}
				<li>
					<b>{n.value}</b>{n.label}
					<a class="src" href={n.f.source.url}>{n.f.source.publisher}</a>
				</li>
			{/each}
		</ul>
	</div>
</section>

{#if country.stories.length}
	<section class="band field">
		<div class="in">
			<h2>{m.news()}</h2>
			<ul class="news">
				{#each country.stories as story (story.key)}
					<li>
						<time datetime={story.date}>{shortDate(story.date)}</time>
						<div>
							<h3>{story.headline}</h3>
							<p>{story.summary}</p>
							<span class="src">
								{m.read_more()}
								{#each story.links as link, i (link.url)}{i ? ', ' : ''}<a href={link.url}>
										{link.publisher}
									</a>{/each}
							</span>
						</div>
					</li>
				{/each}
			</ul>
		</div>
	</section>
{/if}

{#if country.prayers.length}
	<section class="band deep">
		<div class="in">
			<h2>{m.pray()}</h2>
			<ol class="days">
				{#each country.prayers as prayer (prayer.weekday)}
					{const now = $derived(prayer.weekday === weekday)}
					<li class={{ now }} aria-current={now ? 'date' : undefined}>
						<small>{dayName(prayer.weekday)}{now ? `, ${m.today()}` : ''}</small>
						<h3>{prayer.title}</h3>
						<p>{prayer.text}</p>
					</li>
				{/each}
			</ol>
		</div>
	</section>
{/if}

{#if country.history.length}
	<section class="band">
		<div class="in">
			<h2>{m.history()}</h2>
			<ol class="time">
				{#each country.history as line (line.text)}
					<li>
						<b>{line.label}</b>
						<p>{line.text} <a class="src" href={line.source.url}>{line.source.publisher}</a></p>
					</li>
				{/each}
			</ol>
		</div>
	</section>
{/if}

{#if country.facts.length}
	<section class="band field">
		<div class="in">
			<h2>{m.facts()}</h2>
			<p>{m.facts_intro()}</p>
			<ul class="facts">
				{#each country.facts as fact (fact.text)}
					<li>
						<p>{fact.text}</p>
						<a class="src" href={fact.source.url}>{fact.source.publisher}, {fact.source.title}</a>
						<button onclick={() => copy(fact)}>
							{copied === fact.text ? m.copied() : m.copy()}
						</button>
					</li>
				{/each}
			</ul>
			<p role="status">{blocked ? m.copy_blocked() : ''}</p>
		</div>
	</section>
{/if}

<section class="band">
	<div class="in">
		<h2>{m.compare()}</h2>
		<Compare countries={data.countries} current={country.slug} />
	</div>
</section>

<footer class="band deep">
	<div class="in">
		<h2>{m.sources()}</h2>
		<p>{m.sources_note()}</p>
		<ul class="sources">
			{#each sources as source (source.key)}
				<li><a href={source.url}>{source.publisher}, {source.title}</a></li>
			{/each}
		</ul>
	</div>
</footer>

<style>
	.hero {
		display: grid;
		gap: 28px clamp(28px, 5vw, 72px);
		align-items: center;
	}
	.hero p {
		margin-block-start: 16px;
		font-size: 19px;
	}
	.figs {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
		gap: 24px;
	}
	.figs b {
		display: block;
		font-size: clamp(34px, 4vw, 48px);
		line-height: 1;
		font-weight: 800;
	}
	.figs a {
		display: block;
	}
	.news li {
		display: grid;
		gap: 4px 28px;
		padding-block: 20px;
		border-block-start: 1px solid var(--line);
	}
	time {
		font-weight: 700;
		color: var(--hot);
	}
	.days,
	.facts {
		display: grid;
		gap: 0 36px;
	}
	.days li {
		padding-block: 16px;
		border-block-start: 1px solid #6271c9;
	}
	.days .now {
		background: #fff;
		color: #171c45;
		padding: 18px;
	}
	.days .now small {
		color: #4a5080;
	}
	.time li {
		display: grid;
		grid-template-columns: 5em minmax(0, 1fr);
		gap: 16px;
		padding-block: 14px;
		border-block-start: 1px solid var(--line);
	}
	.time b {
		font-size: 24px;
		line-height: 1.1;
	}
	.facts {
		gap: 24px 36px;
		margin-block: 24px 16px;
	}
	.facts li {
		display: flex;
		flex-direction: column;
		gap: 8px;
		padding-block-start: 16px;
		border-block-start: 3px solid var(--mid);
	}
	.facts p {
		font-size: 20px;
		line-height: 1.35;
		font-weight: 500;
	}
	.facts button {
		align-self: start;
		margin-block-start: auto;
	}
	.sources li {
		padding-block: 7px;
		overflow-wrap: anywhere;
	}
	@media (min-width: 680px) {
		.hero {
			grid-template-columns: 1.05fr 1fr;
		}
		.news li {
			grid-template-columns: 7em minmax(0, 1fr);
		}
		.days,
		.facts {
			grid-template-columns: repeat(2, 1fr);
		}
	}
	@media (min-width: 960px) {
		.facts {
			grid-template-columns: repeat(3, 1fr);
		}
	}
</style>
