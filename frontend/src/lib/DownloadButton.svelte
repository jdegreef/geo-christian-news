<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';

	let {
		label,
		file,
		make,
		solid = false
	}: {
		label: string;
		/** The name the file is saved under. */
		file: string;
		make: () => Promise<Blob>;
		solid?: boolean;
	} = $props();

	let state = $state<'busy' | 'failed'>();
	async function download() {
		state = 'busy';
		try {
			const link = document.createElement('a');
			link.href = URL.createObjectURL(await make());
			link.download = file;
			link.click();
			// Safari needs the address for a moment after the click.
			setTimeout(() => URL.revokeObjectURL(link.href), 60_000);
			state = undefined;
		} catch (cause) {
			console.error('File not made', cause);
			state = 'failed';
		}
	}
</script>

<button
	class={['btn', solid ? 'btn-solid' : 'btn-primary']}
	disabled={state === 'busy'}
	onclick={download}
>
	{state === 'busy' ? m.download_busy() : label}
</button>
<span class="small" role="status">{state === 'failed' ? m.download_failed() : ''}</span>

<style>
	button:disabled {
		cursor: progress;
		opacity: 0.7;
	}
	span:empty {
		position: absolute;
	}
</style>
