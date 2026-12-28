import { onePhoto } from '#lib/server/photos.ts';

export const load = ({ fetch, params }) => onePhoto(fetch, params.folder, params.file);
