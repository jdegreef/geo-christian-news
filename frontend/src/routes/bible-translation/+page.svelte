<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale, localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const bible = $derived(data.bible);
	const number = $derived(new Intl.NumberFormat(getLocale()));
	const long = $derived(
		new Intl.NumberFormat(getLocale(), { notation: 'compact', compactDisplay: 'long' })
	);
	const steps = $derived([
		{ n: bible.ladder.bible, text: m.bible_has_bible(), shade: 4 },
		{ n: bible.ladder.testament, text: m.bible_has_testament(), shade: 3 },
		{ n: bible.ladder.portions, text: m.bible_has_portions(), shade: 2 },
		{ n: bible.ladder.none, text: m.bible_has_none(), shade: 0 }
	]);
	const what = {
		bible: m.bible_step_bible,
		testament: m.bible_step_testament,
		portions: m.bible_step_portions
	};
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.bible_title()} description={m.bible_intro()} listed={false} />
<div class="section col">
	<h1>{m.bible_title()}</h1>
	<p class="muted intro">{m.bible_intro()}</p>

	<h2>{m.bible_ladder({ n: number.format(bible.languages_in_the_world) })}</h2>
	<div class="bar" aria-hidden="true">
		{#each steps as step (step.text)}
			<i data-chart data-shade={step.shade} style:flex-grow={step.n}></i>
		{/each}
	</div>
	<ul class="steps">
		{#each steps as step (step.text)}
			<li>
				<i data-chart data-shade={step.shade}></i>
				<b>{number.format(step.n)}</b>
				{step.text}
			</li>
		{/each}
	</ul>
	<p class="small muted">{m.bible_ladder_note({ date: bible.date })}</p>
	<SourceLine sources={[bible.source]} />

	<h2>{m.bible_left()}</h2>
	<ul class="left">
		<li><b>{number.format(bible.working)}</b> {m.bible_working()}</li>
		<li>
			<b>{number.format(bible.waiting)}</b>
			{m.bible_waiting({
				people: long.format(bible.waiting_people),
				before: number.format(bible.waiting_before)
			})}
		</li>
		<li><b>{number.format(bible.none_and_no_work)}</b> {m.bible_no_work()}</li>
	</ul>

	<h2>{m.bible_when()}</h2>
	<p class="muted">{m.bible_when_intro()}</p>
	<!-- Focusable, so a keyboard can scroll it on a narrow screen. -->
	<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
	<div class="scroll" role="region" aria-label={m.bible_when()} tabindex="0">
		<table>
			<thead>
				<tr>
					<th scope="col">{m.bible_language()}</th>
					<th scope="col">{m.bible_date()}</th>
					<th scope="col">{m.bible_what()}</th>
					<th scope="col">{m.country()}</th>
					<th scope="col">{m.sources()}</th>
				</tr>
			</thead>
			<tbody>
				{#each bible.milestones as step (step.language)}
					<tr>
						<th scope="row">
							{#if step.article}
								<a href={localizeHref(`/articles/${step.article}`)}>{step.language}</a>
							{:else}
								{step.language}
							{/if}
						</th>
						<td>{step.when}</td>
						<td>{what[step.has]()}</td>
						<td>
							<a href={localizeHref(`/countries/${step.place.slug}`)}>{step.place.name}</a>
						</td>
						<td><a class="source" href={step.source.url}>{step.source.publisher}</a></td>
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
	<p class="small muted gap">
		{m.bible_gap()}
		<a class="source" href="https://progress.bible/">progress.bible</a>
	</p>
</div>

<style>
	.intro {
		margin-block: 0.5rem 0;
	}
	h2 {
		margin-block: 2.75rem 1rem;
	}
	.bar {
		display: flex;
		gap: 2px;
		height: 2.25rem;
	}
	.bar i {
		flex-basis: 0;
		border-radius: 4px;
	}
	i {
		background: color-mix(in srgb, var(--border-strong) 45%, var(--bg));
	}
	i[data-shade='4'] {
		background: var(--step-4);
	}
	i[data-shade='3'] {
		background: var(--step-3);
	}
	i[data-shade='2'] {
		background: var(--step-2);
	}
	.steps {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(13rem, 100%), 1fr));
		gap: 1rem 1.5rem;
		margin-block: 1.25rem;
	}
	.steps i {
		display: inline-block;
		width: 0.85rem;
		height: 0.85rem;
		border-radius: 3px;
	}
	ul b {
		display: block;
		font: 600 1.75rem / 1.2 var(--font-display);
	}
	.steps b {
		display: inline-block;
		margin-inline: 0.3rem 0.2rem;
	}
	.left {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(17rem, 100%), 1fr));
		gap: 1.5rem 2.5rem;
	}
	.scroll {
		overflow-x: auto;
		margin-block-start: 1rem;
	}
	table {
		width: 100%;
		min-width: 44rem;
		border-collapse: collapse;
	}
	th,
	td {
		padding-block: 0.6rem;
		padding-inline-end: 1rem;
		border-block-end: 1px solid var(--border);
		text-align: start;
	}
	thead th {
		font-size: var(--fs-small);
		color: var(--muted);
	}
	.gap {
		margin-block-start: 1rem;
	}
</style>
