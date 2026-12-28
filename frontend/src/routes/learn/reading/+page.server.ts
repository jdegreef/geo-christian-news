import { api } from '#lib/server/api.ts';
import type { Learn } from '#lib/types.ts';

export const load = async ({ fetch }) => ({ lists: (await api<Learn>(fetch, 'learn/')).reading });
