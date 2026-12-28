<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import Sheet from '#lib/Sheet.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
	const sheet = $derived(data.sheet);
	const regions = {
		africa: m.map_africa,
		asia: m.map_asia,
		europe: m.map_europe,
		'north-america': m.map_north_america,
		'south-america': m.map_south_america,
		oceania: m.map_oceania
	};
	const size = $derived(Math.sqrt(data.grid?.length ?? 0));
	const letter = (i: number) => String.fromCharCode(65 + i);
</script>

{#snippet square(answers: boolean)}
	<div
		class={['grid', { answers }]}
		style:--size={size}
		role="img"
		aria-label={m.learn_grid({ n: String(size) })}
	>
		{#each data.grid ?? [] as cell, i (i)}
			<span class={{ hidden: answers && cell.hidden }}>{cell.letter}</span>
		{/each}
	</div>
{/snippet}

<PageHead title={sheet.title} description={sheet.summary} listed={false} />
<Sheet back="/learn#family" label={m.learn_family()} more="/learn">
	<p class="ages">{m.learn_ages({ ages: sheet.ages })}</p>
	<h1>{sheet.title}</h1>
	<ol class="steps">
		{#each sheet.steps as step (step)}<li>{step}</li>{/each}
	</ol>

	{#if sheet.kind === 'map' && data.world}
		<svg class="world" viewBox={data.world.view.join(' ')} role="img" aria-label={m.learn_map()}>
			<path d={data.world.rest} />
			{#each data.world.regions as { region, d, at: [x, y] }, i (region)}
				<path {d} />
				<circle cx={x} cy={y} r="170" />
				<text {x} y={y + 78}>{i + 1}</text>
			{/each}
		</svg>
		<ul class="key">
			{#each data.world.regions as { region }, i (region)}
				<li><span class="swatch"></span>{i + 1}. {regions[region]()}</li>
			{/each}
		</ul>
		<h2>{m.learn_did_you_know()}</h2>
		<ul class="dots">
			{#each sheet.content.facts as fact (fact)}<li>{fact}</li>{/each}
		</ul>
		<p class="credit">{m.map_credit()}</p>
	{:else if sheet.kind === 'passport'}
		<ul class="passport">
			{#each sheet.content.countries as { slug, name, prayer }, i (slug)}
				{const outline = $derived(data.outlines?.[i])}
				<li>
					<div>
						<h2>{name}</h2>
						<p>{prayer}</p>
					</div>
					<div class="stamps">
						{#if outline}
							<svg
								viewBox={outline.box.join(' ')}
								role="img"
								aria-label={m.learn_outline({ name })}
							>
								<path d={outline.d} />
							</svg>
						{/if}
						<span class="stamp">{m.learn_stamp()}</span>
					</div>
				</li>
			{/each}
		</ul>
		<p class="credit">{m.map_credit()}</p>
	{:else if sheet.kind === 'words'}
		{@render square(false)}
		<h2>{m.learn_find()}</h2>
		<ul class="words">
			{#each sheet.content.words as { word, clue } (word)}
				<li><span class="box"></span><span><b>{word}</b> {clue}</span></li>
			{/each}
		</ul>
	{:else if sheet.kind === 'message' && data.cipher}
		<h2>{m.learn_key()}</h2>
		<ul class="cipher">
			{#each data.cipher.key as { letter: sign, n } (sign)}
				<li><b>{sign}</b> {n}</li>
			{/each}
		</ul>
		<h2>{m.learn_message()}</h2>
		<p class="message">
			{#each data.cipher.words as word, i (i)}
				<span class="word">
					{#each word as { sign, n }, j (j)}
						{#if n}<span class="blank">{n}</span>{:else}<span class="sign">{sign}</span>{/if}
					{/each}
				</span>
			{/each}
		</p>
		<p class="ref">{sheet.content.ref}</p>
	{:else if sheet.kind === 'match'}
		{const { pairs, order } = $derived(sheet.content)}
		<div class="match">
			<ol>
				{#each pairs as { clue } (clue)}<li>{clue}</li>{/each}
			</ol>
			<ul>
				{#each order as at, i (at)}<li>{letter(i)}. {pairs[at].match}</li>{/each}
			</ul>
		</div>
	{:else if sheet.kind === 'timeline'}
		{const { events, order } = $derived(sheet.content)}
		<ul class="cards">
			{#each order as at, i (at)}<li><b>{letter(i)}</b> {events[at].text}</li>{/each}
		</ul>
	{:else if sheet.kind === 'cards'}
		<ul class="cards">
			{#each sheet.content.cards as card (card)}<li>{card}</li>{/each}
		</ul>
	{:else if sheet.kind === 'draw'}
		<ul class="prompts">
			{#each sheet.content.prompts as prompt (prompt)}<li>{prompt}</li>{/each}
		</ul>
		<div class="drawing"></div>
		<h2>{m.learn_ideas()}</h2>
		<ul class="dots">
			{#each sheet.content.ideas as idea (idea)}<li>{idea}</li>{/each}
		</ul>
	{/if}

	{#if sheet.talk.length}
		<h2>{m.learn_talk_together()}</h2>
		<ul class="dots">
			{#each sheet.talk as question (question)}<li>{question}</li>{/each}
		</ul>
	{/if}

	{#if sheet.kind === 'words' || sheet.kind === 'message' || sheet.kind === 'match' || sheet.kind === 'timeline'}
		<section class="turn">
			<h2>{m.learn_answers()}</h2>
			{#if sheet.kind === 'words'}
				{@render square(true)}
			{:else if sheet.kind === 'message'}
				<p>“{sheet.content.message}”</p>
				<p>{m.learn_verse_credit({ ref: sheet.content.ref })}</p>
			{:else if sheet.kind === 'match'}
				{const { pairs, order } = $derived(sheet.content)}
				<ol class="solved">
					{#each pairs as { clue, match }, i (clue)}
						<li><b>{letter(order.indexOf(i))}. {match}.</b> {clue}</li>
					{/each}
				</ol>
			{:else}
				{const { events, order } = $derived(sheet.content)}
				<ol class="solved">
					{#each events as { when, text }, i (text)}
						<li><b>{letter(order.indexOf(i))}. {when}.</b> {text}</li>
					{/each}
				</ol>
			{/if}
		</section>
	{/if}

	{#if sheet.sources.length}
		<p class="credit">
			{m.sources()}:
			{#each sheet.sources as { key, publisher, title, url }, i (key)}
				<a href={url}>{publisher}, {title}</a>{i < sheet.sources.length - 1 ? '; ' : ''}
			{/each}
		</p>
	{/if}
</Sheet>

<style>
	.ages,
	.credit {
		color: var(--muted);
		font-size: 0.8125rem;
	}
	.credit {
		max-width: none;
		margin-block-start: 1rem;
		overflow-wrap: anywhere;
	}
	.credit a {
		color: inherit;
	}
	h2 {
		margin-block: 1.1rem 0.4rem;
		font-size: var(--fs-h3);
	}
	.steps {
		margin-block: 0.6rem 1rem;
		padding-inline-start: 1.5rem;
		list-style: decimal;
	}
	.steps li,
	.dots li {
		padding-block: 0.1rem;
	}
	.dots {
		padding-inline-start: 1.5rem;
		list-style: disc;
	}
	svg {
		display: block;
		width: 100%;
	}
	path,
	circle {
		fill: #fff;
		stroke: var(--text);
		stroke-width: 1.2px;
		stroke-linejoin: round;
		vector-effect: non-scaling-stroke;
	}
	text {
		fill: var(--text);
		font: 600 230px / 1 var(--font-sans);
		text-anchor: middle;
	}
	.key {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr));
		gap: 0.5rem 1rem;
		margin-block-start: 1rem;
	}
	.key li,
	.words li {
		display: flex;
		align-items: center;
		gap: 0.6rem;
	}
	.swatch,
	.box {
		flex: none;
		width: 2.2rem;
		height: 1.4rem;
		border: 1.5px solid var(--text);
		border-radius: 4px;
	}
	.box {
		width: 1rem;
		height: 1rem;
	}
	.passport {
		display: grid;
		border: 1.5px dashed var(--border-strong);
	}
	.passport li {
		display: grid;
		grid-template-columns: minmax(0, 1fr) 6.5rem;
		gap: 0.75rem;
		padding: 0.8rem;
		border-block-end: 1px solid var(--border);
	}
	.passport h2 {
		margin-block: 0 0.2rem;
	}
	.stamps {
		display: grid;
		gap: 0.5rem;
		justify-items: center;
		align-content: start;
	}
	.stamps svg {
		width: 4.5rem;
		height: 3.5rem;
	}
	.stamp {
		display: grid;
		place-items: end center;
		width: 6rem;
		height: 6rem;
		padding-block-end: 0.75rem;
		border: 1.5px dashed var(--border-strong);
		border-radius: 50%;
		color: var(--muted);
		font-size: 0.6875rem;
	}
	.grid {
		display: grid;
		grid-template-columns: repeat(var(--size), minmax(0, 1fr));
		max-width: 34rem;
		margin-inline: auto;
		border: 1.5px solid var(--text);
	}
	.grid span {
		display: grid;
		place-items: center;
		aspect-ratio: 1;
		font: 500 clamp(0.75rem, 3.2vw, 1.25rem) / 1 var(--font-sans);
	}
	.grid.answers {
		max-width: 24rem;
		margin-inline: 0;
	}
	.grid.answers span {
		color: var(--muted);
		font-size: 0.875rem;
	}
	.grid.answers .hidden {
		background: var(--accent-soft);
		color: var(--text);
		font-weight: 700;
	}
	.words {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(18rem, 100%), 1fr));
		gap: 0.35rem 1.25rem;
	}
	.cipher {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(4rem, 1fr));
		border: 1px solid var(--border-strong);
	}
	.cipher li {
		padding: 0.35rem 0.6rem;
		border: 0.5px solid var(--border);
	}
	.message {
		display: flex;
		flex-wrap: wrap;
		gap: 1.4rem 1.6rem;
		max-width: none;
		margin-block-start: 1rem;
	}
	.word {
		display: inline-flex;
		flex-wrap: wrap;
		align-items: end;
		gap: 0.35rem;
	}
	.blank {
		min-width: 1.6rem;
		padding-block-start: 0.15rem;
		margin-block-start: 1.8rem;
		border-block-start: 1.5px solid var(--text);
		font-size: 0.8125rem;
		text-align: center;
	}
	.sign {
		align-self: center;
		font-weight: 700;
	}
	.ref {
		margin-block-start: 1.25rem;
		font-weight: 600;
	}
	.match {
		display: grid;
		grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr);
		gap: 1rem clamp(2rem, 14vw, 8rem);
		margin-block-start: 1rem;
		font-size: 1.0625rem;
	}
	.match ol,
	.match ul {
		display: grid;
		gap: 1.1rem;
		align-content: space-between;
	}
	.match ol,
	.solved {
		padding-inline-start: 1.5rem;
		list-style: decimal;
	}
	.match ul {
		font-weight: 600;
	}
	.cards {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(14rem, 100%), 1fr));
	}
	.cards li {
		display: flex;
		gap: 0.75rem;
		min-height: 7.5rem;
		align-items: center;
		padding: 1rem 1.25rem;
		margin: -0.5px;
		border: 1px dashed var(--border-strong);
		font: 500 1.125rem / 1.35 var(--font-display);
	}
	.prompts {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(15rem, 100%), 1fr));
		gap: 0.75rem 2rem;
	}
	.prompts li {
		padding-block-end: 1.9rem;
		border-block-end: 1px solid var(--border-strong);
	}
	.drawing {
		height: 26rem;
		margin-block-start: 1.25rem;
		border: 1.5px solid var(--text);
		border-radius: var(--radius-sm);
	}
	.turn {
		margin-block-start: 2rem;
		padding-block-start: 0.5rem;
		border-block-start: 1px solid var(--border);
	}
	.solved li {
		padding-block: 0.15rem;
	}
	@media (min-width: 40em) {
		.passport,
		.cards {
			grid-template-columns: 1fr 1fr;
		}
		.passport li:nth-child(odd) {
			border-inline-end: 1px dashed var(--border-strong);
		}
	}
	@media print {
		.turn {
			break-before: page;
			border: 0;
		}
		.passport,
		.cards {
			grid-template-columns: 1fr 1fr;
		}
		.words {
			grid-template-columns: 1fr 1fr;
		}
		.passport li {
			min-height: 40mm;
			padding-block: 0.5rem;
		}
		.stamp {
			width: 5.2rem;
			height: 5.2rem;
		}
		.stamps {
			gap: 0.25rem;
		}
		.stamps svg {
			height: 2.75rem;
		}
		/* So that the words and the questions fit under it, on one side. */
		.grid:not(.answers) {
			max-width: 118mm;
		}
		.drawing {
			height: 105mm;
		}
	}
</style>
