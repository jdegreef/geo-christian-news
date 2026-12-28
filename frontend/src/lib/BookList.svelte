<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { Book } from '#lib/types.ts';

	/** Free books, each a link to its page on Ochorus. */
	let { books }: { books: Book[] } = $props();
</script>

<ul>
	{#each books as { slug, title, author, note } (slug)}
		<li>
			<a href="https://ochorus.com/books/{slug}/">{title}</a>
			<span class="muted">{m.learn_by({ author })}</span>
			{#if note}<p>{note}</p>{/if}
		</li>
	{/each}
</ul>

<style>
	li {
		padding-block: 0.7rem;
	}
	li + li {
		border-block-start: 1px solid var(--border);
	}
	a {
		font: 600 1.125rem / 1.4 var(--font-display);
		text-decoration: underline;
		text-decoration-thickness: 1px;
		text-underline-offset: 3px;
	}
</style>
