# Hussain Mohamed / ZOSAR

**Portfolio:** https://humo8dy.github.io

A static, zero-build GitHub Pages portfolio using a tactical neo-editorial art direction: warm carbon-black, acid-lime highlights, copper security accents, architectural grid telemetry and an asymmetric editorial layout.

## Structure

```text
.
├── index.html
├── .nojekyll
└── assets/
    ├── css/
    │   └── styles.css
    └── js/
        ├── data.js
        ├── motion.js
        └── app.js
```

## Modules

- **`index.html`** — semantic page structure, hero, identity switcher, bento capabilities, work index, progression and contact.
- **`assets/css/styles.css`** — typography, color tokens, editorial grid, responsive layouts, drawer and command palette surfaces.
- **`assets/js/data.js`** — profile modes and structured project/write-up content.
- **`assets/js/motion.js`** — interactive topology grid / waveform canvas, scroll choreography, reveal transitions and desktop magnetic cursor.
- **`assets/js/app.js`** — Cairo live clock, mode switcher, project filters, slide-over drawer, command palette, mobile navigation and copy-to-clipboard actions.

## Local preview

Run a static server from the repository root:

```bash
python3 -m http.server 8000
```

Open `http://localhost:8000` in a modern browser. No Node.js, bundler, package installation or compilation is required.

## Deployment

GitHub Pages can publish directly from the repository root on the `main` branch. Relative asset paths are used throughout.

## Motion and accessibility

- The canvas draws an architectural grid and signaling waveform; it does not use a particle / constellation system.
- The Cairo clock uses the `Africa/Cairo` IANA timezone.
- Pointer follower behavior is enabled only for fine-pointer devices.
- The site respects `prefers-reduced-motion`.
- Navigation, filters, drawer and command palette use keyboard-accessible controls.

## Content notes

- CTF write-up links point to existing entries in `humo8dy/CTF`.
- **Bardiz** is explicitly labeled as a concept / exploration, not a released application.
- CKA and eCPPT are marked **In Progress** as learning tracks, not earned certifications.
- Switching / SS7 material is presented as completed technical foundations / coursework.
