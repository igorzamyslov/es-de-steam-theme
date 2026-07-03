# Handheld-first design improvements — plan

Date: 2026-07-01

A UX-first improvement plan for the **Steam UI** theme, re-centered on its primary
audience: **6–7″ handhelds at 720p/800p/1080p** (Steam Deck 1280×800 16:10, ROG Ally /
Legion Go 1920×1080 16:9, budget 720p 16:9 devices), held at ~30–40 cm. Desktop and TV
remain supported, but where a trade-off exists, the handheld wins.

This plan is grounded in a full read of the theme sources (`theme.xml`,
`capabilities.xml`, all of `_inc/`), the current screenshots, and the two prior review
cycles (`2026-06-29-handheld-review-response-design.md`,
`2026-06-29-system-view-color-logo-rail-design.md`).

---

## 1. Handheld-first design principles

Everything below derives from these five:

1. **Legibility at arm's length.** A 7″ screen at 35 cm subtends roughly a third of the
   visual angle of a 27″ monitor at 60 cm. Text sized "fine on desktop" is squint
   territory on a Deck. Floor for *body* text: ~2 mm em height (~0.022 screen height on
   16:10); labels the user must read to act (tabs, metadata) should sit above it, not at it.
2. **Focus must be visible from a glance, not a stare.** On small screens the focused
   item competes with dense neighbors; scale + brightness + frame must be redundant cues.
3. **Every square millimetre earns its place.** Duplicated information and decorative
   dead space cost proportionally more on 6″ than on 27″.
4. **Controller-only, glanceable, interruptible.** No hover states exist; the help
   footer and the top nav are the user's map. They must be readable without leaning in.
5. **Battery and thermals are UX.** Autoplaying video and heavyweight full-screen
   rasters cost real playtime on budget devices.

### Grounding numbers (current *Medium* scale — the ES-DE default)

| Metric | Value (theme) | Steam Deck 7″ 1280×800 | 6″ 720p 16:9 |
| --- | --- | --- | --- |
| Body/meta text `fsMeta` | 0.0185 h | ≈ 15 px ≈ 1.7 mm em | ≈ 13 px ≈ 1.4 mm em |
| Nav tabs / grid fallback `fsTab` | 0.018 h | ≈ 14 px | ≈ 13 px |
| Grid capsule | 0.10 w × 0.240 h (16:10) | ≈ 15 × 23 mm | ≈ 12 × 18 mm (0.09 w) |
| Grid focus zoom `itemScale` | 1.01 | ~0.15 mm growth — imperceptible | imperceptible |

The README already admits this: *"the default Medium font size is the densest grid…
set font size to Large or X-Large"* on small screens. A handheld-first theme cannot ship
its worst reading experience as the default — ES-DE defaults to **Medium**, so the very
device class the theme targets gets the desktop-dense layout on first run.

---

## 2. What already works (keep, don't churn)

- **The dark Steam navy palette + per-system accent** — battery-friendly on OLED,
  authentic, and the accent wiring (metadata → underline/tint/rail) is solid.
- **The side-panel gamelist structure** (grid/list left, detail right) — a good ES-DE
  answer to "no per-game detail page exists" (see constraints §3).
- **Persistent section strip + colour-capsule rail** — the Steam spine reads well.
- **Screenshot-first detail media with cover-crop** — the marquee-crop lesson is learned
  and documented; don't relitigate.
- **The `scale.xml` variable-table architecture** — per-fontSize × per-aspect
  precomputed tables are exactly how ES-DE theming has to work; the plan below retunes
  values, not the architecture.
- **Empty-state work from the last review** (art fallback chain, `hideIfZero` stars,
  first-step collections setup) — done, verified, keep.

---

## 3. ES-DE engine constraints that bound this plan

Every proposal below was checked against these. Numbers reference the constraint.

