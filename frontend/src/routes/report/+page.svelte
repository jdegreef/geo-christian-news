<script lang="ts">
	import { enhance } from '$app/forms';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data, form } = $props();
	let sending = $state(false);
	const problem = $derived(
		!form || form.status === 204
			? ''
			: form.status === 400
				? m.report_length()
				: form.status === 429
					? m.report_busy()
					: m.email_failed()
	);
</script>

<PageHead title={m.report_title()} description={m.report_intro()} listed={false} />
<div class="section col">
	<h1>{m.report_title()}</h1>
	<div role="status">
		{#if form?.status === 204}<p class="lead">{m.report_thanks()}</p>{/if}
	</div>
	{#if form?.status === 204}
		{#if data.page}<a class="btn btn-primary" href={data.page}>{m.report_back()}</a>{/if}
	{:else}
		<p class="lead">{m.report_intro()}</p>
		<form
			method="POST"
			{@attach enhance(({ cancel }) => {
				if (sending) return cancel();
				sending = true;
				return async ({ update }) => {
					await update({ reset: false });
					sending = false;
				};
			})}
		>
			{#if data.page}
				<p>{m.report_about()} <a href={data.page}>{data.page}</a></p>
				<input type="hidden" name="page" value={data.page} />
			{/if}
			<label for="report-text">{m.report_label()}</label>
			<textarea
				id="report-text"
				class="field"
				name="text"
				rows="7"
				required
				minlength="10"
				maxlength="3000"
				aria-describedby={problem ? 'report-problem report-hint' : 'report-hint'}
				value={form?.text ?? ''}></textarea>
			<p id="report-hint" class="small">{m.report_hint()}</p>
			<input class="trap" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" />
			{#if problem}<p id="report-problem" class="problem" role="alert">{problem}</p>{/if}
			<button class="btn btn-solid" aria-disabled={sending}>{m.report_send()}</button>
			<p class="small muted">{m.report_privacy()}</p>
		</form>
	{/if}
</div>

<style>
	.lead {
		margin-block: 0.75rem 1.5rem;
		font-size: 1.125rem;
	}
	form {
		position: relative;
		display: grid;
		justify-items: start;
		gap: 0.6rem;
		max-width: 42rem;
	}
	form p {
		overflow-wrap: anywhere;
	}
	label {
		margin-block-start: 0.75rem;
		font-weight: 600;
	}
	textarea {
		width: 100%;
		resize: vertical;
	}
	.problem {
		color: var(--danger);
	}
</style>
