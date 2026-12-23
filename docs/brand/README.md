# Brand

The kit logo: a kitten peeks out from behind three tiles. kit means a set of tools, and a kitten. The logo follows the
microconsortium design system, version 2.4: tiles on a grid, square corners and a 45° cut.

The name is always lowercase, "kit", like microconsortium, in text, in titles and at the start of a sentence. With the
organization, it is "kit by microconsortium": the titles of these files, their alt text and their metadata carry it.

## Files

| File | Use |
| --- | --- |
| `svg/kit-logo.svg`, `svg/kit-logo-dark.svg` | The logo: the mark with the wordmark, on light and on dark grounds |
| `svg/kit-logo-mono.svg`, `svg/kit-mark-mono.svg` | One color: they take `currentColor`, and the eyes are cut out |
| `svg/kit-mark.svg`, `svg/kit-mark-dark.svg` | The mark alone |
| `svg/kit-mark-square*.svg` | The mark on two tiles, for a square under 48 px |
| `svg/kit-glass.svg`, `svg/kit-glass-dark.svg` | The kitten behind layered glass tiles, from 48 px, on light and on dark grounds |
| `svg/kit-glass-avatar.svg` | The same on an `ink` plate: the source of the avatar and the app icons |
| `svg/kit-mark-20.svg`, `-24`, `-32` and their `-dark` | The mark redrawn on whole pixels for 20, 24 and 32 px |
| `svg/kit-favicon.svg`, `favicon.ico` | The favicon on a 16 px grid; the SVG turns light in a dark browser theme |
| `svg/kit-mark-animated.svg` and its `-dark` | The reveal; it stands still under `prefers-reduced-motion` |
| `svg/kit-readme-banner.svg` | The README banner: a dark ground of its own, for light and dark themes, with the glass scene and the member band |
| `svg/kit-construction.svg` | The grid of the mark |
| `png/apple-touch-icon.png` | iOS home screen, 180 px |
| `png/icon-192.png`, `png/icon-512.png`, `png/icon-maskable-512.png` | Web app icons, the glass kitten on a plate |
| `png/gitlab-avatar-192.png` | The project avatar on GitLab, the glass kitten |
| `png/social-1280x640.png`, `png/og-1200x630.png` | Social and Open Graph cards, with the glass scene |
| `png/kit-logo*.png`, `png/kit-mark*-512.png` | For places that take no SVG |

## Rules

- **Grid**: the tile is 20 units, the gap 0.2 of a tile. The last tile has a 45° cut of 0.3 of a tile, the only one
  in the mark. The head is two tiles and a gap wide and 1.4 tiles tall; 45° cuts make its ears.
- **Colors**: the tokens `ink` `#161513`, `lime` `#beec6b`, `teal` `#3dc2b3` and `cobalt` `#2f5bff`. The tiles are
  three of the five equal members of the system; `ochre` and `berry` stay out of the mark. On a dark ground the kitten
  takes the light `ink` of the dark theme, `#f8f6f4`, with eyes in the color of the ground. No gradient inside the mark.
- **Wordmark**: `kit` in Onest 650, as outlines, with a tracking of −3 %. The pair `ki` has 16 more units, and the
  dot of the `i` is a square tile. Onest is under the SIL Open Font License 1.1.
- **Logo**: the mark is 1.2 times the font size, and the gap is 0.4 of the mark. A header never shows the wordmark
  without the mark.
- **Space**: keep one tile clear around the mark. The mark takes at most a fifth of the frame height.
- **Small sizes**: from 20 to 32 px, use the pixel marks; 16 px is for the favicon alone. Avatars and app icons take
  the glass kitten from 48 px, and the flat square mark on an `ink` plate below.
- **Glass**: only the tiles are glass, and the kitten behind them stays matte. The cast scene, `KitScene` of the design
  system, is for covers from 320 px wide, one per cover and with no text over it. Glass never replaces the logo.
- **Grounds**: in color the mark reads on white and on `bg`, since lime holds by hue. In grayscale and in print, use
  the one-color mark.
- **Motion**: the tiles grow from left to right in 600 ms, the `duration-reveal` of the system, then the kitten peeks
  out and blinks once. The curve is `ease-out`, with no overshoot: the reveal is the one staged motion of a page.
- **Banner and cards**: a flat dark ground, no texture, with the cast scene on the right. The member band, five
  members in hard steps from left to right, runs under the command or along the foot; never a smooth gradient.
- **Titles of the cards**: Geologica 600 with sharp terminals, `SHRP` 100; the facts above them in Onest, no capitals.
- **Never**: outline, shadow, rotate or stretch the mark, or give a tile a color outside the palette.