- **C1 — Four user axes only.** Variant, colorScheme, fontSize, aspectRatio. No free
  settings. This theme already spends colorScheme on media behaviour; fontSize is the
  only density/typography knob the user has.
- **C2 — Variables are global, declaration-ordered, text-substitution only.** No
  arithmetic, no conditionals. Every size must be a hand-computed literal per
  fontSize × aspectRatio cell (hence the `scale.xml` tables).
- **C3 — No conditional visibility.** Elements can't hide when metadata is empty
  (documented limitation on the detail key labels) and can't vary by game count.
- **C4 — No text measurement / auto-fit.** Underline widths are hand-tuned per label
  (`unw*` vars); any font-size change must recompute them.
- **C5 — One primary (navigable) element per view.** Grid *or* textlist, never both;
  no secondary focusable panes.
- **C6 — No per-game detail page.** The gamelist is the only game view; "click through
  to a game page" (real Steam) does not exist. Detail must coexist with the browser.
- **C7 — Carousel styling limits.** No `selectorImage`/focus frame, no per-item plates,
  no safe per-item colour variables (tint glitch — documented in `system_rail.xml`).
  Focus = scale + dimming only.
- **C8 — Grid mechanics.** Uniform cells; `fractionalRows=false` snaps rows to
  `itemY × itemScale`, so any `itemScale` change requires re-trimming `itemY`; automatic
  game-name text fallback for art-less tiles (uses `fontSize`/`fontPath` of the grid).
- **C9 — `cornerRadius` is screen-width-relative** — same pixel radius on every element.
- **C10 — No blur/shadow/gradient primitives; SVG via lunasvg (no `<filter>`).** All
  soft shadows/scrims/gradients must be baked into SVG/PNG assets (they are).
- **C11 — `helpsystem` / `systemstatus` are singletons** with a fixed styling surface;
  `systemstatus` ignores `zIndex`.
- **C12 — Transitions are preset types per pair** (instant/slide/fade) — no custom
  motion, no per-element animation beyond video `delay`/`fadeInTime`.
- **C13 — Theme text literals are not localizable** ("LIBRARY", "Genre", "Play" are
  hardcoded English; only capability labels carry `<label language>`).
- **C14 — No touch semantics.** Controller-only; nothing needs a tap target, but
  everything needs a *focus* answer.
- **C15 — Renderer perf.** Full-screen SVGs are rasterized once and cached (fine), but
  video decode is continuous — the main runtime battery lever a theme controls.

---

## 4. Improvements

Priority = user impact on the target devices. Each item: problem → proposal →
implementation sketch → constraints touched.

### P0 — Legibility and focus (every user, every minute)

#### P0.1 Re-anchor the fontSize axis to handheld distances *(the big one)*

- **Problem.** ES-DE defaults to Medium; Medium is tuned as the *densest desktop*
  scale (13–15 px body text, 12–15 mm capsules on the target devices — see §1 table).
  The theme's own README tells handheld users to escape the default. That is
  backwards for a handheld-first theme.
- **Proposal.** Shift the whole axis one notch toward the reader:
  - **Medium** (default) ≈ today's Large metrics: body/meta ≥ 0.025 h, tabs ≥ 0.025 h,
    wider detail panel, 5 columns on 16:9 / ~4–5 on 16:10.
  - **Large** = midway between today's Large and X-Large.
  - **X-Large** = today's X-Large (couch/TV) — unchanged.
  - Nothing keeps today's ultra-dense Medium; that layout only made sense at desk
    distances, and desktop users still get *more* content per screen than the Deck by
    resolution alone. (Decision fork A, §6.)
- **Implementation.** Rewrite the three `fontSize` blocks in `_inc/scale.xml`
  (type ramp, `gridItemY`, `gridSize`, panel `p*`/`pw*` columns) and recompute every
  per-aspect `gridItemX` with the existing `itemX = itemY · (2/3) / (W:H)` formula;
  recompute `unw*` underline widths (C4). Verify row snapping against `itemScale` (C8).
