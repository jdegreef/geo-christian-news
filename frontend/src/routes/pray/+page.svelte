<script lang="ts">
	import CopyButton from '#lib/CopyButton.svelte';
	import EmailSignup from '#lib/EmailSignup.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import PrayerWeek from '#lib/PrayerWeek.svelte';
	import { dayName, localDay, weekdayOf } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { turnOn } from '#lib/prayer.ts';
	import { PHOTOS } from '#lib/site.ts';

	let { data, form } = $props();
	const today = localDay(() => data.day);
	const turn = $derived(turnOn(data.countries, today.current));
	const next = $derived(
		[1, 2, 3, 4, 5, 6].flatMap((ahead) => {
			const found = turnOn(data.countries, today.current + ahead);
			return found ? { ...found, ahead, weekday: weekdayOf(today.current + ahead) } : [];
		})
	);
</script>

<PageHead
	title={m.nav_pray()}
	description={m.pray_intro()}
	listed={data.countries.some((c) => c.finished)}
/>
{#snippet prayer()}
	{#if turn}
		<p class="eyebrow">{dayName(today.weekday)}, {m.today()}</p>
		<h1>{m.pray_today_for({ name: turn.country.name })}</h1>
		<h2>{turn.prayer.title}</h2>
		<p class="text">{turn.prayer.text}</p>
		<div class="actions">
			<CopyButton
				text={`${m.pray_today_for({ name: turn.country.name })}\n${turn.prayer.title}\n${turn.prayer.text}`}
				label={m.pray_copy()}
			/>
			<a class="btn" href={localizeHref(`/countries/${turn.country.slug}`)}>
				{m.about_country({ name: turn.country.name })}
			</a>
		</div>
	{/if}
{/snippet}

{#if turn}
	{const { photo, slug } = $derived(turn.country)}
	{#if photo}
		<!-- A new country is a new photo, so it starts afresh. -->
		{#key slug}
			<PhotoHero photos={[photo]} folder="{PHOTOS}/{slug}" children={prayer} tall />
		{/key}
	{:else}
		<section class="section band"><div class="col">{@render prayer()}</div></section>
	{/if}
{/if}

{#if data.email.open}
	<section class="section" id="email">
		<div class="col"><EmailSignup {form} /></div>
	</section>
{/if}

<div class="more col">
	<details class="fold">
		<summary>{m.pray_more()}</summary>
		<section>
			<div class="section-head">
				<div>
					<h2>{m.pray_next()}</h2>
					<p class="muted">{m.pray_intro()}</p>
				</div>
			</div>
			<ol class="next">
				{#each next as day (day.ahead)}
					<li class="card">
						<p class="eyebrow muted">
							{dayName(day.weekday)}{day.ahead === 1 ? `, ${m.tomorrow()}` : ''}
						</p>
						<h3>{day.country.name}</h3>
						<p class="about">{day.prayer.title}</p>
						<p>{day.prayer.text}</p>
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
			{#each data.countries as country (country.slug)}
				<details class="card">
					<summary>{country.name}</summary>
					<PrayerWeek prayers={country.prayers} today={today.weekday} />
				</details>
			{/each}
		</section>
	</details>
</div>

<style>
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
