<script lang="ts">
	import LinkCards from '#lib/LinkCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import PhotoHero from '#lib/PhotoHero.svelte';
	import { dayName, localDay } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS } from '#lib/site.ts';

	let { data } = $props();
	const today = localDay(() => data.day);
</script>

<PageHead
	title="{m.persecution_week()}. {m.persecution_title()}"
	description={m.persecution_week_intro()}
	listed={data.finished}
	photo={data.photo}
/>

{#snippet opening()}
	<p class="eyebrow"><a href={localizeHref('/persecution')}>{m.persecution_title()}</a></p>
	<h1>{m.persecution_week()}</h1>
	<p class="lead">{m.persecution_week_intro()}</p>
{/snippet}

{#if data.photo}
	<PhotoHero photos={[data.photo]} folder="{PHOTOS}/{data.photo.folder}" children={opening} />
{:else}
	<section class="section band"><div class="col">{@render opening()}</div></section>
{/if}

<div class="section col">
	<ol>
		{#each data.week as { title, text, read, topic }, weekday (topic)}
			{const now = $derived(weekday === today.weekday)}
			<li class={{ now }} id="day-{weekday}" aria-current={now ? 'date' : undefined}>
				<p class="eyebrow">{dayName(weekday)}{now ? `, ${m.today()}` : ''}</p>
				<div>
					<h2>{title}</h2>
					<p class="text">{text}</p>
					<p class="small muted">
						{m.persecution_read({ verse: read })}.
						<a href={localizeHref(`/persecution/${topic}`)}>{m.persecution_behind()}</a>
					</p>
				</div>
			</li>
		{/each}
	</ol>
	<p><a class="btn" href={localizeHref('/persecution/pray/print')}>{m.persecution_print()}</a></p>
</div>
<section class="section band">
	<div class="col">
		<LinkCards
			cards={[
				{
					path: '/persecution/day-of-prayer',
					title: m.persecution_day_title(),
					summary: m.persecution_day_intro()
				},
				{ path: '/pray', title: m.nav_pray(), summary: m.persecution_pray_world() }
			]}
		/>
	</div>
</section>

<style>
	.eyebrow a {
		color: inherit;
	}
	ol {
		max-width: 56rem;
		margin-block-end: 2rem;
	}
	li {
		display: grid;
		gap: 0.25rem 1.5rem;
		padding: 1.75rem 1.25rem;
		border-block-end: 1px solid var(--border);
	}
	li > .eyebrow {
		padding-block-start: 0.4rem;
		color: var(--muted);
	}
	.now {
		border: 1px solid var(--accent-soft-border);
		border-radius: var(--radius-card);
		background: var(--accent-soft);
	}
	.now > .eyebrow {
		color: var(--accent);
	}
	.text {
		margin-block: 0.5rem 0.75rem;
		font-size: 1.125rem;
	}
	@media (min-width: 700px) {
		li {
			grid-template-columns: 9rem minmax(0, 1fr);
		}
	}
</style>