- **Touches.** C1, C2, C4, C8.

#### P0.2 Make grid focus unmistakable

- **Problem.** `itemScale` 1.01 is invisible at 7″ (≈0.15 mm growth); focus is carried
  almost entirely by the 1-hairline `selector-frame.svg`, whose stroke can rasterize to
  ~1 px at 720p. The dimming delta (0.76/0.7 saturation) helps but is a *background*
  cue, not a *foreground* one.
- **Proposal.** Redundant cues: raise `itemScale` to ~1.05, re-trim `gridItemY` so row
  counts still snap (C8); rebuild `selector-frame.svg` with a stroke that holds ≥2 px
  at 720p and a subtle baked outer glow (C10). Keep the frame neutral white — matches
  Steam and the prior decision; do not tint per-system.
- **Touches.** C8, C10.

#### P0.3 Stop metadata overflow and mid-line clipping in the detail panel

- **Problem** (visible in `screenshots/02`): long scraped genres
  ("Hunting-Casual Game-Hunting and Fishing") overrun their column; the description
  container can sit mid-scroll so text is cut at a half-line under the "Description"
  label. Feels broken, costs trust.
- **Proposal.** Give every metadata *value* (`detailGenre`, `detailDeveloper`,
  `detailPlayers`) the same single-line horizontal-container marquee treatment the
  title already uses — constant height, scrolls on focus dwell, never overflows (the
  established idiom under C4: no ellipsis primitive exists). Re-tune `detailDesc`
  height per fontSize so the box is a whole number of lines at each scale (C2 —
  precomputed per cell).
- **Touches.** C2, C4.

#### P0.4 Nav strip and help footer readable at a glance

- **Problem.** Tabs render at `fsTab` (~13–14 px on target devices) — the primary map
  of the UI at the smallest size in the theme. The help footer is similar.
- **Proposal.** Largely falls out of P0.1, but **split the shared variable first**:
  `fsTab` currently drives *both* the nav tabs *and* the grid's art-less-tile fallback
  text (C8). Introduce `fsNav` for the strip so the two can be tuned independently, then
  size `fsNav` ≥ 0.022 at Medium and recompute `unw*` (C4). Keep `fsLabel` (help
  footer) ≥ 0.024 at Medium.
- **Touches.** C2, C4, C8, C11.

### P1 — Layout economy and information hierarchy

#### P1.1 Collections hero: kill the duplication

- **Problem** (visible in `screenshots/01`): on Library/Favorites/Recent the right half
  shows a giant white wordmark ("Recent") while the info card 10 cm away repeats the
  identical word as its title — twice the ink, zero added information, on the screen
  class that can least afford it. (Platforms are fine: a brand logo *is* information.)
- **Proposal.** For the three auto-collections only: drop the hero label
  (`heroLabelOpacity` → 0 in their `section-state`/accent includes — the plumbing
  already exists) and let the info card carry identity; spend the freed width on a
  wider card/description column so the card stops feeling like a sticky note on an
  empty desk. Platforms keep the current logo treatment.
- **Implementation.** Per-collection variable overrides in the existing
  `section-accent`/`section-state` include chain (declaration-order safe, C2); widen
  `infoPanel`/text `size` via new collection-scoped variables with `_default` fallbacks.
- **Touches.** C2, C3 (can't conditionally hide — but per-system includes *are* the
  sanctioned conditional).

#### P1.2 Tighten system-view vertical rhythm on 16:9/16:10

- **Problem.** At Medium the card block starts at y 0.315 with the top bar ending at
  0.056 — a quarter of the screen is empty navy before content starts; meanwhile the
  description gets ~3 lines. Dead space is a desktop luxury (principle 3).
- **Proposal.** Raise the card block (`heroCardY` ≈ 0.24–0.27 at Medium), grow
  `heroDescH` by the reclaimed space, nudge `railLabel`/rail up only if needed. Pure
  `scale.xml` retune; do per fontSize (C2).
