<script lang="ts">
	import type { Snippet } from 'svelte';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';
	import { SITE_HOST } from '#lib/site.ts';

	/** A page made to be printed. On screen it looks like the paper it will be. */
	let {
		back,
		label,
		more = back,
		children
	}: {
		/** The page this one belongs to, and the words of the link to it. */
		back: string;
		label: string;
		/** The page the paper sends its reader to. */
		more?: string;
		children: Snippet;
	} = $props();
</script>

<div class="bar col no-print">
	<a href={localizeHref(back)}>{label}</a>
	<button class="btn btn-solid" onclick={() => window.print()}>{m.print()}</button>
</div>
<article class="paper">
	{@render children()}
	<div class="foot">
		<img src="/logo/logo-one-line-on-light.svg" alt={m.site_name()} width="190" height="26" />
		<p>{m.pack_more({ address: SITE_HOST + localizeHref(more) })}</p>
	</div>
</article>

<style>
	.bar {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 0.75rem;
		max-width: 52rem;
		padding-block: 1.5rem;
	}
	article {
		max-width: 52rem;
		margin: 0 auto 4rem;
		padding: clamp(1.25rem, 5vw, 3.5rem);
		background: #fff;
		color: var(--text);
		box-shadow: var(--shadow-popover);
		font-size: 0.9375rem;
		line-height: 1.5;
	}
	.foot {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 0.5rem 1rem;
		margin-block-start: 1.5rem;
		padding-block-start: 0.9rem;
		border-block-start: 1px solid var(--border);
		font-size: var(--fs-small);
	}
	@media print {
		@page {
			margin: 13mm;
		}
		article {
			max-width: none;
			margin: 0;
			padding: 0;
			box-shadow: none;
			font-size: 10pt;
			print-color-adjust: exact;
		}
		.foot {
			break-inside: avoid;
		}
	}
</style>
