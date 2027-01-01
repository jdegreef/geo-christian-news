<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import CopyButton from '#lib/CopyButton.svelte';
	import EmailSignup from '#lib/EmailSignup.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PlaceMap from '#lib/PlaceMap.svelte';
	import PrayerWeek from '#lib/PrayerWeek.svelte';
	import { dayName, isoDay, localDay, longDay, weekdayOf } from '#lib/dates.svelte.ts';
	import { MEASURES } from '#lib/measures.ts';
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { prayerOn } from '#lib/prayer.ts';
	import { numbered } from '#lib/references.ts';
	import References from '#lib/References.svelte';
	import { PHOTOS } from '#lib/site.ts';
	import type { Figure } from '#lib/types.ts';

	let { data, form } = $props();
	const today = localDay(() => data.today);
	const turn = $derived(prayerOn(data.days, data.chosen ?? today.current, data.today));
	const next = $derived(
		turn ? data.days.filter(({ day }) => day > turn.day && day <= turn.day + 6) : []
	);
	const background = $derived(turn?.background ?? []);
	const points = $derived(turn?.points ?? []);
	const figures = $derived(turn?.figures ?? []);
	const references = $derived(
		numbered([...background.flatMap(({ sources }) => sources), ...figures.map((f) => f.source)])
	);
	/** A figure as readers see it, and what it counts. */
	const shown = ({ measure, value, year }: Figure) => {
		const when = { year: String(year) };
		if (measure === 'population') return [MEASURES.population.show(value), m.population(when)];
		if (measure === 'pressure') return [String(value), m.pressure_score(when)];
		return [
			percent(value),
			measure === 'poverty' ? m.poverty_share(when) : m.christian_share(when)
		];
	};
	const copied = $derived(
		turn &&
			[
				m.pray_today_for({ name: turn.in_sentence }),
				turn.title,
				turn.text,
				...(points.length ? ['', m.pray_points(), ...points.map((p) => `• ${p}`)] : [])
			].join('\n')
	);
	const isToday = $derived(data.chosen === undefined || data.chosen === today.current);
</script>