- **Touches.** C2.

#### P1.3 Detail panel: fewer, bigger rows

- **Problem.** Six stacked blocks (stars, 4 key-value rows, description-with-label,
  Play) at 13–15 px each. On handheld the panel reads as a data sheet, not a Steam page.
- **Proposal.**
  - Drop the "Description" key label — the paragraph is self-evident; +1 row of space.
    (Values can't be concatenated into one row — one `<metadata>` per element, C3/C2 —
    so keep the four key-value rows but at the P0.1 sizes.)
  - Enlarge the Play affordance (height 0.058 → ~0.07 at Medium) — it is the visual
    anchor of the panel even though A launches from anywhere (C14).
- **Touches.** C2, C3.

#### P1.4 Contextual rail label

- **Problem.** The shelf label is a hardcoded "ALL SYSTEMS" everywhere — slightly wrong
  on the collections tabs and a wasted orientation aid.
- **Proposal.** Set a `${railLabel}` variable in `section-state/_default.xml`
  ("ALL SYSTEMS") and override per collection ("YOUR LIBRARY", "FAVORITES", "RECENT" —
  or simply keep one honest label; bikeshed at implementation). Free via the existing
  include chain (C2); English-only literals regardless (C13).
- **Touches.** C2, C13.

### P2 — Polish, performance, resilience

#### P2.1 720p raster audit of hairline assets

- **Problem.** `tab-underline.svg` (0.005 h ≈ 3.6 px at 720p — fine), the selector
  frame stroke, and `capsule-shadow-soft.svg` were tuned on a 1440p desktop; at 720p
  thin strokes and soft gradients can alias or vanish (C10 — no runtime AA control).
- **Proposal.** Screenshot pass at 1280×720, 1280×800, 1920×1080
  (`es-de --resolution W H`), thicken/re-bake any asset that drops below 2 px effective.
- **Touches.** C10, C15.

#### P2.2 Battery posture for video

- **Problem.** Default scheme autoplays video 2.5 s after every selection rest —
  continuous decode while browsing (C15). Great on Deck docked; costly on a budget
  720p device.
- **Proposal.** Keep video default (it sells the theme) but raise `mediaDelay` to
  ~4 s at Medium so casual scrolling never triggers decode, and add a README line
  positioning **Screenshot (no video)** as the battery-saver scheme. (Decision fork C.)
- **Touches.** C1, C15.

#### P2.3 Corner-radius decision (visual modernization)

- **Problem/opportunity.** The theme is fully rectangular (`rad* = 0`, "Big Picture is
  rectangular"). Current Steam Deck UI actually rounds capsules/buttons subtly (~4–6 px
  at 800p). Tokens already exist, so this is a one-line-per-token experiment.
- **Proposal.** Try `radTile`/`radButton` ≈ 0.004 w (C9 — width-relative, uniform px)
  on a screenshot pass; adopt or revert by eye. (Decision fork B.)
- **Touches.** C9.

#### P2.4 Sunlight-contrast micro-pass

- **Problem.** `cText2` (aab4c0) on the panel navy is ~6:1 — fine indoors, marginal
  outdoors on glossy handheld glass; `cMuted` was already lifted once for this reason.
- **Proposal.** Measure the real contrast of `cText2`/`cMuted` against the *actual*
  panel/hero raster values; lift to ≥7:1 / ≥4.5:1 respectively if short. Two hex edits
  in `colors.xml`.
- **Touches.** — (pure palette).

### Future / explicitly deferred

- **Full-width "immersive" grid variant** — real Steam Deck browsing is a full-bleed
  grid; the side panel costs ~33% of width (C6 is why the panel exists at all). A
  variant with a full-width grid + one-line bottom info strip is the largest possible
  handheld win *and* a doubling of the variant matrix (4 → 6) with new `scale.xml`
  columns for every cell. Worth a dedicated spec after P0/P1 land.
