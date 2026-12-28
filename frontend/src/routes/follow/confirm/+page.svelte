<script lang="ts">
	import ConfirmEmail from '#lib/ConfirmEmail.svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data, form } = $props();
</script>

<ConfirmEmail
	token={data.token}
	status={form?.status}
	ask={[m.follow_confirm_title(), m.follow_confirm_intro()]}
	button={m.follow_confirm()}
	done={[m.follow_done_title(), m.follow_done()]}
	next={{ href: localizeHref('/news'), label: m.news_all() }}
/>
