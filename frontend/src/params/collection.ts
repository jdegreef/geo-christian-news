import { COLLECTIONS } from '#lib/collections.ts';

export const match = (name: string) => COLLECTIONS.some((c) => c.path === `/${name}`);
