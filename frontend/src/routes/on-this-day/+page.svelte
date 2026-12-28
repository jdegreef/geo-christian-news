<script lang="ts">
	import Anniversaries from '#lib/Anniversaries.svelte';
	import NewsMore from '#lib/NewsMore.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { calendarDay, dayOf, isoDay, localDay, monthOf } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const today = localDay(() => data.today);
	const day = $derived(data.chosen ?? today.current);
	const on = $derived(data.events.filter(({ date }) => dayOf(date) === day));
	const ahead = $derived(
		data.events.filter(({ date }) => {
			const its = dayOf(date) ?? 0;
			return its > day && its <= day + 6;
		})
	);
	const link = (to: number) => `${localizeHref('/on-this-day')}?day=${isoDay(to)}`;
</script>

<PageHead title={m.day_title()} description={m.day_intro()} listed={false} />
<div class="section col">
	<p class="eyebrow muted">{m.day_title()}</p>
	<h1><time datetime={isoDay(day)}>{calendarDay(day)}</time></h1>
	<p class="muted intro">{m.day_intro()}</p>
	<nav aria-label={m.day_title()} data-sveltekit-noscroll>
		<a class="btn" href={link(day - 1)}>{m.day_before()}</a>
		<a class="btn" href={link(day + 1)}>{m.day_after()}</a>
		{#if day !== today.current}
			<a class="btn" href={localizeHref('/on-this-day')}>{m.day_today()}</a>
		{/if}
	</nav>
	{#if on.length}<Anniversaries events={on} />{:else}<p>{m.day_none()}</p>{/if}
	<p class="small muted note">{m.day_dates_note()}</p>
</div>

<section class="section band">
	<div class="col">
		<div class="section-head"><h2>{m.day_next()}</h2></div>
		<Anniversaries events={ahead} dated />
		<h2 class="months">{m.day_months()}</h2>
		<ul>
			{#each { length: 12 }, i (i)}
				<li>
					<a class="btn" href={localizeHref(`/on-this-day/${i + 1}`)}>{monthOf(i + 1)}</a>
				</li>
			{/each}
		</ul>
	</div>
</section>
<NewsMore />

<style>
	h1 {
		margin-block: 0.4rem 0.75rem;
	}
	nav,
	ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem;
	}
	nav {
		margin-block: 1.5rem 2rem;
	}
	.note {
		margin-block-start: 1.5rem;
	}
	.months {
		margin-block: 3.5rem 1.25rem;
	}
</style>
