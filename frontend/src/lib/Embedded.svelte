<script lang="ts">
	import type { Snippet } from 'svelte';
	import PageHead from '#lib/PageHead.svelte';
	import SourceLine from '#lib/SourceLine.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import type { Source } from '#lib/types.ts';

	/** A chart inside someone else's page: always in light colours, because we can't know theirs. */
	let {
		title,
		note,
		sources,
		path,
		children
	}: { title: string; note?: string; sources: Source[]; path: string; children: Snippet } =
		$props();
</script>

<PageHead {title} listed={false} />
<div class="paper">
	<h1>{title}</h1>
	{#if note}<p class="small">{note}</p>{/if}
	<div class="chart">{@render children()}</div>
	<SourceLine {sources} away />
	<p class="small muted">{m.sources_note()}</p>
	<p class="small">
		<a href={localizeHref(path)} target="_blank" rel="noopener">{m.embed_from()}</a>
	</p>
</div>

<style>
	.paper {
		min-height: 100svh;
		padding: 1.25rem;
		background: var(--surface);
		color: var(--text);
	}
	h1 {
		font-size: var(--fs-h2);
	}
	h1 + p {
		margin-block-start: 0.5rem;
	}
	.chart {
		margin-block: 1rem;
	}
</style>
