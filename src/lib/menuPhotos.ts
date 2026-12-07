export interface MenuPhoto {
  id: string;
  year: number;
  takenOn?: string;
  outlet?: string;
  url: string;
  previewUrl: string;
  width: number;
  height: number;
  previewWidth: number;
  previewHeight: number;
  alt: string;
  sha256: string;
  fullSha256: string;
  previewSha256: string;
}

export function groupMenuPhotos(photos: MenuPhoto[]): { year: number; photos: MenuPhoto[] }[] {
  const groups = new Map<number, MenuPhoto[]>();
  const seen = new Set<string>();
  for (const photo of photos) {
    const fail = () => { throw new Error(`Invalid menu photo metadata: ${photo.id}`); };
    if (!photo.id?.trim() || !photo.alt?.trim() || !Number.isInteger(photo.year) || photo.year < 1900 || photo.year > 9999) fail();
    for (const checksum of [photo.sha256, photo.fullSha256, photo.previewSha256]) {
      if (!/^[a-f0-9]{64}$/.test(checksum)) fail();
    }
    for (const dimension of [photo.width, photo.height, photo.previewWidth, photo.previewHeight]) {
      if (!Number.isInteger(dimension) || dimension <= 0) fail();
    }
    for (const value of [photo.url, photo.previewUrl]) {
      const url = new URL(value);
      if (url.protocol !== 'https:' || url.host !== 'images.bbtea.sg' || url.username || url.password || !url.pathname.endsWith('.webp')) fail();
    }
    if (photo.takenOn) {
      const date = new Date(`${photo.takenOn}T00:00:00Z`);
      if (!/^\d{4}-\d{2}-\d{2}$/.test(photo.takenOn) || !Number.isFinite(date.getTime()) || date.toISOString().slice(0, 10) !== photo.takenOn || date.getUTCFullYear() !== photo.year) fail();
    }
    if (seen.has(photo.sha256)) continue;
    seen.add(photo.sha256);
    const group = groups.get(photo.year) ?? [];
    group.push(photo);
    groups.set(photo.year, group);
  }
  return [...groups].sort(([a], [b]) => b - a).map(([year, photos]) => ({ year, photos }));
}
