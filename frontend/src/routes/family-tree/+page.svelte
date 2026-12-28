<script lang="ts">
	import FamilyTree from '#lib/FamilyTree.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const names = $derived(new Map(data.branches.map((b) => [b.key, b.name])));
</script>

<!-- Not for search engines until a person has reviewed it. -->
<PageHead title={m.tree_title()} description={m.tree_intro()} listed={false} />
<div class="section col">
	<h1>{m.tree_title()}</h1>
	<p class="muted intro">{m.tree_intro()}</p>
	<FamilyTree branches={data.branches} />
	<p class="small muted note">{m.tree_note()}</p>

	<h2>{m.tree_all()}</h2>
	<ol>
		{#each data.branches as branch (branch.key)}
			{const joined = $derived(Object.keys(branch.joins).map((key) => names.get(key)))}
			<li id={branch.key}>
				<b>{branch.when}</b>
				<div>
					<h3>{branch.name}</h3>
					{#if branch.parent}
						<p class="small muted">
							{joined.length
								? m.tree_joined({ names: [names.get(branch.parent), ...joined].join(', ') })
								: m.tree_from({ name: names.get(branch.parent) ?? '' })}
						</p>
					{/if}
					<p class="text">{branch.text}</p>
					<p class="small">
						{#each branch.sources as source (source.key)}
							<a class="source" href={source.url}>{source.publisher}, {source.title}</a>
						{/each}
						{#if branch.guide}
							<a
								href={localizeHref(`/guides/${branch.guide}`)}
								aria-label={m.tree_guide_to({ name: branch.name })}
							>
								{m.tree_guide()}
							</a>
						{/if}
					</p>
				</div>
			</li>
		{/each}
	</ol>
</div>

<style>
	.intro {
		margin-block: 0.5rem 1.5rem;
	}
	.note {
		margin-block-start: 0.75rem;
	}
	h2 {
		margin-block-start: 3.5rem;
	}
	ol {
		max-width: 52rem;
		margin-block-start: 0.75rem;
	}
	li {
		display: grid;
		gap: 0.25rem 1.5rem;
		padding-block: 1.25rem;
		border-block-end: 1px solid var(--border);
	}
	@media (min-width: 640px) {
		li {
			grid-template-columns: 10rem 1fr;
		}
	}
	.text {
		margin-block: 0.4rem;
	}
	.source {
		display: block;
	}
</style>
