<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { Source } from '#lib/types.ts';

	/** `away`: open in a new tab, for a chart inside someone else's page. */
	let { sources, away = false }: { sources: Source[]; away?: boolean } = $props();
</script>

<p class="small muted">
	{sources.length > 1 ? `${m.sources()}:` : m.source()}
	{#each sources as source, i (source.key)}{i ? '; ' : ''}<a
			class="source"
			href={source.url}
			target={away ? '_blank' : undefined}
			rel={away ? 'noopener' : undefined}
		>
			{source.publisher}, {source.title}
		</a>{/each}
</p>
