<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';

	/** Links to the parts of a long page. It stays in view under the menu bar. */
	let { items }: { items: { id: string; text: string }[] } = $props();
</script>

<nav data-jump aria-label={m.history_contents()}>
	<ul class="col">
		{#each items as item (item.id)}
			<li><a href="#{item.id}">{item.text}</a></li>
		{/each}
	</ul>
</nav>

<style>
	nav {
		position: sticky;
		/* The height of the menu bar and its border. */
		top: calc(4.1rem + 1px);
		z-index: calc(var(--z-chrome) - 1);
		background: var(--surface);
		border-block-end: 1px solid var(--border);
	}
	/* One row. On a phone it slides sideways. */
	ul {
		display: flex;
		gap: 0.25rem 1.5rem;
		overflow-x: auto;
		scrollbar-width: none;
	}
	li {
		flex: none;
	}
	a {
		display: flex;
		align-items: center;
		min-height: 44px;
		color: var(--muted);
		font-size: var(--fs-small);
		font-weight: 600;
	}
	a:hover {
		color: var(--text);
	}
	a:focus-visible {
		outline-offset: -2px;
	}
	/* What a link jumps to must clear both bars. */
	:global(html:has([data-jump])) {
		scroll-padding-top: 8rem;
	}
</style>
