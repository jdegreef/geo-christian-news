import { api } from '#lib/server/api.ts';
import type { Learn } from '#lib/types.ts';

export const load = ({ fetch }) => api<Learn>(fetch, 'learn/');
