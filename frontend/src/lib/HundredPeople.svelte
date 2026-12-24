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
		<path fill="#fff" d="M0 0h40v40H0z" />
		<g fill="none" stroke="#232f86" stroke-width="3">
			<circle cx="20" cy="20" r="14" /><circle cx="20" cy="20" r="7" />
		</g>
	</symbol>
	<symbol id="m" viewBox="0 0 40 40">
		<path fill="#5263c6" d="M0 0h40v40H0z" />
		<path
			d="M20 3 37 20 20 37 3 20zM20 12l8 8-8 8-8-8z"
			fill="none"
			stroke="#dfe3ff"
			stroke-width="2.5"
		/>
	</symbol>
	<symbol id="o" viewBox="0 0 40 40">
		<path fill="#ff8b73" d="M0 0h40v40H0z" />
		<path
			d="M4 10q8-8 16 0t16 0M4 20q8-8 16 0t16 0M4 30q8-8 16 0t16 0"
			fill="none"
			stroke="#171c45"
			stroke-width="3"
		/>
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
		<small>{caption}</small>
	</figcaption>
</figure>

<style>
	.cloth {
		display: grid;
		grid-template-columns: repeat(10, 1fr);
		gap: 3px;
	}
	.cloth svg {
		display: block;
		width: 100%;
	}
	.key {
		display: flex;
		flex-wrap: wrap;
		gap: 6px 22px;
		margin-block-start: 12px;
		font-weight: 700;
	}
	.key svg {
		width: 22px;
		height: 22px;
		vertical-align: -5px;
		margin-inline-end: 7px;
	}
</style>
