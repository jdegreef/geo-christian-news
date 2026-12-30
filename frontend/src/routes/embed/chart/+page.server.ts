import { chartFrom } from '#lib/server/chart.ts';

export const load = ({ fetch, url }) => chartFrom(fetch, url);
