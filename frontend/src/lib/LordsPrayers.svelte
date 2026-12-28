<script lang="ts">
	import Cite from '#lib/Cite.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import type { numbered } from '#lib/references.ts';
	import type { LordsPrayer } from '#lib/types.ts';

	/** The Lord's Prayer in each language, with a box to find one. */
	let { prayers, references }: { prayers: LordsPrayer[]; references: ReturnType<typeof numbered> } =
		$props();

	const plain = (text: string) =>
		text
			.normalize('NFD')
			.replace(/\p{Diacritic}/gu, '')
			.toLowerCase();
	let query = $state('');
	const shown = $derived(
		prayers.filter((p) => plain(`${p.name} ${p.own_name} ${p.where}`).includes(plain(query.trim())))
	);
</script>

<label for="find-language">{m.worship_find()}</label>
<input id="find-language" type="search" bind:value={query} autocomplete="off" />
<p class="small muted" role="status">
	{shown.length ? m.worship_found({ n: String(shown.length) }) : m.worship_none()}
</p>

<ul>
	{#each shown as prayer (prayer.tag)}
		<li class="card" id="prayer-{prayer.tag}">
			<h2>{prayer.name}</h2>
			<p class="small muted">
				{#if prayer.own_name && prayer.own_name !== prayer.name}
					<bdi lang={prayer.tag}>{prayer.own_name}</bdi>{#if prayer.where}<br />{/if}
				{/if}
				{prayer.where}
			</p>
			<blockquote lang={prayer.tag} dir={prayer.rtl ? 'rtl' : 'ltr'}>{prayer.text}</blockquote>
			<p class="rights muted">
				{m.worship_rights({ version: prayer.version, rights: prayer.rights })}<Cite
					sources={[prayer.source]}
					{references}
				/>
			</p>
		</li>
	{/each}
</ul>

<style>
	label {
		display: block;
		margin-block-end: 0.4rem;
		font-weight: 600;
	}
	input {
		width: min(100%, 26rem);
		min-height: 44px;
		padding-inline: 0.9rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		background: var(--surface);
		color: var(--text);
		font: inherit;
	}
	input + p {
		margin-block: 0.5rem 1.5rem;
	}
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(20rem, 100%), 1fr));
		gap: 1.25rem;
	}
	li {
		display: flex;
		flex-direction: column;
		padding: 1.25rem 1.4rem;
	}
	h2 {
		font-size: var(--fs-h3);
	}
	blockquote {
		flex: 1;
		margin: 0.9rem 0;
		line-height: 1.8;
		overflow-wrap: break-word;
	}
	.rights {
		font-size: var(--fs-eyebrow);
		line-height: 1.4;
	}
</style>
