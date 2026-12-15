# Design System V2 — Flagship UI (Reference-Faithful LIX + Gemini)
**Author Role:** `designer` | **Reference:** `download (6).jpg` (`media_1797323637876_c18ab383.jpg`)

## 1. Design Read & Aesthetic Direction
- **Identity:** *Asisten AI Fikih Terbimbing* — calm, authoritative, contemporary Islamic reference companion.
- **Dial:** `ENERGY 2 / RHYTHM 2 / MOTION 2` (composed dark canvas, one signature focal point on Hero, restrained purposeful transitions).
- **Strict Exclusions (Main UI):** Zero HITL panel, zero corpus chunk debug telemetry, zero JSON blocks, zero raw cosine numbers (`0.782`), zero Top-K slider on the end-user screen. Optional hidden route `/admin/hitl` exists strictly via direct URL for grading demos.

## 2. Color Tokens (WCAG AA Verified)
- **Canvas Top:** `#080B10`
- **Ambient Bottom Teal Glow:** `radial-gradient(ellipse 85% 55% at 50% 108%, rgba(16, 118, 148, 0.42) 0%, rgba(10, 56, 74, 0.24) 45%, rgba(8, 11, 16, 0) 78%)`
- **Rail Background:** `#0A0E14` with right hairline `rgba(255, 255, 255, 0.06)`
- **Outer Prompt Frame (Glass Accent):** `rgba(16, 24, 35, 0.80)`, `backdrop-filter: blur(20px)`, hairline `rgba(56, 189, 248, 0.20)`
- **Inner Prompt Surface:** `#0B0F15`, hairline `rgba(255, 255, 255, 0.06)`
- **Suggestion / Drawer Card Surface:** `rgba(16, 23, 34, 0.72)` (hover `rgba(20, 30, 44, 0.90)`)
- **Primary Accent (Key Actions Only):** `#22A7E0` (hover `#38BDF8`) — used strictly for active rail icon, circular Send button, and clickable `[1]` citation chips.
- **Text Hierarchy:**
  - Primary Headline / Body: `#F8FAFC` / `#E2E8F0` (`> 14:1` on `#080B10`)
  - Secondary Greeting / Subtitles: `#8E99A8` (`6.8:1` on `#080B10`)
  - Muted Captions / Placeholders: `#788496` (`5.1:1` on `#0B0F15`)

## 3. Typography
- **Display & UI:** `Plus Jakarta Sans` (weights 400, 500, 600, 700)
- **Long-form Chat Prose:** `Inter` (`15px`, `line-height: 1.72`, `max-w-[780px]`)
- **Arabic Dalil Quotes (RTL):** `Amiri` (`dir="rtl"`, `18px`, `line-height: 2.0`)

## 4. Layout & Component Blueprint
1. **App Shell (`100dvh`, `overflow-hidden`, flex row):**
   - **Slim Left Icon Rail (`68px` desktop, collapsible bottom/top drawer on `< 640px`):**
     - Brand mark `FIKIH` at top.
     - 4 circular `42px` buttons (`Plus` New Chat, `MessageSquare` Saved History Drawer, `BookOpen` Tabayyun Citations Drawer, `Bookmark` Pinned Chats).
     - Bottom utility icons: `Settings` modal (default source filter + reproducible seed toggle) and clean `K10` initial avatar (`36px`).
2. **Hero Screen (New Chat, centered `max-w-[720px]`):**
   - **3D Iridescent Glowing Orb (`128px`):** Multi-layer optical glass sphere (SVG + Canvas/CSS fluid conic ribbons in cobalt, indigo, cyan, violet, pearl specular highlight, 60fps smooth rotation, honors `prefers-reduced-motion`).
   - **Greeting:** `Assalamu'alaikum,` (`26px`, `#8E99A8`) -> `Ada pertanyaan fikih apa hari ini?` (`36px`, `#F8FAFC` bold) -> concise 1-line subtitle (`13.5px`, `#8E99A8`).
   - **Unified Command Box:** Outer glass frame with 34px integrated top strip (`✦ Didukung Analisis Fikih Generatif • Fatwa MUI, DSN-MUI, Safinatun Najah, Fathul Qarib & Tafsir`), inner `#0B0F15` auto-resizing textarea, bottom-left `Sumber Rujukan` pill dropdown, bottom-right `36px` circular `#22A7E0` Send (`ArrowUp`) / Stop (`Square`) button.
   - **3 Quick Action Suggestion Cards (`grid-cols-1 sm:grid-cols-3 gap-3`):**
     1. *Fikih Ibadah* — `"Bagaimana hukum sholat dan syarat sahnya dalam Islam?"`
     2. *Muamalah & Ekonomi* — `"Bagaimana hukum jual beli online dan uang elektronik menurut syariah?"`
     3. *Makanan & Kehalalan* — `"Bagaimana hukum makan daging babi dan kondisi daruratnya?"`
3. **Active Chat View (Framer Motion `AnimatePresence` transition):**
   - Minimal 52px header: editable session title, New Chat button, Citations Drawer trigger with live count badge.
   - Scrollable stream (`max-w-[780px]`): right-aligned user bubble (`#162030`), left borderless AI response with `26px` mini Orb avatar, collapsible Thinking/Analysis pill, rich Markdown + clickable `[1]` citation pills, Copy / Regenerate / Lihat Rujukan action bar, and 2–3 dynamic follow-up chips.
   - Sticky floating bottom `CommandBox` with subtle top fade mask.
4. **Slide-Over Drawers:**
   - **History Drawer (left, `290px`):** Search input, grouped sessions (*Disematkan*, *Hari Ini*, *Sebelumnya*), Pin, inline Rename, Delete with confirmation.
   - **Tabayyun Citations Drawer (right, `360px`, closed by default):** Smooth slide-in on clicking `[1]` or *Lihat Rujukan*, highlights active citation index, displays authentic quoted text, issuer, reference number, and verified external link.
