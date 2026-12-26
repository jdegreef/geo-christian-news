<script lang="ts">
	import { m } from '#lib/paraglide/messages.js';

	/** The parts of a long page, beside its text on a wide screen, with the one in view marked. */
	let { parts }: { parts: { id: string; title: string }[] } = $props();

	let reading = $state('');
	$effect(() => {
		const watcher = new IntersectionObserver(
			(seen) => {
				for (const part of seen) if (part.isIntersecting) reading = part.target.id;
			},
			// A thin line, a third of the way down the screen.
			{ rootMargin: '-33% 0px -66% 0px' }
		);
		for (const { id } of parts) {
			const part = document.getElementById(id);
			if (part) watcher.observe(part);
		}
		return () => watcher.disconnect();
	});
</script>

<nav aria-label={m.history_contents()}>
	<h2 class="eyebrow">{m.history_contents()}</h2>
	<ol>
		{#each parts as { id, title } (id)}
			<li><a href="#{id}" aria-current={reading === id ? 'location' : undefined}>{title}</a></li>
		{/each}
	</ol>
</nav>

<style>
	h2 {
		color: var(--muted);
	}
	ol {
		margin-block-start: 0.6rem;
	}
	a {
		display: block;
		padding-block: 0.4rem;
		font-size: var(--fs-small);
		line-height: 1.4;
	}
	a[aria-current] {
		color: var(--text);
		font-weight: 600;
	}
	@media (min-width: 900px) {
		nav {
			position: sticky;
			inset-block-start: 5.5rem;
			align-self: start;
		}
	}
</style>