- **1:1 and portrait layouts** — still out (different layout problem; honest in README).
- **Localization of theme literals** — blocked by the engine (C13).

---

## 5. Verification

- **Automated (in-repo):** `pre-commit run --all-files` (xmllint, asset-ref checker,
  markdownlint); `scripts/check-asset-refs.py` after any asset rename.
- **Manual matrix (real ES-DE, one pass per priority tier):**
  - Devices/windows: 1280×800 (Deck), 1280×720 and 1920×1080 (16:9), one 3:2 window.
  - Per window: system view (platform + collection), grid gamelist (scraped +
    unscraped game), list gamelist, all three font sizes.
  - Checks: no text below ~2 mm-equivalent on 7″; focused tile identifiable in a
    <1 s glance from 50 cm; no metadata overflow with a deliberately long genre; row
    counts snap (no clipped bottom row); underlines centered under labels; description
    box ends on a whole line.

## 6. Decision forks for the owner

| Fork | Options | Recommendation |
| --- | --- | --- |
| **A. fontSize re-map (P0.1)** | (1) Shift axis, Medium = comfortable handheld *(breaking for dense-desktop users)* · (2) keep Medium dense, steer handhelds via README | **(1)** — the default must serve the primary audience; the README workaround inverts that |
| **B. Corner radius (P2.3)** | Stay rectangular · subtle 4–6 px rounding | Try rounding on a screenshot pass; decide by eye |
| **C. Video delay (P2.2)** | Keep 2.5 s · raise to ~4 s | Raise — browsing stays video-free, dwelling still rewards |
| **D. Immersive grid variant** | Spec now · after P0/P1 | After P0/P1 — biggest win, biggest matrix cost |

## 7. Suggested sequencing

1. **P0.1 + P0.4 together** (one `scale.xml` rewrite — the axis re-map forces the
   underline/`fsNav` recompute anyway), then P0.2, P0.3.
2. Screenshot matrix pass (§5) — this also settles forks B and C cheaply.
3. P1.1 → P1.2 → P1.3 → P1.4 (each independently shippable).
4. P2 items opportunistically; refresh README screenshots once P0/P1 land.

---

## 8. Implementation notes (2026-07-01 — everything addressed)

All items were implemented in one pass. Where reality diverged from the plan text, the
divergence and its reason are recorded here.

- **P0.1 / P0.4 — done, with a physics correction.** `scale.xml` fully rewritten:
  Medium = old Large typography + 3-row grid; Large = 2-row grid (old X-Large geometry)
  with midway typography; X-Large = 2-row grid with the old couch typography. `fsNav`
  split from `fsTab`; `unw*` recomputed per size (ratios `unw/fsNav` are constant across
  the old table, so midway values are exact).
  **Correction:** the plan's "bigger capsules at Medium via fewer columns" conflated
  columns with size — under C8 the tile size is fixed by *row count* (itemY), not by
  column count; a 3-row side-panel grid caps tiles at ~15 mm width on a Deck no matter
  the columns. The ≥20 mm capsule target is therefore delivered by **Large** (2 rows,
  ~21.6 mm on Deck), while Medium keeps 3-row browsing density with the typography fix.
  The focused Medium tile (itemScale 1.05) renders at the old unfocused size, so
  effective focused-tile legibility is unchanged while everything else got bigger type.
- **P0.2 — done.** `itemScale` 1.01 → 1.05 with all `gridItemY`/`gridItemX` pre-divided
  by 1.05 (row snap preserved: 3×0.228×1.05+0.036 = 0.754 ≤ 0.755;
  2×0.345×1.05+0.020 = 0.7445 ≤ 0.745). `selector-frame.svg` rebuilt: 3.4-unit white
  core (≥2 px at 720p) plus two wider low-opacity strokes as a baked glow (C10).
