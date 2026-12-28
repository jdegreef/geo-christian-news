<script lang="ts">
	import { enhance } from '$app/forms';
	import CopyButton from '#lib/CopyButton.svelte';
	import CountryPicker from '#lib/CountryPicker.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { SITE_URL } from '#lib/site.ts';

	let { data, form } = $props();
	// svelte-ignore state_referenced_locally
	let chosen = $state(form?.countries ?? data.chosen);
	let sending = $state(false);

	const names = $derived(
		data.regions
			.flatMap((region) => region.countries)
			.filter(({ slug }) => chosen.includes(slug))
			.map(({ name }) => name)
			.join(', ')
	);
	const feed = $derived(
		localizeHref('/news/feed.xml') +
			(chosen.length ? `?${new URLSearchParams(chosen.map((slug) => ['c', slug]))}` : '')
	);
	const problem = $derived(
		!form || form.status === 204
			? ''
			: form.status === 400
				? m.follow_invalid()
				: form.status === 429
					? m.email_busy()
					: m.email_failed()
	);
</script>

<PageHead title={m.follow_title()} description={m.follow_intro()} listed={false} />
<div class="section col">
	<h1>{m.follow_title()}</h1>
	<p class="lead">{m.follow_intro()}</p>
	<div role="status">
		{#if form?.status === 204}
			<p class="sent card">{m.email_check({ email: form.email })}</p>
		{/if}
	</div>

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
		<section>
			<h2>{m.follow_choose()}</h2>
			<CountryPicker regions={data.regions} bind:chosen />
			{#if names}<p class="chosen">{m.follow_chosen({ names })}</p>{/if}
		</section>
		<section>
			<h2>{m.follow_email()}</h2>
			{#if data.open}
				<p>{m.follow_email_intro()}</p>
				<label for="follow-email">{m.email_label()}</label>
				<div class="row">
					<input
						id="follow-email"
						class="field"
						name="email"
						type="email"
						autocomplete="email"
						required
						maxlength="254"
						value={form?.email ?? ''}
						aria-describedby={problem ? 'follow-problem' : 'follow-privacy'}
					/>
					<button class="btn btn-solid" aria-disabled={sending}>{m.follow_send()}</button>
				</div>
				<input class="trap" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" />
				{#if problem}
					<p id="follow-problem" class="problem small" role="alert">{problem}</p>
				{/if}
				<p id="follow-privacy" class="muted small">{m.email_privacy()}</p>
			{:else}
				<p>{m.follow_email_soon()}</p>
			{/if}
		</section>
	</form>

	<section>
		<h2>{m.follow_app()}</h2>
		<p>{m.follow_app_intro()}</p>
		<div class="row">
			<input
				class="field"
				readonly
				aria-label={m.follow_feed()}
				value={SITE_URL + feed}
				onfocus={(event) => event.currentTarget.select()}
			/>
			<CopyButton text={SITE_URL + feed} label={m.follow_feed_copy()} />
		</div>
	</section>
</div>

<style>
	.lead {
		margin-block-start: 0.75rem;
		font-size: 1.125rem;
	}
	form {
		position: relative;
	}
	section {
		margin-block-start: 2.75rem;
	}
	h2 {
		margin-block-end: 0.75rem;
	}
	.sent {
		margin-block-start: 1.5rem;
		padding: 1rem 1.25rem;
		font-weight: 600;
		overflow-wrap: anywhere;
	}
	.chosen {
		margin-block-start: 1rem;
		font-weight: 600;
	}
	label {
		display: block;
		margin-block: 1rem 0.4rem;
		font-weight: 600;
	}
	.row {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.5rem;
		max-width: 40rem;
		margin-block-end: 0.5rem;
	}
	.row .field {
		flex: 1 1 14rem;
	}
	section > p + .row {
		margin-block-start: 1rem;
	}
	.problem {
		color: var(--danger);
	}
</style>
