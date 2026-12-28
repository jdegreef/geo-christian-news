<script lang="ts">
	import Anniversaries from '#lib/Anniversaries.svelte';
	import PageHead from '#lib/PageHead.svelte';
	import Pills from '#lib/Pills.svelte';
	import { monthOf } from '#lib/dates.svelte.ts';
	import { m } from '#lib/paraglide/messages.js';
	import { localizeHref } from '#lib/paraglide/runtime.js';

	let { data } = $props();
	const title = $derived(m.day_month_title({ month: monthOf(data.month) }));
	const months = $derived(
		Array.from({ length: 12 }, (_, i) => ({
			key: String(i + 1),
			text: monthOf(i + 1),
			href: localizeHref(`/on-this-day/${i + 1}`),
			on: i + 1 === data.month
		}))
	);
</script>

<PageHead {title} description={m.day_intro()} listed={false} />
<div class="section col">
	<p class="small"><a href={localizeHref('/on-this-day')}>{m.day_title()}</a></p>
	<h1>{title}</h1>
	<div class="months"><Pills label={m.day_months()} items={months} /></div>
	<Anniversaries events={data.events} dated />
	<p class="small muted note">{m.day_dates_note()}</p>
</div>

<style>
	h1 {
		margin-block: 0.5rem 1.5rem;
	}
	.months {
		margin-block-end: 2rem;
	}
	.note {
		margin-block-start: 1.5rem;
	}
</style>
