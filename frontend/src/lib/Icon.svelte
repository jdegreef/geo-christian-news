<script lang="ts" module>
	// Ochorus's line icons: 24-unit box, 1.8 stroke, round ends.
	const PATHS = {
		globe:
			'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18',
		news: 'M4 5h13v14H6a2 2 0 0 1-2-2zM17 9h3v8a2 2 0 0 1-2 2h-1M8 9h5M8 13h5',
		tiles: 'M4 4h6.5v6.5H4zM13.5 4H20v6.5h-6.5zM4 13.5h6.5V20H4zM13.5 13.5H20V20h-6.5z',
		bars: 'M5 20V11M12 20V4M19 20v-6',
		heart: 'M12 20.5S4 15.9 4 10.3A4.3 4.3 0 0 1 12 8a4.3 4.3 0 0 1 8 2.3c0 5.6-8 10.2-8 10.2z',
		candle:
			'M9 11h6v10H9zM12 11V9M12 3c1.6 1.6 2.2 2.6 2.2 3.8a2.2 2.2 0 0 1-4.4 0C9.8 5.6 10.4 4.6 12 3zM6 21h12',
		quote: 'M4 5h16v11h-8l-4 4v-4H4zM8 9h8M8 12h5',
		book: 'M12 7c-2-1.6-4.6-2-8-2v13c3.4 0 6 .4 8 2 2-1.6 4.6-2 8-2V5c-3.4 0-6 .4-8 2zM12 7v13',
		photo: 'M4 5h16v14H4zM4 16l4.5-4.5 4 4 2.5-2.5 5 5M15 9.5h.01',
		info: 'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M12 11v5M12 8h.01',
		search: 'M4 11a7 7 0 1 0 14 0a7 7 0 1 0-14 0M20 20l-3.9-3.9',
		menu: 'M4 7h16M4 12h16M4 17h16',
		previous: 'M15 5l-7 7 7 7',
		next: 'M9 5l7 7-7 7',
		pause: 'M9 5v14M15 5v14',
		play: 'M8 5l11 7-11 7z',
		listen: 'M4 14v-2a8 8 0 0 1 16 0v2M4 14h3v6H6a2 2 0 0 1-2-2zM20 14h-3v6h1a2 2 0 0 0 2-2z',
		close: 'M6 6l12 12M18 6 6 18'
	};
	export type IconName = keyof typeof PATHS;
</script>

<script lang="ts">
	let { name, size = 18 }: { name: IconName; size?: number } = $props();
</script>

<svg
	width={size}
	height={size}
	viewBox="0 0 24 24"
	fill="none"
	stroke="currentColor"
	stroke-width="1.8"
	stroke-linecap="round"
	stroke-linejoin="round"
	aria-hidden="true"
>
	<path d={PATHS[name]} />
</svg>
