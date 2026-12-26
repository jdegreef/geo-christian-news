<script lang="ts">
	import { enhance } from '$app/forms';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data, form } = $props();
	const [title, text] = $derived(
		form?.status === 204
			? [m.email_done_title(), m.email_done()]
			: form?.status === 400
				? [m.email_expired_title(), m.email_expired()]
				: [m.email_confirm_title(), m.email_confirm_intro()]
	);
	const finished = $derived(form?.status === 204 || form?.status === 400);
</script>

<PageHead {title} listed={false} />
<section class="section">
	<div class="col">
		<div role="status">
			<h1>{title}</h1>
			<p>{text}</p>
		</div>
		{#if finished}
			<a class="btn btn-primary" href={localizeHref('/pray')}>{m.nav_pray()}</a>
		{:else}
			<form method="POST" {@attach enhance()}>
				<input type="hidden" name="token" value={data.token} />
				<button class="btn btn-solid">{m.email_confirm()}</button>
			</form>
			{#if form}<p class="problem" role="alert">{m.email_failed()}</p>{/if}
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
