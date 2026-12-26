<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { numbered } from '#lib/references.ts';
	import type { Source } from '#lib/types.ts';

	/** The small numbers after a sentence, each a link to its place in the list of references. */
	let { sources, references }: { sources: Source[]; references: ReturnType<typeof numbered> } =
		$props();
</script>

<sup>
	{#each sources as { key, publisher, title } (key)}
		{const n = $derived(String(references.get(key)?.n))}
		<a
			href="#ref-{n}"
			title="{publisher}, {title}"
			aria-label={m.history_reference({ n, publisher, title })}
		>
			{n}
		</a>
	{/each}
</sup>

<style>
	sup {
		margin-inline-start: 0.15em;
		font-size: 0.75em;
		line-height: 0;
		white-space: nowrap;
	}
	a {
		padding: 0.3em 0.2em;
	}
</style>
