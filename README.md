# Hussain Mohamed — Portfolio

Personal portfolio: **https://humo8dy.github.io**

The portfolio uses static GitHub Pages routes: `/`, `/experience/`, `/projects/`, and `/contact/`. Each route is a directory-level `index.html`, so direct navigation and browser refresh work without an SPA fallback. The CTF Knowledge Base and engineering case study remain separate routes.

A zero-build static website designed for GitHub Pages. It uses HTML, CSS and vanilla JavaScript; no package installation or compilation step is required.

## Project structure

```text
.
├── index.html
├── experience/
│   └── index.html
├── projects/
│   └── index.html
├── contact/
│   └── index.html
├── assets/
│   ├── css/
│   │   ├── style.css
│   │   ├── phase-two.css
│   │   └── pages.css
│   ├── js/
│   │   ├── data.js
│   │   ├── canvas.js
│   │   ├── main.js (legacy single-page controller)
│   │   ├── site.js
│   │   ├── home.js
│   │   ├── projects.js
│   │   ├── github-dashboard.js
│   │   └── terminal.js
│   └── data/
│       └── github-activity.json
├── case-studies/
│   ├── sccp-gt-inspector/
│   │   └── index.html
│   └── msc-dt-generator/
│       └── index.html
├── scripts/
│   └── build_github_activity.py
└── .github/workflows/
    └── refresh-github-activity.yml
```

## Editing content

- Update profile summaries, focus panels and project entries in `assets/js/data.js`.
- Homepage structure and copy live in `index.html`; full-page content is organized in `experience/index.html`, `projects/index.html`, and `contact/index.html`.
- Update the established visual system in `assets/css/style.css`; shared component additions are in `assets/css/phase-two.css` and multi-page layout additions are in `assets/css/pages.css`.
- Update the animated signal canvas in `assets/js/canvas.js`.
- Shared navigation, mobile menu, reveal effects and command palette live in `assets/js/site.js`.
- Homepage focus tabs and featured project cards are rendered by `assets/js/home.js`.
- Project filters and project detail dialogs are handled by `assets/js/projects.js`.
- Update the public GitHub dashboard renderer in `assets/js/github-dashboard.js` and the safe command simulator in `assets/js/terminal.js`.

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


## CTF Knowledge Base

The site includes a native, static CTF write-up library at **[/ctfs/](https://humo8dy.github.io/ctfs/)**. It brings together CyberTalents and Root-Me under one searchable explorer:

```text
CTFs
├── CyberTalents
│   └── Category
│       └── Individual write-up
└── Root-Me
    └── Category
        └── Individual write-up
```

Each write-up has a clean standalone GitHub Pages route, breadcrumbs, platform/category metadata, difficulty and points when known, a table of contents, rendered Markdown, code blocks with copy buttons, inline images, redacted flags, and previous/next navigation. The explorer searches write-up titles and categories and filters by platform/category.

### Content files and updates

- `assets/data/ctf-manifest.json` is the structured index: title, platform, category, route, metadata, local Markdown path and original GitHub source links.
- `ctfs/content/cybertalents/<category>/<slug>.md` stores the locally mirrored Markdown. Published pages do not call the GitHub API.
- `scripts/build_ctf_kb.py` generates one static `index.html` route per manifest entry.
- `scripts/sync_ctf_sources.py` downloads the current public Markdown sources and referenced relative images from `humo8dy/CTF`, redacting flag-shaped values before writing.
- `.github/workflows/sync-ctf-kb.yml` provides a manual **Sync CTF Knowledge Base** action.

To add a future challenge from CyberTalents or another platform:

1. Add its Markdown source under `ctfs/content/<platform>/<category>/<slug>.md`.
2. Add an entry in `assets/data/ctf-manifest.json` with a unique `id`, `title`, `platform`, `platformLabel`, `category`, `categorySlug`, `slug`, `contentPath`, `route`, and source URL. Add `difficulty`, `points`, `date`, and `tags` only when known.
3. Run `python3 scripts/build_ctf_kb.py` and commit the generated route at `ctfs/<platform>/<category>/<slug>/index.html`.

For any platform entries, run `python3 scripts/sync_ctf_sources.py` before the route generator to refresh local Markdown and relative images from the source repository. The Sync CTF Knowledge Base workflow also runs automatically when the manifest or sync/build scripts change on `main`.

The workflow requires repository Actions permissions that allow **Read and write** access to repository contents. It uses the built-in `GITHUB_TOKEN`; no personal access token or secret is required. Relative image references are mirrored beside their Markdown file; external GitHub user-attachment images remain external links.

**Flag hygiene:** source Markdown is sanitized during sync, and the browser renderer applies a second redaction pass before display. The repository source links remain available for provenance.


## Engineering case study

Engineering case studies are available for **SCCP GT Inspector** at
[`/case-studies/sccp-gt-inspector/`](https://humo8dy.github.io/case-studies/sccp-gt-inspector/) and **MSC DT Generator** at
[`/case-studies/msc-dt-generator/`](https://humo8dy.github.io/case-studies/msc-dt-generator/).
The MSC DT Generator case study documents its owner-confirmed MSC operations scope and keeps
unverified implementation details and confidential operational data out of the public description.

## GitHub activity dashboard

The homepage reads a generated static snapshot from `assets/data/github-activity.json`.
The snapshot contains owned public repository metrics, public commit activity for the previous
12 months, language byte totals, and recently updated repositories. It is explicitly a
**public-commit** view and does not represent private activity or all GitHub contribution types.

Refresh it manually through **Actions → Refresh GitHub Activity → Run workflow**. The workflow
also runs weekly and on pushes to the collector or its workflow file on `main`. Ordinary website-content pushes do not trigger a redundant data refresh. It uses the repository's built-in `GITHUB_TOKEN`;
no personal access token or GraphQL contribution scope is required.

The generator is `scripts/build_github_activity.py` and uses only Python's standard library.
The initial public snapshot is committed in `assets/data/github-activity.json`. The collector
uses the REST API for owned, non-fork public repositories, author-filtered commit history, and
repository language byte totals. It follows API pagination, retries transient/network and
rate-limit responses, and preserves the last known-good snapshot if collection fails or a
pagination safety limit is reached. The heatmap is a public-commit view, not GitHub's complete
contribution graph; private activity and non-commit contribution types are excluded.

## Interactive terminal

The homepage includes a command-limited portfolio terminal for profile and navigation commands.
It is a simulator, not a shell, and does not execute operating-system commands.
