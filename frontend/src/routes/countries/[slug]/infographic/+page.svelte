<script lang="ts">
	import MadePicture from '#lib/MadePicture.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { percent } from '#lib/numbers.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { SITE_HOST } from '#lib/site.ts';
	import { infographic, onePage } from '#lib/slides/infographic.ts';

	let { data } = $props();
	const country = $derived(data.country);
	const home = $derived(`/countries/${country.slug}`);
	const page = $derived(onePage(country, data.chosen));
	const slide = $derived(infographic(country, page));
	const title = $derived(m.info_country_title({ name: country.name }));
	const address = $derived(`https://${SITE_HOST}${localizeHref(`${home}/infographic`)}`);
</script>

<!-- Never in search engines: it repeats the country page. -->
<PageHead {title} listed={false} />

<div class="section col">
	<div class="no-print">
		<p class="eyebrow">
			<a href={localizeHref(home)}>{m.about_country({ name: country.name })}</a>
		</p>
		<h1>{title}</h1>
		<p class="intro">{m.info_country_intro()}</p>
	</div>
	<div class="layout">
		<div class="sheet">
			<!-- 300 dots an inch on A4. -->
			<MadePicture
				{slide}
				width={2480}
				file="{country.slug}-infographic.jpg"
				words={m.info_send({ name: country.name, address })}
				alt={m.info_alt({ title: page.title })}
			>
				{#snippet more()}
					<button class="btn" onclick={() => window.print()}>{m.print()}</button>
				{/snippet}
			</MadePicture>
		</div>
		<section class="words no-print">
			<h2>{m.info_words()}</h2>
			<p><b>{country.headline}</b></p>
			<ul>
				{#each page.numbers as n (n.label)}
					<li><b>{n.value}</b> {n.label} <SourceLine sources={[n.source]} /></li>
				{/each}
				{#if page.note}
					<li>{page.note.text} <SourceLine sources={[page.note.source]} /></li>
				{/if}
			</ul>
			{#if page.people}
				<h3>{m.of_100({ name: country.name })}</h3>
				<p>{page.people.groups.map((group) => group.label).join(', ')}</p>
				<SourceLine sources={page.people.sources} />
			{/if}
			{#if page.change.length}
				<h3>{m.info_change()}</h3>
				<ul>
					{#each page.change as figure (figure.year)}
						<li>
							{figure.year}: <b>{percent(figure.value)}</b>
							{#if figure.projection}({m.info_projected()}){/if}
							<SourceLine sources={[figure.source]} />
						</li>
					{/each}
				</ul>
			{/if}
			<h3>{m.info_story()}</h3>
			<ul>
				{#each page.history as line (line.place)}
					<li><b>{line.label}:</b> {line.text} <SourceLine sources={[line.source]} /></li>
				{/each}
			</ul>
			<h3>{m.info_facts()}</h3>
			<ul>
				{#each page.facts as fact (fact.place)}
					<li>{fact.text} <SourceLine sources={[fact.source]} /></li>
				{/each}
			</ul>
		</section>
	</div>
</div>

<style>
	.eyebrow {
		margin-block-end: 0.6rem;
	}
	.intro {
		margin-block: 1rem 2rem;
		font-size: 1.125rem;
	}
	.layout {
		display: grid;
		gap: 2.5rem 3.5rem;
	}
	h3 {
		margin-block: 1.75rem 0.4rem;
	}
	h2 + p {
		margin-block-start: 0.75rem;
	}
	li {
		padding-block: 0.6rem;
		border-block-end: 1px solid var(--border);
	}
	@media (min-width: 900px) {
		.layout {
			grid-template-columns: 1.35fr 1fr;
			align-items: start;
		}
	}
	/* The picture is the whole sheet of paper. */
	@media print {
		@page {
			size: A4;
			margin: 0;
		}
		.col {
			max-width: none;
			padding: 0;
		}
		.layout {
			display: block;
		}
		.sheet :global(.picture) {
			height: 100vh;
			border: 0;
			border-radius: 0;
		}
	}
</style>
