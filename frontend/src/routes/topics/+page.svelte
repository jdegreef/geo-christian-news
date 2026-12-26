<script lang="ts">
	import PageHead from '#lib/PageHead.svelte';
	import TopicCards from '#lib/TopicCards.svelte';
	import { m } from '#lib/paraglide/messages.js';

	let { data } = $props();
</script>

<PageHead
	title={m.nav_topics()}
	description={m.topics_intro()}
	listed={data.topics.some((t) => t.finished)}
/>
<section class="section">
	<div class="col">
		<div class="section-head">
			<div>
				<h1>{m.nav_topics()}</h1>
				<p class="muted">{m.topics_intro()}</p>
			</div>
		</div>
		<TopicCards topics={data.topics} />
	</div>
</section>
