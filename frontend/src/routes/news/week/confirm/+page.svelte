<script lang="ts">
	import ConfirmEmail from '#lib/ConfirmEmail.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data, form } = $props();
</script>

<ConfirmEmail
	token={data.token}
	status={form?.status}
	ask={[m.week_confirm_title(), m.week_confirm_intro()]}
	button={m.week_confirm()}
	done={[m.email_done_title(), m.week_done()]}
	next={{ href: localizeHref('/news/week'), label: m.week_title() }}
/>
