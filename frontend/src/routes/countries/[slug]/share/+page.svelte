<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import CopyButton from '#lib/CopyButton.svelte';
	import DownloadButton from '#lib/DownloadButton.svelte';
	import { withSource } from '#lib/FactList.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { PHOTOS, SITE_HOST } from '#lib/site.ts';
	import { slideAsPicture } from '#lib/slides/canvas.ts';
	import { SHAPES, factCard, type Shape } from '#lib/slides/card.ts';
	import { creditRuns, runsText } from '#lib/slides/pack.ts';

	let { data } = $props();
	const country = $derived(data.country);
	const home = $derived(`/countries/${country.slug}`);

	// Every choice is in the address, so a picture can be sent to someone else to finish.
	const asked = $derived(page.url.searchParams);
	const shape = $derived.by((): Shape => {
		const name = asked.get('shape');
		return name && Object.hasOwn(SHAPES, name) ? (name as Shape) : 'square';
	});
	const fact = $derived(
		country.facts.find((f) => f.place === Number(asked.get('fact'))) ?? country.facts[0]
	);
	const photo = $derived.by(() => {
		const name = asked.get('photo');
		if (name === 'none') return undefined;
		return (
			country.photos.find((p) => p.file === name) ??
			// The photo an editor matched to this fact, or the country's lead photo.
			country.moments.find((x) => x.fact.text === fact.text)?.photo ??
			country.photos.at(0)
		);
	});
	const card = $derived(factCard(country.slug, country.name, fact, photo, shape));
	const file = $derived(`${country.slug}-fact-${fact.place + 1}-${shape}.jpg`);
	const words = $derived(
		[
			withSource(fact),
			photo && `${runsText(creditRuns(photo))} ${photo.source_url}`,
			m.share_more({ name: country.name, address: `https://${SITE_HOST}${localizeHref(home)}` })
		]
			.filter(Boolean)
			.join('\n\n')
	);

	/** This page's address with one choice changed. */
	function choose(name: string, value: string) {
		const next = new URLSearchParams([...asked]);
		next.set(name, value);
		return localizeHref(`${home}/share?${next}`);
	}
	/** Another fact brings its own photo, unless the reader has asked for none. */
	function chooseFact(place: number) {
		const next = new URLSearchParams({ fact: String(place), shape });
		if (!photo) next.set('photo', 'none');
		return localizeHref(`${home}/share?${next}`);
	}

	const shapes = $derived([
		{ key: 'square', text: m.share_square() },
		{ key: 'story', text: m.share_story() },
		{ key: 'wide', text: m.share_wide() }
	]);

	// What the page shows is the very file the reader gets.
	let picture = $state.raw<{ url: string; blob: Blob }>();
	let failed = $state(false);
	$effect(() => {
		let url = '';
		let old = false;
		picture = undefined;
		failed = false;
		slideAsPicture(card, SHAPES[shape].w).then(
			(blob) => {
				if (old) return;
				url = URL.createObjectURL(blob);
				picture = { url, blob };
			},
			(cause) => {
				console.error('Picture not made', cause);
				if (!old) failed = true;
			}
		);
		return () => {
			old = true;
			URL.revokeObjectURL(url);
		};
	});

	// Phones can hand the picture straight to WhatsApp and the rest. Many computers can't.
	let canShare = $state(false);
	let shareFailed = $state(false);
	onMount(() => {
		const sample = new File([''], 'a.jpg', { type: 'image/jpeg' });
		canShare = navigator.canShare?.({ files: [sample] }) ?? false;
	});
	async function share(blob: Blob) {
		shareFailed = false;
		try {
			await navigator.share({
				files: [new File([blob], file, { type: 'image/jpeg' })],
				text: words
			});
		} catch (cause) {
			// The reader closing the share sheet is not a failure.
			shareFailed = !(cause instanceof DOMException && cause.name === 'AbortError');
		}
	}
</script>

<!-- Never in search engines: it repeats the country page. -->
<PageHead title={m.share_title({ name: country.name })} listed={false} />

