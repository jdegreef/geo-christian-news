<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { question = '' }: { question?: string } = $props();
</script>

<!-- A plain form, so it works before scripts load and without them. -->
<form action={localizeHref('/ask')}>
	{#key question}
		<input
			class="field"
			type="search"
			name="q"
			required
			minlength="2"
			maxlength="100"
			autocomplete="off"
			aria-label={m.ask_label()}
			placeholder={m.ask_label()}
			value={question}
		/>
	{/key}
	<button class="btn btn-solid">{m.ask_send()}</button>
</form>

<style>
	form {
		display: flex;
		gap: 0.5rem;
	}
	.field {
		flex: 1;
		min-width: 0;
	}
</style>
