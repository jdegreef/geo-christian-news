<script lang="ts">
	import { localizeHref } from '#lib/paraglide/runtime.js';

	/** Links to things to do, each with a line about it. */
	let { cards }: { cards: { path: string; label?: string; title: string; summary: string }[] } =
		$props();
</script>

<ul>
	{#each cards as { path, label, title, summary } (path)}
		<li>
			<a class="card" href={localizeHref(path)}>
				{#if label}<p class="eyebrow muted">{label}</p>{/if}
				<h3>{title}</h3>
				<p class="small">{summary}</p>
			</a>
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(17rem, 100%), 1fr));
		gap: 1rem;
	}
	a {
		display: block;
		height: 100%;
		padding: 1.15rem 1.25rem 1.25rem;
		color: var(--text);
	}
	a:hover {
		border-color: var(--accent-soft-border);
		box-shadow: var(--shadow-card);
		text-decoration: none;
	}
	h3 {
		margin-block: 0.35rem 0.3rem;
	}
</style>
