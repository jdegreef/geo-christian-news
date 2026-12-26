<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import SpreadMap, { periods } from '#lib/SpreadMap.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
	let step = $state(0);
</script>

<!-- Not for search engines until a person has reviewed it. -->
<PageHead title={m.spread_title()} description={m.spread_intro()} listed={false} />
<div class="section col">
	<h1>{m.spread_title()}</h1>
	<p class="muted intro">{m.spread_intro()}</p>
	<div id="map"><SpreadMap milestones={data.milestones} bind:step /></div>
	<p class="small muted note">{m.spread_note()}</p>

	<h2 class="all">{m.spread_all()}</h2>
	{#each periods(data.milestones) as period (period.from)}
		<section>
			<h3>{period.name}</h3>
			<ol>
				{#each period.milestones as milestone, i (i)}
					<li>
						<b>{milestone.when}</b>
						<div>
							<h4>{milestone.place}</h4>
							<p>{milestone.text}</p>
							<p class="small">
								{#each milestone.sources as source (source.key)}
									<a class="source" href={source.url}>{source.publisher}, {source.title}</a>
								{/each}
								<a href="#map" onclick={() => (step = period.first + i)}>{m.spread_show()}</a>
							</p>
						</div>
					</li>
				{/each}
			</ol>
		</section>
	{/each}
</div>

<style>
	.intro {
		margin-block: 0.5rem 1.5rem;
	}
	.note {
		margin-block-start: 0.75rem;
	}
	.all {
		margin-block-start: 3.5rem;
	}
	section {
		margin-block-start: 2rem;
	}
	ol {
		max-width: 52rem;
		margin-block-start: 0.75rem;
	}
	li {
		display: grid;
		gap: 0.25rem 1.5rem;
		padding-block: 0.9rem;
		border-block-start: 1px solid var(--border);
	}
	b {
		color: var(--hue-ochre);
		font: 600 var(--fs-body) / 1.6 var(--font-display);
	}
	h4 {
		margin: 0;
		font: 600 var(--fs-body) / 1.6 var(--font-sans);
	}
	li .small {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 1rem;
		margin-block-start: 0.25rem;
	}
	@media (min-width: 640px) {
		li {
			grid-template-columns: 9rem 1fr;
		}
	}
</style>
