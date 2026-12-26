<script lang="ts">
	/** A row of choices that are links, so a choice can be shared and works before scripts load. */
	let {
		label,
		items
	}: { label: string; items: { key: string; text: string; href: string; on: boolean }[] } =
		$props();
</script>

<nav
	aria-label={label}
	data-sveltekit-noscroll
	data-sveltekit-keepfocus
	data-sveltekit-replacestate
>
	{#each items as item (item.key)}
		<a href={item.href} aria-current={item.on ? 'true' : undefined}>{item.text}</a>
	{/each}
</nav>

<style>
	nav {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
	}
	a {
		display: inline-flex;
		align-items: center;
		min-height: 44px;
		padding: 0.4rem 1rem;
		border: 1px solid var(--border);
		border-radius: var(--radius-pill);
		background: var(--surface);
		color: var(--text);
		font-weight: 600;
		font-size: var(--fs-small);
	}
	a:hover {
		border-color: var(--accent);
		text-decoration: none;
	}
	a[aria-current] {
		background: var(--accent-soft);
		border-color: var(--bar-strong);
		color: var(--accent);
	}
</style>
