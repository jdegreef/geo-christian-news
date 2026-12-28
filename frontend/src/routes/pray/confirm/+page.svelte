<script lang="ts">
	import ConfirmEmail from '#lib/ConfirmEmail.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data, form } = $props();
</script>

<ConfirmEmail
	token={data.token}
	status={form?.status}
	ask={[m.email_confirm_title(), m.email_confirm_intro()]}
	button={m.email_confirm()}
	done={[m.email_done_title(), m.email_done()]}
	next={{ href: localizeHref('/pray'), label: m.nav_pray() }}
/>
