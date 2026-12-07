# Store menu photographs

Use the personal `add-menu-photo` skill when the owner supplies genuine store-menu photographs for an existing brand menu. The shared component appears after all drink tables, only for brands with photographs in `src/data/menu-photos.json`.

## Data and storage

The manifest maps canonical brand slugs to arrays of photographs. Each photograph has:

| Field | Meaning |
| --- | --- |
| `id` | Stable source-image identifier, normally the first 16 source SHA-256 characters |
| `year` | Actual year photographed, as a number |
| `takenOn` | Optional verified capture date in `YYYY-MM-DD` format; must agree with `year` |
| `outlet` | Optional verified outlet display name |
| `url`, `previewUrl` | Full and preview WebP URLs on `https://images.bbtea.sg` |
| `width`, `height` | Full image dimensions |
| `previewWidth`, `previewHeight` | Preview dimensions |
| `alt` | Factual description of the actual photograph |
| `sha256` | SHA-256 of the unmodified source bytes, used to prevent duplicates |
| `fullSha256`, `previewSha256` | Checksums of the encoded WebP files |

- R2 bucket: `bbtea-media-production`; object keys: `menus/{brand-slug}/{year}/{filename}.webp`.
- Converted recovery files: `assets/menu-photos/{brand-slug}/{year}/`.
- Private original recovery files: `.menu-photo-originals/{brand-slug}/`, excluded from git. Keep these original bytes unmodified; upload only the WebP derivatives without EXIF/GPS data.
- Filenames identify the brand, verified outlet if known, menu subject, actual capture date/year and source hash. Retain existing distinct photographs when adding more.
- The skill's `scripts/prepare_photo.py` creates full-resolution WebP files at quality 95, previews bounded by 1600px at quality 90, a private original recovery copy and a manifest fragment. It corrects orientation and does not upscale. Visually inspect text readability before uploading; adjust encoding if needed and update checksums.

## Rendering

`src/lib/menuPhotos.ts` validates the metadata, removes duplicate source images and groups photographs by actual capture year, newest first. It preserves image order within each year. `src/components/MenuPhotos.astro` renders each year under H2 `{Brand} Menu Photos {Year}` with optional outlet/date captions and full-size links. The H1/H2/H3 drink hierarchy remains above it.

A single photograph displays on its own. Multiple photographs in the same year use a carousel with scroll snapping, touch/trackpad scrolling, previous/next buttons, a position indicator and arrow/Home/End controls when the track is focused. There is no autoplay. Controls appear only when JavaScript is available; scrolling and full-size links still work without it. Reduced-motion preferences disable smooth button scrolling.

Do not invent capture dates or advance heading years automatically. An upload date is not a capture date. Ask for the actual year when it cannot be established; an exact date/outlet can remain absent. Photographs from different years stay in their separate year sections even if provided together. Photo uploads do not authorize changing table prices or nutrition.

Run the project's tests, build and link audit. Check single/multiple photos, buttons and disabled endpoints, keyboard navigation, swipe/scroll, year grouping, duplicate handling, full-size links, readable menu text, descriptive alt text and desktop/mobile overflow. Complete the required Humanizer review before publishing. Verify the actual live page and both R2 image variants after deployment.
