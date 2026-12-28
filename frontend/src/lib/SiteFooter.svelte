<script lang="ts">
	import SiteLogo from '#lib/SiteLogo.svelte';
	import { page } from '$app/state';
	import { COLLECTIONS } from '#lib/collections.ts';
	import { MORE, SECTIONS, TOOLS } from '#lib/nav.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { hasSection } from '#lib/languages.ts';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	const links = [
		...[...SECTIONS, ...MORE].map(({ path, label }) => ({ path, label })),
		{ path: '/guides', label: m.guides_title },
		{ path: '/learn', label: m.learn_title },
		{ path: '/articles', label: m.articles },
		...COLLECTIONS.map(({ path, title }) => ({ path, label: title })),
		{ path: '/photos', label: m.nav_photos },
		{ path: '/mission-moment', label: m.moment },
		{ path: '/children', label: m.children_title },
		...TOOLS,
		{ path: '/news/how-we-check', label: m.check_link }
	].filter(({ path }) => hasSection(path, getLocale()));

	// The form then knows which page the mistake is on.
	const report = $derived(
		localizeHref('/report') +
			(page.route.id === '/report' ? '' : `?page=${encodeURIComponent(page.url.pathname)}`)
	);
</script>

<footer>
	<div class="grid col">
		<div>
			<SiteLogo />
			<p class="tagline">{m.tagline()}</p>
			<p class="small muted">{m.footer_tagline()}</p>
		</div>
		<nav aria-labelledby="footer-explore">
			<h2 id="footer-explore">{m.footer_explore()}</h2>
			<ul class="long">
				{#each links as { path, label } (path)}
					<li><a href={localizeHref(path)}>{label()}</a></li>
				{/each}
				<li><a href={report} rel="nofollow">{m.report_title()}</a></li>
			</ul>
		</nav>
		<nav aria-labelledby="footer-family">
			<h2 id="footer-family">{m.footer_family()}</h2>
			<ul>
				<li><a href="https://ochorus.com/">Ochorus</a><br />{m.footer_ochorus()}</li>
				<li><a href="https://openwordbible.org/">Open Word Bible</a><br />{m.footer_owb()}</li>
			</ul>
		</nav>
	</div>
</footer>

<style>
	footer {
		position: relative;
		background: var(--surface-2);
		border-block-start: 1px solid var(--border);
	}
	/* Ochorus's footer edge: indigo running into gold. */
	footer::before {
		content: '';
		position: absolute;
		inset: 0 0 auto;
		height: 2px;
		background: linear-gradient(90deg, var(--accent) 55%, var(--gold));
	}
	.grid {
		display: grid;
		gap: 2rem;
		padding-block: 2.5rem;
	}
	.tagline {
		margin-block: 0.9rem 0.25rem;
		font: 600 var(--fs-h3) / 1.3 var(--font-display);
	}
	h2 {
		margin-block-end: 0.5rem;
		font: 600 var(--fs-small) / 1.5 var(--font-sans);
		text-transform: uppercase;
		letter-spacing: 0.05em;
	}
	.long {
		columns: 2 8rem;
	}
	li {
		break-inside: avoid;
		font-size: var(--fs-small);
		line-height: 1.5;
		color: var(--muted);
		padding-block: 0.3rem;
	}
	li a {
		display: inline-block;
		padding-block: 0.15rem;
		color: var(--text);
	}
	@media (min-width: 768px) {
		.grid {
			grid-template-columns: 1.2fr 1.2fr 1fr;
		}
	}
</style>
