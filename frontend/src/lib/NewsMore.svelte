<script lang="ts">
	import { page } from '$app/state';
	import { m } from '#lib/paraglide/messages.js';
	import { deLocalizeHref, localizeHref } from '#lib/paraglide/runtime.js';

	/** The pages that grow out of the news. On one of them, the way to the others. */
	const PAGES = [
		{ path: '/news/week', title: m.week_title, intro: m.week_intro },
		{ path: '/news/behind', title: m.behind_title, intro: m.behind_intro },
		{ path: '/news/timelines', title: m.timelines_title, intro: m.timelines_intro },
		{ path: '/news/good', title: m.good_title, intro: m.good_intro },
		{ path: '/on-this-day', title: m.day_title, intro: m.day_intro },
		{ path: '/church-calendar', title: m.year_title, intro: m.year_intro }
	];
	const others = $derived(
		PAGES.filter(({ path }) => !deLocalizeHref(page.url.pathname).startsWith(path))
	);
</script>

<section class="section col no-print">
	<div class="section-head">
		<div>
			<h2>{m.more_title()}</h2>
			<p class="muted">{m.more_intro()}</p>
		</div>
	</div>
	<ul>
		{#each others as { path, title, intro } (path)}
			<li>
				<a class="card" href={localizeHref(path)}>
					<h3>{title()}</h3>
					<p class="small muted">{intro()}</p>
				</a>
			</li>
		{/each}
	</ul>
</section>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(18rem, 100%), 1fr));
		gap: 1rem;
	}
	a {
		display: block;
		height: 100%;
		padding: 1.15rem 1.25rem 1.25rem;
		color: var(--text);
	}
	a:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
		text-decoration: none;
	}
	h3 + p {
		margin-block-start: 0.35rem;
	}
</style>
