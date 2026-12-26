<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';

	let { text, label }: { text: string; label: string } = $props();

	let state = $state<'copied' | 'blocked'>();
	let timer: ReturnType<typeof setTimeout>;
	async function copy() {
		clearTimeout(timer);
		try {
			await navigator.clipboard.writeText(text);
			state = 'copied';
			timer = setTimeout(() => (state = undefined), 3000);
		} catch {
			state = 'blocked';
		}
	}
</script>

<button class="btn btn-primary" onclick={copy}>{state === 'copied' ? m.copied() : label}</button>
<span class={['small', { unseen: state !== 'blocked' }]} role="status">
	{state === 'blocked' ? m.copy_blocked() : state === 'copied' ? m.copied() : ''}
</span>