<section class="section">
	<div class="col">
		<p class="eyebrow">
			<a href={localizeHref(home)}>{m.about_country({ name: country.name })}</a>
		</p>
		<h1>{m.share_title({ name: country.name })}</h1>
		<p class="intro">{m.share_intro()}</p>
		<div class="maker">
			<div class="result">
				<div
					class={['picture', shape]}
					style:aspect-ratio="{SHAPES[shape].w} / {SHAPES[shape].h}"
					aria-busy={!picture && !failed}
				>
					{#if picture}<img src={picture.url} alt={card.title} />{/if}
				</div>
				<div class="actions">
					{#if picture}
						{const { blob } = $derived(picture)}
						{#if canShare}
							<button class="btn btn-solid" onclick={() => share(blob)}>{m.share_send()}</button>
						{/if}
						<DownloadButton
							label={m.share_download()}
							{file}
							make={async () => blob}
							solid={!canShare}
						/>
					{/if}
					<span class="small" role="status">
						{failed ? m.download_failed() : shareFailed ? m.share_failed() : ''}
					</span>
				</div>
			</div>
			<div class="choices">
				<div>
					<h2>{m.share_shape()}</h2>
					<Pills
						label={m.share_shape()}
						items={shapes.map((s) => ({
							...s,
							href: choose('shape', s.key),
							on: s.key === shape
						}))}
					/>
				</div>
				{#if country.photos.length}
					<div>
						<h2>{m.share_photo()}</h2>
						<nav
							class="photos"
							aria-label={m.share_photo()}
							data-sveltekit-noscroll
							data-sveltekit-keepfocus
							data-sveltekit-replacestate
						>
							{#each country.photos as p (p.file)}
								<a
									href={choose('photo', p.file)}
									aria-current={p.file === photo?.file ? 'true' : undefined}
								>
									<img
										src="{PHOTOS}/{country.slug}/{p.file}-800.webp"
										alt={p.caption}
										style:object-position={p.focus}
										loading="lazy"
									/>
								</a>
							{/each}
							<a
								class="none"
								href={choose('photo', 'none')}
								aria-current={photo ? undefined : 'true'}
							>
								{m.share_no_photo()}
							</a>
						</nav>
					</div>
				{/if}
				<div class="card words">
					<h2>{m.share_words()}</h2>
					<p class="small muted">{m.share_words_about()}</p>
					<p class="small text">{words}</p>
					<div><CopyButton text={words} label={m.share_copy()} /></div>
				</div>
			</div>
		</div>
	</div>
</section>

<section class="section band">
	<div class="col">
		<div class="section-head"><h2>{m.share_fact()}</h2></div>
		<ul class="facts">
			{#each country.facts as other (other.text)}
				<li>
					<a
						class="card"
						href={chooseFact(other.place)}
						aria-current={other === fact ? 'true' : undefined}
					>
						{other.text}
					</a>
				</li>
			{/each}
		</ul>
	</div>
</section>

<style>
	.eyebrow {
		margin-block-end: 0.6rem;
	}
	.intro {
		margin-block: 1rem 2rem;
		font-size: 1.125rem;
	}
	.maker {
		display: grid;
		gap: 2rem;
	}
	@media (min-width: 900px) {
		.maker {
			grid-template-columns: 1.1fr 1fr;
			gap: 3rem;
		}
	}
	.picture {
		overflow: hidden;
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		background: var(--surface-2);
	}
	/* The whole of a tall picture should fit on the screen. */
	.story {
		max-width: 24rem;
	}
	.picture img {
		display: block;
		width: 100%;
	}
	.actions {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.75rem;
		min-height: 44px;
		margin-block-start: 1rem;
	}
	.choices {
		display: grid;
		align-content: start;
		gap: 2rem;
	}
	h2 {
		font-size: var(--fs-h3);
	}
	.choices > div > h2 {
		margin-block-end: 0.75rem;
	}
	.photos {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(5.5rem, 1fr));
		gap: 0.6rem;
	}
	.photos a {
		display: grid;
		aspect-ratio: 4 / 3;
		overflow: hidden;
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
	}
	.photos a[aria-current] {
		outline: 3px solid var(--accent);
		outline-offset: 2px;
	}
	.photos img {
		width: 100%;
		height: 100%;
		object-fit: cover;
	}
	.photos .none {
		place-items: center;
		background: var(--surface);
		color: var(--text);
		font-size: var(--fs-small);
		font-weight: 600;
		text-align: center;
	}
	.words {
		padding: 1.25rem;
	}
	.words .text {
		margin-block: 0.75rem 1rem;
		white-space: pre-line;
		overflow-wrap: anywhere;
	}
	.facts {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(19rem, 100%), 1fr));
		gap: 1rem;
	}
	.facts a {
		display: block;
		height: 100%;
		padding: 1.1rem 1.25rem;
		color: var(--text);
	}
	.facts a:hover {
		border-color: var(--bar-strong);
		text-decoration: none;
	}
	.facts a[aria-current] {
		background: var(--accent-soft);
		border-color: var(--bar-strong);
	}
</style>