<PageHead title={m.nav_pray()} description={m.pray_intro()} listed={false} />
{#snippet weeks()}
	{#each data.countries as country (country.slug)}
		<details class="card">
			<summary>{country.name}</summary>
			<PrayerWeek prayers={country.prayers} today={today.weekday} />
		</details>
	{/each}
{/snippet}
{#snippet prayer()}
	{#if turn}
		<p class="eyebrow">
			{isToday ? `${dayName(weekdayOf(turn.day))}, ${m.today()}` : longDay(turn.day)}
		</p>
		<h1>{m.pray_today_for({ name: turn.in_sentence })}</h1>
		<h2>{turn.title}</h2>
		<p class="text">{turn.text}</p>
		<div class="actions">
			<CopyButton text={copied ?? ''} label={m.pray_copy()} />
			{#if points.length}
				<a class="btn" href="#behind">{m.pray_behind_link()}</a>
			{/if}
			{#if turn.has_page}
				<a class="btn" href={localizeHref(`/countries/${turn.slug}`)}>
					{m.about_country({ name: turn.in_sentence })}
				</a>
			{/if}
			{#if !isToday}
				<a class="btn" href={localizeHref('/pray')}>{m.pray_todays()}</a>
			{/if}
		</div>
	{/if}
{/snippet}

{#if turn}
	{const { photo, slug } = $derived(turn)}
	{#if photo}
		<!-- A new country is a new photo, so it starts afresh. -->
		{#key slug}
			<PhotoHero photos={[photo]} folder="{PHOTOS}/{slug}" children={prayer} tall />
		{/key}
	{:else}
		<section class="section band">
			<div class="placed col">
				<div>{@render prayer()}</div>
				<PlaceMap {slug} />
			</div>
		</section>
	{/if}
{/if}

{#if turn && points.length}
	<section class="section" id="behind">
		<div class="behind col">
			<div>
				<h2>{m.pray_background()}</h2>
				{#each background as { text, sources } (text)}
					<p>{text}<Cite {sources} {references} /></p>
				{/each}
			</div>
			<div class="card points">
				<h2>{m.pray_points()}</h2>
				<ul>
					{#each points as point (point)}
						<li>{point}</li>
					{/each}
				</ul>
			</div>
			{#if figures.length}
				<div class="wide">
					<h2>{m.pray_figures()}</h2>
					{#if figures.length > 1}<p class="small muted">{m.pray_figures_note()}</p>{/if}
					<dl>
						{#each figures as figure (figure.measure)}
							{const [value, label] = $derived(shown(figure))}
							<div>
								<dt>{value}</dt>
								<dd>{label}<Cite sources={[figure.source]} {references} /></dd>
							</div>
						{/each}
					</dl>
				</div>
			{/if}
			<div class="wide"><References {references} /></div>
		</div>
	</section>
{/if}

{#if data.email.open}
	<section class="section" id="email">
		<div class="col"><EmailSignup {form} /></div>
	</section>
{/if}

{#if turn}
	<div class="more col">
		<p>
			<a href={localizeHref('/learn/thirty-days')}>{m.learn_journey_link()}</a>
			{m.learn_journey_intro()}
		</p>
		<details class="fold">
			<summary>{m.pray_more()}</summary>
			<section>
				<div class="section-head">
					<div>
						<h2>{m.pray_next()}</h2>
						<p class="muted">{m.pray_world_intro()}</p>
					</div>
					<a href={localizeHref('/pray/calendar')}>{m.pray_calendar_see()}</a>
				</div>
				<ol class="next">
					{#each next as day (day.day)}
						<li class="card">
							<p class="eyebrow muted">
								{longDay(day.day)}{day.day === today.current + 1 ? `, ${m.tomorrow()}` : ''}
							</p>
							<h3><a href="?day={isoDay(day.day)}">{day.name}</a></h3>
							<p class="about">{day.title}</p>
							<p>{day.text}</p>
						</li>
					{/each}
				</ol>
			</section>
			<section>
				<div class="section-head">
					<div>
						<h2>{m.pray_weeks()}</h2>
						<p class="muted">{m.pray_weeks_intro()}</p>
					</div>
				</div>
				{@render weeks()}
			</section>
		</details>
	</div>
{:else}
	<!-- This language has no prayers for the world round yet, only each country's week. -->
	<section class="section col">
		<h1>{m.pray_weeks()}</h1>
		<p class="weeks-intro muted">{m.pray_weeks_intro()}</p>
		<h2 class="unseen">{m.nav_countries()}</h2>
		{@render weeks()}
	</section>
{/if}

<style>
	.placed {
		display: grid;
		align-items: center;
		gap: 2.5rem;
	}
	@media (min-width: 768px) {
		.placed {
			grid-template-columns: 1fr 1fr;
			min-height: min(60svh, 36rem);
		}
	}
	h3 a {
		color: inherit;
	}
	.eyebrow {
		margin-block-end: 0.6rem;
	}
	h1 + h2 {
		margin-block: 1.25rem 0.4rem;
	}
	.text {
		max-width: 46ch;
		font-size: clamp(1.25rem, 2vw, 1.4rem);
		line-height: 1.6;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem;
		margin-block-start: 1.5rem;
	}
	.behind {
		display: grid;
		gap: 2rem 3rem;
	}
	@media (min-width: 768px) {
		.behind {
			grid-template-columns: 3fr 2fr;
			align-items: start;
		}
		.wide {
			grid-column: 1 / -1;
		}
	}
	.behind p {
		max-width: 60ch;
		margin-block-start: 0.9rem;
	}
	.points {
		padding: 1.5rem;
	}
	.points ul {
		margin-block-start: 0.75rem;
		padding-inline-start: 1.2rem;
		list-style: disc;
	}
	.points li {
		padding-block: 0.3rem;
	}
	.behind dl {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(11rem, 100%), 1fr));
		gap: 1.25rem 2rem;
		margin-block-start: 0.9rem;
	}
	dt {
		font: 600 1.75rem / 1.2 var(--font-display);
	}
	dd {
		margin: 0;
		color: var(--muted);
		font-size: var(--fs-small);
	}
	.next {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1rem;
	}
	.next li {
		padding: 1.25rem;
	}
	.next h3 {
		margin-block-start: 0.25rem;
	}
	.weeks-intro {
		margin-block: 0.5rem 1.5rem;
	}
	.about {
		margin-block-end: 0.4rem;
		font-weight: 600;
	}
	.more {
		padding-block: 2rem;
	}
	.fold > section {
		padding-block: 2.5rem 1.5rem;
	}
	.card + .card:is(details) {
		margin-block-start: 0.75rem;
	}
	summary {
		padding: 0.9rem 1.25rem;
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
		cursor: pointer;
	}
	.fold > summary {
		padding-inline: 0;
		color: var(--muted);
		font: 600 var(--fs-body) / 1.5 var(--font-sans);
	}
	.card > :global(ol) {
		padding: 0 1.25rem 1.25rem;
	}
</style>
