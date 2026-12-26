import { m } from '#lib/paraglide/messages.js';
import type { IconName } from '#lib/Icon.svelte';

/** The site's sections, in menu order. The menu bar and the footer both use this list. */
export const SECTIONS: { path: string; label: () => string; icon: IconName; hue: string }[] = [
	{ path: '/countries', label: m.nav_countries, icon: 'globe', hue: 'indigo' },
	{ path: '/news', label: m.nav_news, icon: 'news', hue: 'ochre' },
	{ path: '/compare', label: m.nav_compare, icon: 'bars', hue: 'cypress' },
	{ path: '/pray', label: m.nav_pray, icon: 'heart', hue: 'oxblood' },
	{ path: '/facts', label: m.nav_facts, icon: 'quote', hue: 'ochre' },
	{ path: '/about', label: m.nav_about, icon: 'info', hue: 'slate' }
];
