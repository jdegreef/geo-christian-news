<script lang="ts">
	/** Buttons that change what one chart shows. */
	let {
		label,
		items,
		chosen = $bindable()
	}: { label: string; items: { key: string; text: string }[]; chosen: string } = $props();
</script>

<div role="group" aria-label={label}>
	{#each items as { key, text } (key)}
		<button type="button" aria-pressed={key === chosen} onclick={() => (chosen = key)}>
			{text}
		</button>
	{/each}
</div>

<style>
	div {
		display: flex;
		flex-wrap: wrap;
		gap: 0.4rem;
		margin-block: 0.75rem 1rem;
	}
	button {
		min-height: 44px;
		padding: 0.35rem 0.9rem;
		border: 1px solid var(--border);
		border-radius: var(--radius-pill);
		background: none;
		color: var(--muted);
		font: 500 var(--fs-small) / 1.3 var(--font-sans);
		text-align: start;
		cursor: pointer;
	}
	button:hover {
		border-color: var(--accent);
		color: var(--text);
	}
	button[aria-pressed='true'] {
		border-color: var(--accent-soft-border);
		background: var(--accent-soft);
		color: var(--accent);
	}
</style>
