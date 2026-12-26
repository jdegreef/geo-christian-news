<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import { dayAndMonth, isoDay, monthName } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const months = $derived([...Map.groupBy(data.days, ({ day }) => monthName(day))]);
</script>

<!-- A list of links and no more, so it stays out of search engines. -->
<PageHead title={m.pray_calendar()} description={m.pray_calendar_intro()} listed={false} />

<div class="section col">
	<h1>{m.pray_calendar()}</h1>
	<p class="lead muted">{m.pray_calendar_intro()}</p>
	{#each months as [month, days] (month)}
		<section>
			<h2>{month}</h2>
			<ol>
				{#each days as { day, slug, name, title } (slug)}
					<li>
						<a href="{localizeHref('/pray')}?day={isoDay(day)}">
							<time class="small muted" datetime={isoDay(day)}>{dayAndMonth(day)}</time>
							<span><strong>{name}</strong><span class="small muted">{title}</span></span>
						</a>
					</li>
				{/each}
			</ol>
		</section>
	{/each}
</div>

<style>
	.lead {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	section {
		margin-block-start: 3rem;
	}
	ol {
		columns: 19rem;
		column-gap: 2.5rem;
		margin-block-start: 0.75rem;
	}
	li {
		break-inside: avoid;
		border-block-end: 1px solid var(--border);
	}
	a {
		display: grid;
		grid-template-columns: 4rem 1fr;
		align-items: baseline;
		padding-block: 0.6rem;
		color: inherit;
	}
	a:hover {
		text-decoration: none;
	}
	a:hover strong {
		color: var(--accent);
	}
	a > span > * {
		display: block;
	}
	strong {
		font-weight: 600;
	}
</style>
