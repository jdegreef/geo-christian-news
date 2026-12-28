<script lang="ts">
	/**
	 * Reads the page aloud: a button in the menu bar, and a small player while it speaks.
	 * The browser's own voice does the work, so it costs nothing and works for every page.
	 */
	import { onMount } from 'svelte';
	import { beforeNavigate } from '$app/navigation';
	import Icon from '#lib/Icon.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { getLocale } from '#lib/paraglide/runtime.js';
	import { piecesOf, startAt, type Piece } from '#lib/speech.ts';

	/** How long a voice may take to begin before we say there is none. */
	const PATIENCE = 6000;

	let able = $state(false);
	let phase = $state<'playing' | 'paused' | 'failed'>();
	let pieces = $state.raw<Piece[]>([]);
	let at = $state(0);
	let button = $state<HTMLButtonElement>();
	/** Only the newest piece may move things on: stopping one also ends it. */
	let turn = 0;
	let waiting: ReturnType<typeof setTimeout> | undefined;
	// Held here because Chrome forgets a voice's events once nothing refers to it.
	let utterance: SpeechSynthesisUtterance;

	onMount(() => {
		able = 'speechSynthesis' in window;
		// Otherwise the voice goes on after the page has closed.
		const quiet = () => able && speechSynthesis.cancel();
		addEventListener('pagehide', quiet);
		return () => removeEventListener('pagehide', quiet);
	});
	beforeNavigate(({ to, from }) => {
		if (to?.url.pathname !== from?.url.pathname) stop();
	});

	$effect(() => {
		const block = phase === 'playing' || phase === 'paused' ? pieces[at]?.block : undefined;
		block?.setAttribute('data-speaking', '');
		return () => block?.removeAttribute('data-speaking');
	});

	function hush() {
		turn++;
		clearTimeout(waiting);
		if (able) speechSynthesis.cancel();
	}
	function stop() {
		if (!phase) return;
		hush();
		phase = undefined;
	}
	function fail() {
		hush();
		phase = 'failed';
	}
	function say(place: number) {
		hush();
		if (place >= pieces.length) {
			phase = undefined;
			return;
		}
		at = place;
		phase = 'playing';
		const mine = turn;
		utterance = new SpeechSynthesisUtterance(pieces[place].text);
		utterance.lang = getLocale();
		utterance.onstart = () => clearTimeout(waiting);
		utterance.onend = () => mine === turn && say(place + 1);
		utterance.onerror = () => mine === turn && fail();
		waiting = setTimeout(fail, PATIENCE);
		speechSynthesis.speak(utterance);
	}
	function start() {
		pieces = piecesOf(document.getElementById('content')!, getLocale());
		if (pieces.length) say(startAt(pieces));
	}
	// Pausing stops the voice and carrying on repeats the piece, because the browser's own
	// pause does nothing on Android.
	function toggle() {
		if (phase === 'paused') return say(at);
		hush();
		phase = 'paused';
	}
	function close() {
		stop();
		button?.focus();
	}
</script>

{#if able}
	<button
		class="open"
		bind:this={button}
		aria-label={phase ? m.listen_stop() : m.listen()}
		title={phase ? m.listen_stop() : m.listen()}
		onclick={() => (phase ? stop() : start())}
	>
		<Icon name="listen" size={20} />
	</button>
{/if}
{#if phase}
	<div class="player card no-print" role="region" aria-label={m.listen_player()}>
		{#if phase === 'failed'}
			<p role="alert">{m.listen_failed()}</p>
		{:else}
			<p aria-hidden="true">{pieces[at].text}</p>
			<button aria-label={m.listen_back()} onclick={() => say(Math.max(at - 1, 0))}>
				<Icon name="previous" />
			</button>
			<button aria-label={phase === 'paused' ? m.listen_play() : m.listen_pause()} onclick={toggle}>
				<Icon name={phase === 'paused' ? 'play' : 'pause'} />
			</button>
			<button aria-label={m.listen_next()} onclick={() => say(at + 1)}>
				<Icon name="next" />
			</button>
		{/if}
		<button aria-label={m.listen_stop()} onclick={close}><Icon name="close" /></button>
	</div>
{/if}

<style>
	button {
		display: grid;
		flex: none;
		place-items: center;
		width: 44px;
		height: 44px;
		border: 0;
		border-radius: var(--radius-sm);
		background: none;
		color: var(--text);
		cursor: pointer;
	}
	button:hover {
		background: var(--accent-soft);
	}
	.player {
		position: fixed;
		inset-inline: 0;
		inset-block-end: max(0.75rem, env(safe-area-inset-bottom));
		display: flex;
		align-items: center;
		width: min(34rem, 100% - 1.5rem);
		margin-inline: auto;
		padding: 0.4rem 0.5rem 0.4rem 1rem;
		box-shadow: var(--shadow-popover);
	}
	p {
		flex: 1;
		padding-inline-end: 0.5rem;
		font-size: var(--fs-small);
	}
	p[aria-hidden] {
		overflow: hidden;
		white-space: nowrap;
		text-overflow: ellipsis;
	}
	:global([data-speaking]) {
		border-radius: 4px;
		outline: 2px solid var(--gold);
		outline-offset: 4px;
	}
</style>
