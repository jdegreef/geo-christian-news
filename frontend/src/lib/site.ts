import type { Locale } from '#lib/paraglide/runtime.js';

export const SITE_HOST = 'church.observer';
/** The address search engines and shared links use, whichever address the page was opened at. */
export const SITE_URL = `https://${SITE_HOST}`;

/**
 * Where the photos are: a folder on this site, or the full address of the Cloudflare R2
 * bucket that holds copies of them. See "Photos on Cloudflare R2" in the README.
 */
export const PHOTOS: string = '/photos';

/**
 * The languages search engines may list. Add one only when a person has checked its translation
 * and the owner has asked for it. Until then its pages carry `noindex` and a note to readers.
 */
export const LISTED_LANGUAGES: Locale[] = ['en'];
