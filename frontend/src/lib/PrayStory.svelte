<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import type { Story } from '#lib/types.ts';

	/** A story's prayer with nothing else on the screen, to pray alone or to hold up in a group. */
	let { story }: { story: Story } = $props();
	let dialog = $state<HTMLDialogElement>();
</script>

<button class="btn no-print" onclick={() => dialog?.showModal()}>{m.pray_story()}</button>

<dialog bind:this={dialog} aria-labelledby="pray-story-about">
	<div class="room">
		<p id="pray-story-about">{story.headline}</p>
		<p class="prayer">{story.prayer}</p>
		<button class="btn" onclick={() => dialog?.close()}>{m.pray_amen()}</button>
	</div>
</dialog>

<style>
	dialog {
		width: 100vw;
		height: 100dvh;
		max-width: none;
		max-height: none;
		padding: 0;
		border: 0;
		background: var(--bg);
		color: var(--text);
	}
	:global(html:has(dialog[open] .room)) {
		overflow: hidden;
	}
	.room {
		display: grid;
		align-content: center;
		justify-items: center;
		gap: 2rem;
		min-height: 100%;
		padding: 2rem 1.5rem;
		text-align: center;
	}
	#pray-story-about {
		max-width: 34rem;
		color: var(--muted);
	}
	.room .prayer {
		max-width: 24ch;
		font: 500 clamp(1.75rem, 5vw, 3rem) / 1.35 var(--font-display);
		text-wrap: balance;
	}
</style>
