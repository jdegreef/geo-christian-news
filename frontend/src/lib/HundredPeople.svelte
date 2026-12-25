<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';

	let { name, christian, muslim }: { name: string; christian: number; muslim: number } = $props();

	const c = $derived(Math.round(christian));
	const u = $derived(Math.round(muslim));
	const groups = $derived([
		{ id: 'c', n: c, label: m.christian_n({ n: c }) },
		{ id: 'm', n: u, label: m.muslim_n({ n: u }) },
		{ id: 'o', n: 100 - c - u, label: m.other_n({ n: 100 - c - u }) }
	]);
	const caption = $derived(m.of_100({ name }));
</script>

<svg width="0" height="0" style="position: absolute" aria-hidden="true">
	<symbol id="c" viewBox="0 0 40 40">
		<rect width="40" height="40" rx="9" fill="var(--hue-indigo)" />
		<path d="M20 9v22M12.5 16.5h15" stroke="var(--surface)" stroke-width="3.5" />
	</symbol>
	<symbol id="m" viewBox="0 0 40 40">
		<rect width="40" height="40" rx="9" fill="var(--hue-cypress-soft)" />
		<circle cx="20" cy="20" r="8" fill="none" stroke="var(--hue-cypress)" stroke-width="3" />
	</symbol>
	<symbol id="o" viewBox="0 0 40 40">
		<rect width="40" height="40" rx="9" fill="var(--hue-ochre-soft)" />
		<path d="M12 20h16" stroke="var(--hue-ochre)" stroke-width="3.5" />
	</symbol>
</svg>
<figure>
	<div class="cloth" role="img" aria-label="{caption}: {groups.map((g) => g.label).join(', ')}">
		{#each groups as group (group.id)}
			{#each { length: group.n }, i (i)}
				<svg viewBox="0 0 40 40"><use href="#{group.id}" /></svg>
			{/each}
		{/each}
	</div>
	<figcaption>
		<div class="key">
			{#each groups as group (group.id)}
				<span>
					<svg viewBox="0 0 40 40" aria-hidden="true"><use href="#{group.id}" /></svg>{group.label}
				</span>
			{/each}
		</div>
		<p class="small muted">{caption}</p>
	</figcaption>
</figure>

<style>
	.cloth {
		display: grid;
		grid-template-columns: repeat(10, 1fr);
		gap: 4px;
	}
	.cloth svg {
		display: block;
		width: 100%;
	}
	.key {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 1.1rem;
		margin-block: 0.9rem 0.25rem;
		font-weight: 600;
	}
	.key svg {
		width: 1.25rem;
		height: 1.25rem;
		vertical-align: -0.25rem;
		margin-inline-end: 0.4rem;
	}
</style>
