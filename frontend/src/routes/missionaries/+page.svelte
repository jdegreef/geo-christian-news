<script lang="ts">
	import BarChart from '#lib/BarChart.svelte';
	import Cite from '#lib/Cite.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import References from '#lib/References.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { numbered } from '#lib/references.ts';
	import { sourcesOf } from '#lib/types.ts';

	let { data } = $props();
	const mission = $derived(data.mission);
	const usa = $derived(mission.usa);
	const references = $derived(numbered(mission.facts.flatMap((f) => f.sources)));
	const chart = (rows: { label: string; value: number }[]) => ({
		title: '',
		unit: '',
		source: mission.source,
		rows
	});
	const both = $derived([
		...usa.sent.map(({ year, n }) => ({ label: `${m.mission_sent()}, ${year}`, value: n })),
		...usa.received.map(({ year, n }) => ({ label: `${m.mission_received()}, ${year}`, value: n }))
	]);
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.mission_title()} description={m.mission_intro()} listed={false} />
<div class="section col">
	<h1>{m.mission_title()}</h1>
	<p class="muted intro">{m.mission_intro()}</p>
	<div class="two">
		<section>
			<h2>{m.mission_senders()}</h2>
			<BarChart chart={chart(mission.senders.map(({ name, n }) => ({ label: name, value: n })))} />
			<p class="small muted">{m.mission_senders_note({ year: String(mission.year) })}</p>
			<SourceLine sources={[mission.source]} />
		</section>
		<section>
			<h2>{m.mission_usa()}</h2>
			<BarChart chart={chart(both)} />
			<p class="small muted">{m.mission_usa_note()}</p>
			<SourceLine sources={sourcesOf(usa.sent, usa.received)} />
		</section>
	</div>

	<h2>{m.mission_where()}</h2>
	<ul>
		{#each mission.facts as fact (fact.title)}
			<li>
				<h3>{fact.title}</h3>
				<p>{fact.text}<Cite sources={fact.sources} {references} /></p>
			</li>
		{/each}
	</ul>
	<p class="small muted care">{m.mission_care()}</p>
	<References {references} />
</div>

<style>
	.intro {
		margin-block: 0.5rem 2.5rem;
	}
	h2 {
		margin-block-end: 0.75rem;
	}
	.two {
		display: grid;
		gap: 2.5rem 4rem;
		margin-block-end: 3.5rem;
	}
	.two p {
		margin-block-start: 0.6rem;
	}
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(20rem, 100%), 1fr));
		column-gap: 3rem;
	}
	li {
		padding-block: 1.25rem;
		border-block-start: 1px solid var(--border);
	}
	li p {
		margin-block-start: 0.35rem;
	}
	.care {
		margin-block: 1rem 3rem;
	}
	@media (min-width: 800px) {
		.two {
			grid-template-columns: 1fr 1fr;
		}
	}
</style>
