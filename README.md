# Hussain Mohamed — Portfolio

Personal portfolio: **https://humo8dy.github.io**

A zero-build static website designed for GitHub Pages. It uses HTML, CSS and vanilla JavaScript; no package installation or compilation step is required.

## Project structure

```text
.
├── index.html
└── assets/
    ├── css/
    │   └── style.css
    └── js/
        ├── data.js
        ├── canvas.js
        └── main.js
```

## Editing content

- Update profile summaries, focus panels and project entries in `assets/js/data.js`.
- Update page structure and section copy in `index.html`.
- Update visual tokens, layout and responsive behavior in `assets/css/style.css`.
- Update the animated signal canvas in `assets/js/canvas.js`.
- Update navigation, filters, terminal tabs, dialogs and keyboard behavior in `assets/js/main.js`.

## Local preview

Open `index.html` directly in a modern browser, or run a simple static server from the repository root:

```bash
python3 -m http.server 8000
```

Then visit `http://localhost:8000`.

## Deployment

GitHub Pages can serve the repository root directly from the `main` branch. The project does not require Node.js, a build pipeline or generated output.

## Accessibility and performance

- Responsive desktop and mobile navigation.
- Keyboard-accessible controls and command palette (`Ctrl+K` / `Cmd+K`).
- Reduced-motion handling for users who request it.
- Canvas motion is throttled and pauses when the document is hidden.
- Project cards and profile content remain available without a framework.
