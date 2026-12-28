import { m } from '#lib/paraglide/messages.js';
import type { IconName } from '#lib/Icon.svelte';

/** The site's sections, in menu order. The menu bar and the footer both use this list. */
export const SECTIONS: { path: string; label: () => string; icon: IconName; hue: string }[] = [
	{ path: '/countries', label: m.nav_countries, icon: 'globe', hue: 'indigo' },
	{ path: '/topics', label: m.nav_topics, icon: 'tiles', hue: 'plum' },
	{ path: '/news', label: m.nav_news, icon: 'news', hue: 'ochre' },
	{ path: '/compare', label: m.nav_compare, icon: 'bars', hue: 'cypress' },
	{ path: '/pray', label: m.nav_pray, icon: 'heart', hue: 'oxblood' },
	{ path: '/facts', label: m.nav_facts, icon: 'quote', hue: 'ochre' },
	{ path: '/about', label: m.nav_about, icon: 'info', hue: 'slate' }
];

/** Pages the menu bar has no room for. The footer and the Compare page link to them. */
export const MORE: { path: string; label: () => string; intro: () => string }[] = [
	{ path: '/rankings', label: m.rank_title, intro: m.rank_intro },
	{ path: '/needs', label: m.needs_title, intro: m.needs_intro }
];

/** What a visitor can do here, for the footer. */
export const TOOLS: { path: string; label: () => string }[] = [
	{ path: '/ask', label: m.ask_title },
	{ path: '/follow', label: m.follow_title },
	{ path: '/church-map', label: m.churchmap_title }
];
