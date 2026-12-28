<script lang="ts">
	import { enhance } from '$app/forms';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';

	/** The page a link in our emails opens. `ask` and `done` are each a title and a line below it. */
	let {
		token,
		status,
		ask,
		button,
		done,
		next
	}: {
		token: string;
		/** What came of pressing the button. */
		status?: number;
		ask: [string, string];
		button: string;
		done: [string, string];
		/** Where to go afterwards. */
		next: { href: string; label: string };
	} = $props();
	const [title, text] = $derived(
		status === 204 ? done : status === 400 ? [m.email_expired_title(), m.email_expired()] : ask
	);
	const finished = $derived(status === 204 || status === 400);
</script>

<PageHead {title} listed={false} />
<section class="section">
	<div class="col">
		<div role="status">
			<h1>{title}</h1>
			<p>{text}</p>
		</div>
		{#if finished}
			<a class="btn btn-primary" href={next.href}>{next.label}</a>
		{:else}
			<form method="POST" {@attach enhance()}>
				<input type="hidden" name="token" value={token} />
				<button class="btn btn-solid">{button}</button>
			</form>
			{#if status}<p class="problem" role="alert">{m.email_failed()}</p>{/if}
		{/if}
	</div>
</section>

<style>
	h1 {
		margin-block-end: 0.75rem;
	}
	form,
	a {
		margin-block-start: 1.5rem;
	}
	.problem {
		margin-block-start: 0.75rem;
		color: var(--danger);
	}
</style>
