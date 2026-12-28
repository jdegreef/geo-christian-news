<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import PeopleRows from '#lib/PeopleRows.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
</script>

<!-- Out of search engines until the owner opens it. -->
<PageHead title={m.hundred_title()} description={m.hundred_intro()} listed={false} />
<div class="section col">
	<h1>{m.hundred_title()}</h1>
	<p class="muted intro">{m.hundred_intro()}</p>
	<div class="sets">
		{#each data.sets as set (set.key)}
			<section class="card" id={set.key} aria-labelledby="{set.key}-title">
				<p class="eyebrow muted">{set.year}</p>
				<h2 id="{set.key}-title">{set.title}</h2>
				<p class="note">{set.note}</p>
				<PeopleRows groups={set.groups} />
				<div class="foot">
					<SourceLine sources={set.sources} />
					<a class="small" href={localizeHref(`/charts?chart=${set.key}`)}>{m.hundred_embed()}</a>
				</div>
			</section>
		{/each}
	</div>
	<p class="small muted">{m.hundred_note()} {m.sources_note()}</p>
</div>

<style>
	.intro {
		margin-block: 0.5rem 2.5rem;
	}
	.sets {
		columns: 2 24rem;
		column-gap: 1.5rem;
	}
	section {
		break-inside: avoid;
		margin-block-end: 1.5rem;
		padding: 1.5rem;
	}
	.note {
		margin-block: 0.5rem 1.25rem;
	}
	.foot {
		padding-block-start: 0.9rem;
		border-block-start: 1px solid var(--border);
	}
	.foot a {
		display: inline-block;
		padding-block: 0.4rem;
	}
</style>