- **P0.3 — done.** `detailGenre`/`detailDeveloper`/`detailPlayers` are single-line
  horizontal-container marquees in both panels; `pDescH`/`pwDescH` added per fontSize so
  the description box is always a whole number of `fsMeta×1.35` lines.
- **P1.1 — done.** The three auto-collections hide the hero wordmark
  (`heroLabelOpacity` 0 in `spec-overrides/auto-*.xml`) and widen the info card via new
  `heroCardW`/`heroTextW` variables (defaults 0.47/0.44 in `spec-overrides/_default.xml`,
  collections 0.66/0.60). Platforms unchanged. Custom collections keep the white-logo
  path (they have real logo assets, no duplication).
- **P1.2 — done** inside the `scale.xml` rewrite: `heroCardY` 0.26/0.27/0.28 per size
  (was 0.305–0.315), card bottom pinned at 0.69, `heroDescH` grew by the reclaimed space
  (e.g. Medium 0.125 → 0.165), `heroLogoY` re-centered.
- **P1.3 — done.** "Description" key label removed from both panels (description starts
  at the freed row); Play button 0.058 → 0.07 high with re-centered icon/label. The
  four key–value rows stay (one `<metadata>` per element — C3 — rules out merging).
- **P1.4 — resolved as "keep the fixed label", documented in `system_rail.xml`.**
  Contextual labels were rejected on the merits, not deferred: the rail's *content*
  never changes (it always lists every system + collection), so a per-tab label would
  mislabel the shelf it sits on. Adding an overridable variable with no overrides would
  be dead plumbing (the same reason `cAccent` was once removed).
- **P2.1 — partially verifiable here; done to the extent possible.** The one asset that
  demonstrably fell under 2 px at 720p (selector frame) is rebuilt; `tab-underline`
  (≈3.6 px at 720p) and the shadow gradients were checked arithmetically and left alone.
  The on-device screenshot pass remains on the user (see §5).
- **P2.2 — done.** `mediaDelay` 2.5 → 4.0 on the default scheme; README now positions
  **Screenshot (no video)** as the battery-saver scheme.
- **P2.3 — resolved as a split decision.** Detail media rounds via the engine
  (`rad` 0 → 0.004; nothing overlays it). Play-button rounding is **baked into the SVG**
  (`rx`/`ry`) because an engine crop would round the baked shadow's bounding box, not
  the green face. Grid capsules **stay square**: the selector frame's corner geometry
  scales with tile size while `cornerRadius` is fixed px (C9), so the two cannot match
  across font sizes — a rounded image under a square frame reads as a bug.
- **P2.4 — verified, no change needed.** Computed WCAG contrast: `cText2` aab4c0 on
  `panel.svg` #12161c ≈ 8.7:1 and on `grid-bg` #1c2531 ≈ 7.4:1 (target ≥7:1);
  `cMuted` 8a94a0 ≈ 5.9:1 / 5.0:1 (target ≥4.5:1). Both pass; palette untouched.
- **Forks:** A → option 1 (axis re-mapped). B → split per P2.3 above. C → raised to 4 s.
  D → still deferred (unchanged).
- **README** updated (description line, handheld-first default note, battery-saver
  scheme, new font-size semantics) and the screenshots section marked as predating the
  retune — **re-capturing the four screenshots on a real install is the main follow-up**,
  together with the §5 manual matrix (no ES-DE renderer exists in this workspace).

---

## 9. Big Picture reference pass (2026-07-01, owner screenshots)

