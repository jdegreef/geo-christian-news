<script lang="ts">
	import Compare from '#lib/Compare.svelte';
	import CountryCards from '#lib/CountryCards.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { localWeekday } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const weekday = localWeekday(() => data.weekday);
	const prayer = $derived(data.pray?.prayers.find((p) => p.weekday === weekday.current));
</script>

<PageHead description={m.home_intro()} />

<section class="hero">
	<img
		src="/photos/uganda-church-1600.webp"
		srcset="/photos/uganda-church-900.webp 900w, /photos/uganda-church-1600.webp 1600w"
		sizes="max(100vw, 120svh)"
		width="1600"
		height="1045"
		alt={m.photo_alt()}
		fetchpriority="high"
	/>
	<div class="words col">
		<h1>{m.home_title()}</h1>
		<p class="intro">{m.home_intro()}</p>
		<div class="actions">
			<a class="btn light" href={localizeHref('/countries')}>{m.home_explore()}</a>
			<a class="btn clear" href={localizeHref('/pray')}>{m.home_pray()}</a>
		</div>
		<p class="credit">{m.photo_credit()}</p>
	</div>
</section>

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.nav_countries()}</h2>
				<p class="muted">{m.countries_intro()}</p>
			</div>
			<a href={localizeHref('/countries')}>{m.see_countries()}</a>
		</div>
		<CountryCards countries={data.countries} />
	</div>
</section>

{#if data.pray && prayer}
	<section class="pray section">
		<div class="col">
			<h2 class="eyebrow">{m.pray_title({ name: data.pray.name })}</h2>
			<p class="title">{prayer.title}</p>
			<p class="text">{prayer.text}</p>
			<a class="btn" href={localizeHref('/pray')}>{m.pray_for({ name: data.pray.name })}</a>
		</div>
	</section>
{/if}

<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h2>{m.compare()}</h2>
				<p class="muted">{m.compare_intro()}</p>
			</div>
			<a href={localizeHref('/compare')}>{m.see_compare()}</a>
		</div>
		<Compare countries={data.countries} />
	</div>
</section>

<style>
	.hero {
		position: relative;
		display: grid;
		align-items: end;
		min-height: min(82svh, 800px);
		background: #1a140d;
		color: #f8f1e4;
		overflow: hidden;
	}
	img {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		object-fit: cover;
		object-position: center 30%;
	}
	/* Darkens the foot of the photo for the words and leaves the faces clear. */
	.hero::after {
		content: '';
		position: absolute;
		inset: 0;
		background: linear-gradient(
			to top,
			rgb(18 14 9 / 0.94),
			rgb(18 14 9 / 0.68) 40%,
			rgb(18 14 9 / 0.08) 66%,
			transparent
		);
	}
	.words {
		position: relative;
		z-index: 1;
		padding-block: 3rem 1.25rem;
	}
	h1 {
		max-width: 17ch;
		font-size: clamp(2.25rem, 5.5vw, 3.75rem);
		line-height: 1.05;
	}
	.intro {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
		line-height: 1.5;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-block-start: 1.5rem;
	}
	.light {
		background: #f8f1e4;
		border-color: #f8f1e4;
		color: #221c15;
	}
	.light:hover {
		background: #ffffff;
	}
	.clear {
		background: rgb(18 14 9 / 0.45);
		border-color: rgb(248 241 228 / 0.7);
		color: #f8f1e4;
	}
	.clear:hover {
		background: rgb(18 14 9 / 0.75);
	}
	.hero a:focus-visible {
		outline-color: #f8f1e4;
	}
	.credit {
		margin-block-start: 1.5rem;
		font-size: var(--fs-eyebrow);
		opacity: 0.85;
	}
	.pray {
		background: var(--hue-oxblood-soft);
	}
	.pray .eyebrow {
		color: var(--hue-oxblood);
	}
	.title {
		margin-block: 0.6rem 0.5rem;
		font: 600 var(--fs-display) / 1.15 var(--font-display);
		letter-spacing: -0.018em;
	}
	.text {
		font-size: 1.125rem;
	}
	.pray .btn {
		margin-block-start: 1.25rem;
	}
</style>
