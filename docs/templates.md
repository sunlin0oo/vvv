# Templates

VVV ships nine editable wedding templates and one reusable effect in Git (`kits/remotion/`), plus local-only categorized templates whose assets remain outside Git under `.work/templates/<category>/<template-id>/`. This page is the single unified catalog of both Git-published templates and local-only template records. For Git-published kit templates, list them with `vvv.py templates --kit kits/remotion`, see inputs with `vvv.py describe --kit kits/remotion --template ID`, and choose the template and format at `init`. Each published preview is the complete film, at 960 × 540 (Album 9:16: 540 × 960; Starter: 1280 × 720), and passes `vvv check` for audio, still stretches and beat alignment; that does not certify every frame.

| Template | Category | Git Status / Storage | What it makes | Formats | Published preview / Notes |
|---|---|---|---|---|---|
| Doodle · 我们结婚啦 | Wedding (婚礼) | `In Git` (`kits/remotion/`) | Marker doodles on white paper, photo pages gliding across it | 16:9 | 1.5–24.5 s opening: heart, record card, avatars, first photo pair |
| Album · 现代留白·圆角画册 | Wedding (婚礼) | `In Git` (`kits/remotion/`) | The couple's story in rounded-card spreads, then a beat-cut gallery | 16:9, 9:16 | 3–26.73 s (16:9); 26–48.6 s of the 49.8 s short, ending on the closing card (9:16) |
| DV Story · 我们的故事 | Wedding (婚礼) | `In Git` (`kits/remotion/`) | Typed welcome, camcorder childhood, PLAY love story, 35 mm wedding strip | 16:9 | 70–90 s typed lines to the first photo pages |
| Comedy · 喜剧开场 | Wedding (婚礼) | `In Git` (`kits/remotion/`) | Host-voice gags, house rules, the 99% love bar, red-and-gold gallery, applause countdown | 16:9 | 62.6–76.9 s complete groom gag |
| Starter · 节拍相册 | Wedding (婚礼) | `In Git` (`kits/remotion/`) | A short beat-cut photo reel for a fast first render | 16:9, 9:16 | Full 34.9 s reel (16:9) |
| Bloom · 爱人如养花 | Wedding (婚礼) | `In Git` (`kits/remotion/`) | Warm handwritten life story on black: hometowns, parents tribute, growing up, dating, 4 seasons, license and wedding thanks | 16:9 | Example fixture (render via `VVV-Bloom`; full 214-beat 2 min 35 s film) |
| Editorial · 简约留白 · 杂志婚礼 MV | Wedding (婚礼) | `In Git` (`kits/remotion/`) | Clean magazine spreads on white paper: handwritten cover, round-portrait invitation, poems, heart reveal, growing columns | 16:9 | 4.2–26 s cover, invitation, poem and first spreads |
| Cinema · 黑幕影院 · 婚礼开场 | Wedding (婚礼) | `In Git` (`kits/remotion/`) | A venue-screen opener on black: typed welcome over a dusk sky, childhood portraits with birthdays, a day counter, dating photos panel by panel, a line drawing of the couple | 16:9 | 28–52 s date line opening into the first photo, the counter, the first panels |
| Memoir · 手写胶片故事 · 婚礼开场 | Wedding (婚礼) | `In Git` (`kits/remotion/`) | The couple's life story in a pen hand on black: stickers of hometowns and childhood faces, a scrolling 35 mm strip, chats, chapters, the licence in a viewfinder, a letter | 16:9 | 13.6–40 s couple sticker, hometown and childhood stickers, the film strip |
| `papercut-frame` | Effect (通用特效) | `In Git` (`kits/remotion/src/effects/papercut-frame/`) | Red paper-cut page and gold paper-cut corners reusable effect | 16:9 (demo) | `VVV-Effect-PapercutFrame` (see [Effects](#effects)) |
| Birthday · 十岁成长·原片定制生日宴 (`birthday`) | Birthday Banquet (生日宴会) | `Local-only (not in Git)` · `.work/templates/birthday-banquet/birthday/` | Uses 17 matched film shots with the banquet captions and audio (`250.1 s` @ `30 fps`), a customizable top banner, `0:45` name reveal, `1:09–1:11` hero portrait, `2:12–3:45` blossom and starry growth album/letter, optional `0:44` / `3:44` voice patches, and `4:06` closing poster | 16:9 | Record only in Git; code, media, `.vvv` package and renders stay local (see [Local-only templates](#local-only-templates)) |
| Birthday Taiyi · 太乙开场生日宴 (`birthday-taiyi`) | Birthday Banquet (生日宴会) | `Local-only (not in Git)` · `.work/templates/birthday-banquet/birthday-taiyi/` | Host opening, aligned film inserts with banquet captions and audio, red-and-gold blessing cards, starry growth album, and circular closing portrait | 16:9 · 1920 × 1080 · 30 fps · 6,757 frames | Editable `header_title`, `child_name`, opening and dialogue copy, blessings, `growth_captions`, and `finale_ribbon`. Photo slots `showcase` (3), `growth` (6–19), and optional `finale`. Local voice patches follow changed lines. |
| Birthday Comedy · 喜剧生日宴 (`birthday-comedy`) | Birthday Banquet (生日宴会) | `Local-only (not in Git)` · `.work/templates/birthday-banquet/birthday-comedy/` | Comedy banquet opening, eight red-and-gold card sections, honoree reveal, starry blessing and album, and gold-particle finale | 16:9 · 1920 × 1080 · 30 fps · 6,295 frames | Editable opening captions, red-card lines, honoree name and title, `blessing_verse`, and finale name and wish. Photo slots `hero` (1) and `gallery` (5–20, default 10). Optional private font and local voice patches for changed spoken lines. |
| Wedding Call · 婚礼来电 (`doubao-wedding-opener`) | Wedding (婚礼) | `Local-only (not in Git)` · `.work/templates/wedding/doubao-wedding-opener/` | Incoming call, three host segments, adjustable warm-gold bokeh, and a five-second lake title | 16:9 · 1920 × 1080 · 30 fps · 51.5 s default | Editable caller portrait, name and status, host clips and subtitles, spoken couple names, lake media and title, transition and music. |
| Comedy Screen · 喜剧大银幕 (`comedy-screen`) | Wedding (婚礼) | `Local-only (not in Git)` · `.work/templates/wedding/comedy-screen/` | Red-and-gold welcome, guest reminders, comic introductions and a wedding album | 16:9 · 1920 × 1080 · 30 fps · 5,687 frames | Editable couple, date, cards, captions, 18 video paths, a separate soundtrack and 32 photo slots across six groups. |
| Baby Hundred Days · 宝宝百日宴 (`baby-hundred-days`) | Birthday Banquet (生日宴会) | `Local-only (not in Git)` · `.work/templates/birthday-banquet/baby-hundred-days/` | Two-part 100-day banquet film (`v3.0.0`): 14-chapter beat-matched main film (`0–5127` frames) with flanking entrance titles and 6–8 line bio, plus optional Polaroid growth carousel extension, 6 bundled CC-BY 4.0 acoustic BGM tracks, 180-frame finale, and standalone carousel-only 1080p export | 16:9 · 1920 × 1080 · 30 fps · 5,242 f (base) / variable with carousel | Record only in Git; code, packages and renders stay local (see [Local-only templates](#local-only-templates)) |
| Blue Stage Dance · 蓝底舞步 (`blue-stage-dance`) | Dance Motion (动作舞蹈) | `Local-only (not in Git)` · `.work/templates/dance-motion/blue-stage-dance/` | A faceless mannequin performs a short sequence of hops, side steps, kicks, and turns for motion-guided video generation | 16:9 · 960 × 540 · 30 fps · 13.57 s | Editable joint tracks, mannequin styling, and background. Silent MP4 output. |
| Soccer Toast · 金榜开球 (`soccer-toast`) | Graduation (升学宴 / 毕业纪念) | `Local-only (not in Git)` · `.work/templates/graduation/soccer-toast/` | Football opener, comedy inserts, admission reveal, family letter and album | 16:9 · 1920 × 1080 · 30 fps · 7,034 frames | 32 clip slots, 17 image slots, editable name, event and school, fixed captions and three voice cues. |
| Graduation Comedy · 喜剧升学宴 (`graduation-comedy`) | Graduation Banquet (升学宴) | `Local-only (not in Git)` · `.work/templates/graduation-banquet/graduation-comedy/` | Comedy opener with dialogue, red and white title cards, graduation photos and a red-and-gold finale | 16:9 · 1920 × 1080 · 30 fps · 2,430 frames | General edition with 17 video slots and editable cards. Reference HD edition (`hd-v2`) starts directly at the host opener, with editable name, 8 photos and 2 closing lines. |
| Birthday Zootopia · 动物城生日祝贺 (`birthday-zootopia`) | Birthday Banquet (生日宴会) | `Local-only (not in Git)` · `.work/templates/birthday-banquet/birthday-zootopia/` | Authorized Zootopia-themed birthday film cleaned and upscaled to 1080p, with perspective gold-embossed card calligraphy, separated soundtrack + local name/pronoun voice patch, native 1080p 35mm scrolling film strip (6–12 photos, default 8), and editable pop-up cake plaque | 16:9 · 1920 × 1080 · 30 fps · 3,878 frames | Record only in Git; code, base video, demo media and renders stay local (see [Local-only templates](#local-only-templates)) |

All examples use fictional couples and photographs. Replace the fixture inputs with your own licensed media and review the contact sheet before rendering.

## Choose a direction

| Direction | Start from | What to inspect |
|---|---|---|
| Editorial album | Album | Photo order, names and dates, portrait crops, page-turn contrast and the closing card |
| Hand-drawn photo story | Doodle | Paper texture, doodle timing, poem readability and the transitions between photo pages |
| Camcorder memory film | DV Story | Typed messages, viewfinder framing, the PLAY transition, photo-page rhythm |
| Comedy opener | Comedy | Narration timing, gag clarity, clip rights, captions, sound effects and the countdown |
| Clean magazine MV | Editorial | Photo crops in each spread, poem and caption length, handwritten titles, the white sweep between pages |
| Life story before the ceremony | Memoir | Cut-out stickers (transparent PNGs work best), childhood photos on the strip, chapter titles, the letter's length |
| Ceremony opener on the venue screen | Cinema | Birthdays and the day you met, childhood photos, typed lines at screen distance, the counter, the closing thanks |
| Handwritten sticker life story | Bloom | Transparent portrait/landmark cutouts, parents' tribute, 11-shot travel filmstrip, seasonal poem and spotlight wedding finale |
| Fast first reel | Starter | One clear beat per photo, readable names, framing per format and a complete ending |

State who the film is for, which memories matter, the format, the available photos or footage, music rights and the moment that should close the story. Choose the template whose scene structure already matches, then change the source only where the story needs it.

## Doodle

[![Doodle: garden photographs, a hand-drawn flower and a poem on white paper](assets/doodle.jpg)](assets/doodle.mp4)

[Watch the full film](assets/doodle.mp4) · [Inputs](../kits/remotion/examples/doodle-wedding.json) · [Scene source](../kits/remotion/src/templates/doodle/scenes.tsx)

White watercolor paper and black marker doodles: a pink heart blooms behind "We're married!", the couple dances in, a record card rolls past, doodle avatars introduce them, nine pages of photos glide across the paper, and the couple bows to "THANK YOU FOR COMING". The default track *Dance with Me* is download-only (`npm run music`). Composition: `VVV-Doodle`.

## Album

[![Album 16:9: the couple's story in rounded-card spreads](assets/album.jpg)](assets/album.mp4)

[Watch 16:9](assets/album.mp4) · [Watch 9:16](assets/album-vertical.mp4) · [Inputs](../kits/remotion/examples/album-wedding.json) · [Scene source](../kits/remotion/src/templates/album/)

The 16:9 film needs 40 story photos plus its gallery. The 9:16 short uses only the opening, gallery and ending photos; with the demo's twelve gallery shots it runs 49.8 s, and fewer shots make it shorter. Album uses *Skyline* (download-only); run `npm run music` or point `music.src` at your own track and beat map. Composition: `VVV-Album`.

## DV Story

[![DV Story: travel photographs on the PLAY screen](assets/dv-story.jpg)](assets/dv-story.mp4)

[Watch the full film](assets/dv-story.mp4) · [Inputs](../kits/remotion/examples/dv-our-story.json) · [Template notes](../kits/remotion/src/templates/dv-story/README.md)

Typed welcome lines, a camcorder viewfinder, a PLAY screen, sticker cards, photo pages, a 35 mm wedding strip and a typed last line. The default track is *Fifth of February* (download-only). Composition: `VVV-DVStory`.

## Comedy

[![Comedy: the groom name reveal after the wrong-clip gag](assets/comedy.jpg)](assets/comedy.mp4)

[Watch the full film](assets/comedy.mp4) · [Inputs](../kits/remotion/examples/comedy-wedding.json) · [Template notes](../kits/remotion/src/templates/comedy/README.md)

A Chinese comedy opener with host narration, house-rule gags, a wrong-clip record scratch, a bride reveal, the 99% love bar, red-and-gold photos and an applause countdown. Music and effects are download-only (`npm run music`). Composition: `VVV-Comedy`.

## Starter

[![Starter: the couple's names beside the opening photo](assets/starter.jpg)](assets/starter.mp4)

[Watch the reel](assets/starter.mp4) · [Inputs](../kits/remotion/examples/starter-reel.json) · [Template notes](../kits/remotion/src/templates/starter/README.md)

The smallest beat-cut photo reel, cut to the bundled public-domain *Maple Leaf Rag*, so it renders without a music download. Use it for a first render or as a clean base for a custom reel. Composition: `VVV-Starter`.

## Editorial

[![Editorial: the handwritten cover title beside the couple's portrait](assets/editorial.jpg)](assets/editorial.mp4)

[Watch the full film](assets/editorial.mp4) · [Inputs](../kits/remotion/examples/editorial-wedding.json) · [Template notes](../kits/remotion/src/templates/editorial/README.md)

A clean wedding MV in fourteen white magazine spreads, about 85 s: handwritten cover title, two round portraits on an invitation with a drawn ribbon, photos beside poems, a heart that opens onto a full-bleed photo, three columns growing to full height, a 囍 page, a handwritten "浪漫主义者" and a closing vow. Each spread lasts 8 or 16 beats of the measured beat map and leaves under a sweep of soft white discs. Music is download-only (`npm run music`). Composition: `VVV-Editorial`.

## Cinema

[![Cinema: the welcome typed over a dusk sky](assets/cinema.jpg)](assets/cinema.mp4)

[Watch the full film](assets/cinema.mp4) · [Inputs](../kits/remotion/examples/cinema-wedding.json) · [Template notes](../kits/remotion/src/templates/cinema/README.md)

A wedding opening film for the venue screen, on black, about 1 min 55 s: the welcome typed with a block caret over a dusk sky, two rounded childhood portraits with names and birthdays, four childhood photos sliding into a row, the day they met drawn as a line that opens into their first photo, a counter running up to the days together, dating photos filling the screen panel by panel, the wedding, a typed line of the couple's own, and a line drawing of the couple with thanks. Recreated from the structure of a reference film; every page lasts 8, 12 or 16 beats of the measured beat map. Music is download-only (`npm run music`). Composition: `VVV-Cinema`.

## Memoir

[![Memoir: hometown and childhood stickers with the couple's names written beside them](assets/memoir.jpg)](assets/memoir.mp4)

[Watch the full film](assets/memoir.mp4) · [Inputs](../kits/remotion/examples/memoir-wedding.json) · [Template notes](../kits/remotion/src/templates/memoir/README.md)

The couple's life story in a pen hand on black, about 2 min 35 s: a typed welcome, photos in a scanned film frame with two quotes, the couple as a die-cut sticker under confetti, their hometowns and childhood faces as stickers with handwritten names and arrows, a scrolling 35 mm strip of childhood photos, the chats that introduced them, four chapters, the licence in a camera viewfinder, four "what love is" pages, a letter and thanks. Transparent PNGs become die-cut stickers with a white border and a coloured line; ordinary photos become cards with the same outline. Recreated from the structure of a reference film; every page lasts 8, 12, 16 or 32 beats of the measured beat map. Music is download-only (`npm run music`). Composition: `VVV-Memoir`.

## Bloom

[Inputs](../kits/remotion/examples/bloom-wedding.json) · [Template notes](../kits/remotion/src/templates/bloom/README.md)

A playful handwritten wedding opener on pure black (~2 min 35 s, 214 beats): prologue, hometown landmark cutouts with birth years, four organic rounded-frame parent portraits ("爱人如养花"), white-outlined childhood cutouts with animated SVG vinyl and sparkle accents, student portraits, parents tribute, typing transition into the city they met (pink oval landmark frame, youth cutouts, paper plane), dating stickers and pet cutout, day counter, birthday/concert/portrait memories reel, a six-stop 11-shot travel reel, rituals, four-season poem, proposal, Chinese engagement, registry trio, new chapter vows, guest thanks and a spotlight finale. All doodles are rendered as inline React SVGs and *Skyline* is download-only (`npm run music`). Composition: `VVV-Bloom`.

## Local-only templates

Local-only templates live under `.work/templates/<category-slug>/<template-id>/` (ignored by Git via `.work/`) and keep their media, sources, custom voice scripts, `.vvv` packages and renders out of Git while tracking lightweight metadata here. Self-contained local template archives are built into `assets/templates/<template-id>.vvv` (or `assets/templates/<template-id>.zip` for non-Remotion templates) via `scripts/archive-local-template.py` and stay out of Git.

### Birthday (`birthday`)

- **Category**: Birthday Banquet (`生日宴会` / `birthday-banquet`)
- **Git Status**: `Local-only (not in Git)`
- **Local Directory**: `.work/templates/birthday-banquet/birthday/` (`project/`, `birthday-template.vvv`, `kit-extras/`)
- **Format & Duration**: `16:9` (`1920 × 1080`), `30 fps`, `250.1 s` (`7503` frames); composition `VVV-Birthday`
- **Photo Slots**: `heroPortrait` (`single`, 1), `growth` (`array`, default 16, min 6, max 20), `finale` (`single`, 1)
- **Customizable Props & Audio**: `copy.base_video` (optional local base film), `copy.child_name`, `copy.header_event`, `copy.age_text`, blossom/starry/letter text fields, `copy.nezha_hello_suffix`, `copy.poster_title_suffix`, plus optional matching-timbre voiceover synthesis via `scripts/customize_birthday_voice.py` (`copy.voice_intro`, `copy.voice_greeting`).

### Comedy Screen (`comedy-screen`)

- **Category**: Wedding (`婚礼` / `wedding`)
- **Git Status**: `Local-only (not in Git)`
- **Local Directory**: `.work/templates/wedding/comedy-screen/` (`project/`, `delivery/v3/`, shared 720p watermarked preview `.work/template-videos-720p/comedy-screen-720p-wm.mp4`)
- **Format & Duration**: `16:9` (`1920 × 1080`), `30 fps`, `189.57 s` (`5,687` frames); composition `VVV-ComedyScreen`
- **Photo Slots**: `groom` (8), `bride` (9), `turn` (3), `spread` (4), `strip` (6), `closing` (2) — `32` total slots
- **Customizable Props & Modes**: `couple.groom`, `couple.bride`, `couple.groomEn`, `couple.brideEn`, `couple.date`, `couple.tagline`, `props.motionMode` (`"original"` retains all 22 V3 original-motion clips with watermark removal and dynamically replaces the 3 couple-name windows `S02` / `S19` / `S21`; `"editable"` unlocks separated copy plates), plus `copy.clip_01`–`clip_18` inserts, intro/album copy keys, and `music.*`.

### Baby Hundred Days (`baby-hundred-days`)

- **Category**: Birthday Banquet (`生日宴会` / `birthday-banquet`)
- **Git Status**: `Local-only (not in Git)` (`v3.0.0`)
- **Local Directory**: `.work/templates/birthday-banquet/baby-hundred-days/` (`demo/`, `baby-hundred-days-v3.0.0-template.vvv`, `视频槽生成Prompt.md`, `review/`)
- **Format & Duration**: `16:9` (`1920 × 1080`), `30 fps`; `5,242` frames (`15` chapters) without carousel extension, `6,268` frames (`208.933 s`, `17` chapters) in the default 25s demo showcase (`carousel.maxSeconds = 25`), or variable `5,128` + `210` transition + unlimited Polaroid carousel + `180` finale frames when `carousel.maxSeconds = 0` (user projects default); composition `VVV-BabyHundredDays`
- **Built-in Showcase & Slots**: Fixed built-in `earth.mp4` (`340` frames, non-replaceable) + `7` replaceable AI baby clip slots (`entrance`, `chair`, `dance`, `book`, `piano`, `delivery`, `dinner`) bundled with clean AI showcase clips, AI `chair-cutout.png`, synchronized Part 1 `v9` `soundtrack.m4a`, and `12` fictional photorealistic `1280×720` AI baby portraits (`illustration-01..12.jpg`) covering all pink cloud title-card badges, finale portrait, Part 1 album, and Part 2 Polaroid showcase (demo names remain fictional `星芽` / `林星芽`), plus photo-anchored two-stage prompt guide (`PROMPTS.md` / `视频槽生成Prompt.md` covering Motion Transfer, Start+End Frame I2V, Audio Lip-Sync, and 10s I2V routes). Photo slots: `album` (`6–12`), `badge` (`single`, optional), `badgeRight` (`single`, optional), `finale` (`single`, optional), transparent cutout via `props.cutout` (`cutout.py --png`), and chronological Polaroid collection via `props.carousel`.
- **Customizable Props & Export Modes**: `copy.baby_name`, `copy.banquet_date`, `copy.entrance_title_layout` (`"flanking"` / `"centered"` / `"off"`), `copy.entrance_left_text`, `copy.entrance_right_text`, `copy.entrance_date_in_template`, `copy.bio_lines` (`4–8` lines with adaptive typography), `carousel.*` (`enabled`, `speedPxPerFrame` default `3.0`, `maxSeconds` default `0` / demo `25`, `deduplicate`, `transitionCardTitle`, `transitionCaptions`, `voice`, six bundled CC-BY 4.0 `km-*.mp3` tracks), `export_film.py --carousel-only` / `npm run render:carousel` (standalone 1080p carousel-only export), `setup_project.py`, `export_slot_refs.py` (per-slot WAV & motion reference exporter), and `import_slot.py --fit auto` (with `>2.0 s` anti-freeze `SLOT_TOO_SHORT` guard).

### Birthday Zootopia (`birthday-zootopia`)

- **Category**: Birthday Banquet (`生日宴会` / `birthday-banquet`)
- **Git Status**: `Local-only (not in Git)`
- **Local Directory**: `.work/templates/birthday-banquet/birthday-zootopia/` (`project/`, `scripts/`, `intake/`, `review/`, `delivery/`)
- **Format & Duration**: `16:9` (`1920 × 1080`), `30 fps`, `129.27 s` (`3,878` frames); composition `VVV-BirthdayZootopia`
- **Photo Slots**: `strip` (`array`, default `8`, min `6`, max `12`) — slots `1–5` recommended baby portraits, slots `6–8` recommended family portraits; populated locally with fictional AI demo placeholders
- **Customizable Props & Audio**: `copy.child_name`, `copy.pronoun` (`她` / `他`), `copy.card_suffix`, `copy.card_right_top`, `copy.card_right_bottom`, `copy.birthday_line_1`, `copy.birthday_line_2`, `copy.strip_captions` (`4` lines separated by `｜`), `copy.plaque_title`, `copy.plaque_signature`, `copy.voice_name`, `copy.voice_patch`, and `copy.base_video`. Run `project/scripts/customize_zootopia_voice.py` to regenerate the local voice patch when changing name or spoken lines.

## Effects

Effects are reusable motion pieces. The kit includes `papercut-frame`, the red page and gold paper-cut corners used by Comedy. List effects with `vvv.py effects --kit kits/remotion`; its notes are in [`src/effects/papercut-frame/`](../kits/remotion/src/effects/papercut-frame/README.md). Add a packaged effect to a project with `vvv.py add --project P --effect papercut-frame.vvv`.

## Templates as .vvv packages

Each template and effect can be published as one [.vvv file](format/vvv-1.0.md) with its code, redistributable fonts, assets, demo photos and optional preview and render evidence. Packages for this release are attached to [GitHub Releases](https://github.com/actionow-ai/vvv/releases); to build one yourself:

```sh
python3 skills/vvv/scripts/vvv.py pack --kit kits/remotion --template album --output .work/album.vvv \
  --preview docs/assets/album.mp4 --poster docs/assets/album.jpg
python3 skills/vvv/scripts/vvv.py verify --package .work/album.vvv
python3 skills/vvv/scripts/vvv.py init --template .work/album.vvv --format 9:16 \
  --photos ./my-photos --output ./my-album
```

Music that may not be redistributed stays out of the package and is fetched with `npm run music`.

## Reproduce the gallery

From `kits/remotion`, after `npm ci`:

```sh
npm run music -- --all
npx remotion render examples/cases.tsx VVV-Doodle out/doodle.mp4 --frames=45-734
npx remotion render examples/cases.tsx VVV-Album out/album.mp4 --frames=90-801
npx remotion render examples/cases.tsx VVV-Album-Vertical out/album-vertical.mp4 --frames=780-1457
npx remotion render examples/cases.tsx VVV-DVStory out/dv-story.mp4 --frames=2100-2699
npx remotion render examples/cases.tsx VVV-Comedy out/comedy.mp4 --frames=1878-2306
npx remotion render examples/cases.tsx VVV-Starter out/starter.mp4
npx remotion render examples/cases.tsx VVV-Editorial out/editorial.mp4
npx remotion render examples/cases.tsx VVV-Cinema out/cinema.mp4
npx remotion render examples/cases.tsx VVV-Memoir out/memoir.mp4
npx remotion render examples/cases.tsx VVV-Bloom out/bloom.mp4
```

The published previews are complete films. Album, Comedy, Doodle and DV Story were rendered in full on 2026-10-23 at half scale and encoded as H.264 high profile, CRF 28, with the rendered AAC 128 kbps audio; Starter's full 35-second reel is the 2026-10-21 render at 1280 × 720; Editorial was rendered in full on 2026-10-29 and Cinema and Memoir on 2026-10-30, the same way as the 2026-10-23 set. Commands, hashes and check results are in [preview metadata](assets/previews.json) and the validation records ([2026-10-23](assets/preview-validation-2026-10-23.json), [2026-10-29](assets/preview-validation-2026-10-29.json), [2026-10-30](assets/preview-validation-2026-10-30.json)); review notes are in [verification](verification.md#preview-review). Demo photo provenance is in [assets.json](../kits/remotion/assets.json); see [media licensing](../MEDIA_LICENSE.md).
