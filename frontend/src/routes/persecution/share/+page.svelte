<script lang="ts">
	import { page } from '$app/state';
	import CopyButton from '#lib/CopyButton.svelte';
	import MadePicture from '#lib/MadePicture.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { SITE_HOST } from '#lib/site.ts';
	import { SHAPES, factCard, type Shape } from '#lib/slides/card.ts';
	import { creditRuns, runsText } from '#lib/slides/pack.ts';

	let { data } = $props();

	// Every choice is in the address, so a picture can be sent to someone else to finish.
	const asked = $derived(page.url.searchParams);
	const place = $derived(data.figures[Number(asked.get('n'))] ? Number(asked.get('n')) : 0);
	const shape = $derived.by((): Shape => {
		const name = asked.get('shape');
		return name && Object.hasOwn(SHAPES, name) ? (name as Shape) : 'square';
	});
	const chosen = $derived(data.figures[place]);
	const photo = $derived(data.photos[place % data.photos.length]);
	const fact = $derived({
		place,
		label: '',
		text: `${chosen.n} ${chosen.text}.`,
		source: chosen.source
	});
	const card = $derived(factCard(photo?.folder ?? '', m.persecution_title(), fact, photo, shape));
	const words = $derived(
		[
			`${fact.text} ${m.source()} ${fact.source.publisher}, ${fact.source.url}`,
			photo && `${runsText(creditRuns(photo))} ${photo.source_url}`,
			`https://${SITE_HOST}${localizeHref('/persecution')}`
		]
			.filter(Boolean)
			.join('\n\n')
	);
	const choose = (n: number, form: Shape) =>
		localizeHref(`/persecution/share?n=${n}&shape=${form}`);
	const shapes = $derived(
		[
			{ key: 'square' as const, text: m.share_square() },
			{ key: 'story' as const, text: m.share_story() },
			{ key: 'wide' as const, text: m.share_wide() }
		].map((s) => ({ ...s, href: choose(place, s.key), on: s.key === shape }))
	);
	const numbers = $derived(
		data.figures.map(({ n }, i) => ({
			key: String(i),
			text: n,
			href: choose(i, shape),
			on: i === place
		}))
	);
</script>

<PageHead title={m.persecution_share()} listed={false} />

<div class="section col">
	<p class="eyebrow"><a href={localizeHref('/persecution')}>{m.persecution_title()}</a></p>
	<h1>{m.persecution_share()}</h1>
	<p class="intro">{m.share_intro()}</p>
	<div class="maker">
		<MadePicture
			slide={card}
			width={SHAPES[shape].w}
			file="persecution-{place + 1}-{shape}.jpg"
			{words}
			widest={shape === 'story' ? '24rem' : undefined}
		/>
		<div class="choices">
			<h2>{m.persecution_share_choose()}</h2>
			<Pills label={m.persecution_share_choose()} items={numbers} />
			<h2>{m.share_shape()}</h2>
			<Pills label={m.share_shape()} items={shapes} />
			<h2>{m.share_words()}</h2>
			<p class="small muted">{m.share_words_about()}</p>
			<p class="words small">{words}</p>
			<CopyButton text={words} label={m.share_copy()} />
		</div>
	</div>
</div>

<style>
	.intro {
		margin-block: 0.75rem 2rem;
	}
	.maker {
		display: grid;
		gap: 2rem 3rem;
	}
	h2 {
		margin-block: 1.5rem 0.6rem;
		font-size: var(--fs-h3);
	}
	h2:first-child {
		margin-block-start: 0;
	}
	.words {
		margin-block: 0.75rem;
		white-space: pre-line;
		overflow-wrap: anywhere;
	}
	@media (min-width: 900px) {
		.maker {
			grid-template-columns: 1fr 1fr;
		}
	}
</style>
