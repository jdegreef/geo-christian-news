<script lang="ts">
	import SiteLogo from '#lib/SiteLogo.svelte';
	import { page } from '$app/state';
	import { FOOTER } from '#lib/nav.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { hasSection } from '#lib/languages.ts';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	const groups = FOOTER.map(({ title, links }) => ({
		title,
		links: links.filter(({ path }) => hasSection(path, getLocale()))
	})).filter(({ links }) => links.length);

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
		{#each groups as { title, links }, i (title)}
			<nav aria-labelledby="footer-{i}">
				<h2 id="footer-{i}">{title()}</h2>
				<ul>
					{#each links as { path, label } (path)}
						<li><a href={localizeHref(path)}>{label()}</a></li>
					{/each}
					{#if i === groups.length - 1}
						<li><a href={report} rel="nofollow">{m.report_title()}</a></li>
					{/if}
				</ul>
			</nav>
		{/each}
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
	li {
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
	/* Two lists side by side on a phone, under the name. */
	@media (min-width: 380px) {
		.grid {
			grid-template-columns: 1fr 1fr;
		}
		.grid > :first-child {
			grid-column: 1 / -1;
		}
	}
	@media (min-width: 768px) {
		.grid {
			grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr));
		}
	}
</style>
