import { redirect } from '@sveltejs/kit';
import { localizeHref } from '#lib/paraglide/runtime.js';

/** The list of regions is one of the ways to browse the countries. */
export const load = () => redirect(307, localizeHref('/countries?by=region'));
