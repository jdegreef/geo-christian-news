<script lang="ts">
	import { enhance } from '$app/forms';
	import { m } from '#lib/paraglide/messages.js';

	/** `form`: what came of the last try. `title`, `intro`: what the reader signs up for. */
	let {
		form,
		title = m.email_title(),
		intro = m.email_intro()
	}: {
		form: { email: string; status: number } | null;
		title?: string;
		intro?: string;
	} = $props();
	let sending = $state(false);

	const problem = $derived(
		!form || form.status === 204
			? ''
			: form.status === 400
				? m.email_invalid()
				: form.status === 429
					? m.email_busy()
					: m.email_failed()
	);
</script>

<div class="card">
	<div>
		<h2>{title}</h2>
		<p class="muted">{intro}</p>
	</div>
	<div role="status">
		{#if form?.status === 204}<p class="sent">{m.email_check({ email: form.email })}</p>{/if}
	</div>
	{#if form?.status !== 204}
		<form
			method="POST"
			action="#email"
			{@attach enhance(({ cancel }) => {
				if (sending) return cancel();
				sending = true;
				return async ({ update }) => {
					await update({ reset: false });
					sending = false;
				};
			})}
		>
			<label for="email-address">{m.email_label()}</label>
			<div class="row">
				<input
					id="email-address"
					name="email"
					type="email"
					autocomplete="email"
					required
					maxlength="254"
					value={form?.email ?? ''}
					aria-invalid={form?.status === 400}
					aria-describedby={problem ? 'email-problem' : 'email-privacy'}
				/>
				<button class="btn btn-solid" aria-disabled={sending}>{m.email_send()}</button>
			</div>
			<!-- People never see this field. Programs that fill in every field give themselves away. -->
			<input class="trap" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" />
			{#if problem}<p id="email-problem" class="problem small" role="alert">{problem}</p>{/if}
			<p id="email-privacy" class="muted small">{m.email_privacy()}</p>
		</form>
	{/if}
</div>

<style>
	.card {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(20rem, 100%), 1fr));
		gap: 1.25rem 2.5rem;
		padding: 1.75rem;
	}
	[role='status']:not(:has(.sent)) {
		display: contents;
	}
	h2 {
		margin-block-end: 0.4rem;
	}
	.sent {
		font-weight: 600;
		overflow-wrap: anywhere;
	}
	form {
		position: relative;
		display: grid;
		gap: 0.5rem;
	}
	label {
		font-weight: 600;
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
	}
	.row input {
		flex: 1 1 14rem;
		min-height: 44px;
		padding: 0.5rem 0.8rem;
		border: 1px solid var(--border-strong);
		border-radius: var(--radius-sm);
		background: var(--bg);
		color: var(--text);
		font: inherit;
	}
	.problem {
		color: var(--danger);
	}
</style>