The owner supplied three real Steam Big Picture screenshots (home, library grid, game
page) with the brief: *capture the Big Picture feel without impairing handheld UX* —
and confirmed the rectangular look is deliberate ("this is where non-rounded angles
came from"). Element-by-element comparison drove these changes:

- **Active tab = stadium pill, tab group centered** (visible on all three screenshots;
  the old "tabs are LEFT-aligned (Steam Big Picture)" code comment was wrong about the
  reference). `tab-underline.svg` replaced by `tab-pill.svg` — a white stadium at 32%
  baked alpha whose element `<color>` multiplies in the existing per-tab section-state
  accent, so the earlier per-system-accent decision survives inside the BP pill form.
  New per-size geometry in `scale.xml` (`tabX1-4`, `tabW*`, `pillH`) with wider tracking
  at bigger fonts so labels and pills never collide (checked arithmetically per size;
  the old fixed centers already had LIBRARY/FAVORITES nearly touching at X-Large).
- **L1/R1 hints bracket the tab row** (BP library does the same) — muted `L1`/`R1`
  texts at per-size `l1X`/`r1X`. On handheld this doubles as discoverability for
  ES-DE's shoulder-button quick-system-select, which is exactly how the strip is
  traversed.
- **Help hints bottom-RIGHT, uppercase** (BP: `OPTIONS · A SELECT · B BACK` right-
  aligned; only the STEAM/MENU chip lives on the left). `helpsystem` moved to
  x 0.97 / origin 1, `letterCase` capitalize → uppercase.
- **Battery/wifi LEFT of the clock** (BP status order): `clockX` replaced by per-size
  `statusX`; the clock is pinned at x 0.978.
- **Metadata key labels uppercase** in both detail panels (BP's "LAST PLAYED / PLAY
  TIME" caps-muted key style) — pure `letterCase` addition.
- **Media rounding reverted** (`rad` 0.004 → 0): BP banners/capsules are square; the
  P2.3 experiment is resolved the other way by the owner's reference. Rounding remains
  only where BP itself rounds — the Play button (baked `rx`, clearly visible in the
  game-page screenshot) and the tab pills.
- **Validated by the reference, no change needed:** the white focus frame + baked glow
  (the BP library shows exactly white-frame-plus-glow on the focused tile), square grid
  capsules, the dark navy palette, and the green Play button.
- **Considered and skipped:** the home view's wide featured banner for the focused
  shelf item (carousel items are uniform in ES-DE — C7); playtime/last-played stats on
  the game page (ES-DE tracks play *count*, not hours; a fifth metadata row would cost
  a description line on handheld); the Play dropdown split-button (decorative, no
  action to attach).

---

## 10. Post-1.2.0 round (2026-07-02)

Shipped after the 1.2.0 release, on the owner's "think of additional improvements and
implement them" brief:

- **`fsKey` — dedicated small size for the uppercase metadata keys.** Measured against
  the real Inter SemiBold advance widths (fontTools: "DEVELOPER" = 5.897 em), the
  §9 uppercase keys at full `fsMeta` *overflow* their column on 16:10/4:3/5:4
  (e.g. 0.092 screen-width on a Deck vs the 0.085 column). Fix: keys render at
  `fsKey` (0.0195/0.021/0.022 per size — also closer to BP's small caps-labels) and
  the key columns widened (`pKeyW` 0.095/0.105/0.115; wide panel 0.11, values at
  0.625). Verified arithmetically against every supported aspect ratio incl. 5:4.
- **Immersive grid variants (fork D, delivered).** `gamelist_grid_immersive.xml`: the
  real BP library — a full-width wall of capsules (region `gridSizeFull`,
  0.035–0.965), no detail panel; same tiles/rows/focus treatment as the side-panel
  grid, so ~9 columns on 16:9 Medium / 8 on a Deck. Variant matrix 4 → 6
  (`heroNeonImmersive`, `heroArtImmersive`); README updated. Cheaper than feared: tile
  geometry is row-count-driven, so the whole variant is one region-width variable plus
  a file that omits `detail.xml`.
- **`scripts/check-theme-vars.py` + pre-commit/CI hook.** Automates the "every
  `${var}` resolves to a `<variables>` definition" cross-check that previously ran by
  hand — undefined variables fail silently in ES-DE, and the §8/§9 refactors renamed a
  dozen of them. Checks existence (not declaration order; that depends on the
  per-system include chain).
