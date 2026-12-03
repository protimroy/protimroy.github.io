# Publishing and deployment contract

This repository is a Goku site. Preserve the current minimal typography, spacing, navigation and responsive light/dark behavior. Do not convert the personal homepage into a research-paper layout or the engineering log into a duplicate of Pro-Log.

- Use the pinned Goku dependency in build.zig.zon; changes to the generator belong upstream in protimroy/goku. Do not edit a moving dependency URL without updating and verifying the package hash.
- Keep page_assets.head/body in templates and one primary content ID. Use fingerprinted assets under assets/ and the asset helper, scoped interactive components, and semantic tables. Until the new table parser is validated and pinned, use native HTML tables in scrollable wrappers, not Markdown pipe syntax.
- Use the best explanatory medium: reproducible Python/Matplotlib or Observable Plot charts, SVG/Graphviz diagrams, D3 for interactive exploration, Manim for mathematical/algorithm animations, Manim Voiceover or licensed recorded narration when useful, FFmpeg for MP4/GIF encoding and WebVTT captions. No fabricated evidence, arbitrary decoration, autoplay audio, or unlicensed media. Include captions, transcripts/static alternatives and source provenance when appropriate.
- Read the [Pro-Log multimedia skill](https://github.com/protimroy/pro-log/blob/master/.agents/skills/pro-log/SKILL.md) for detailed tool selection. Scope its presentation guidance to the site's purpose.
- Run python3 scripts/check-publishing.py (use --zig with the installed compiler path if necessary). This builds isolated fixtures for math, tables, assets and components. It is a static check, not a browser or playback test.
- For a tested new Goku commit use bash scripts/upgrade-goku.sh <full-commit-sha> with ZIG set to the pinned Zig executable if necessary. Review the manifest diff and run desktop/mobile light/dark browser checks. The script restores the manifest if validation fails.
- Source changes belong on master after review; the generated site must be published to gh-pages. Verify the generated HTML, hashed assets, page links and live rendering before claiming deployment. Never deploy the smoke fixture. Preserve unrelated pages and the existing publication workflow.

## Site purpose

The personal website focuses on concise professional and research navigation, project galleries and accessible demonstrations. Do not add research-article chrome to the homepage.

## Agent discovery and analytics

After every Zig build run `python3 scripts/public-discovery.py` before publishing to gh-pages. The integration is configured by `publishing.json`; its regression suite is `python3 scripts/test-public-discovery.py`. Publish only intentionally public content. Keep valid canonical metadata, robots policy at the origin root, sitemap/feed URLs, llms.txt, research.json, and per-page Markdown text extracts synchronized with the rendered site. Respect noindex/nosnippet exclusions. Cloudflare auto-injection is the default, manual beacon requires a public site token and must not duplicate auto-injection. See [Goku public discovery integration](https://github.com/protimroy/goku/blob/feature/scientific-publishing-foundation/docs/public-discovery.md). Verify live crawl/analytics separately; do not claim model-training inclusion.

## Mobile-first acceptance criteria

Every page must be usable at 320px and 390px phone widths, 768px tablet and 1440px desktop, in light and dark modes. Do not conceal document overflow using body overflow-x:hidden. Wide equations, tables and plots may scroll inside clearly bounded local containers. Use legible 16px mobile body text and input controls, touch-friendly navigation, collapsible contents on narrow screens, responsive media and reduced-motion support. Keep the viewport meta tag and allow pinch zoom. Run `python3 scripts/check-mobile.py` against the production build after installing Playwright Chromium; inspect screenshots and console errors in the mobile-audit workflow artifact. No claim of mobile compatibility until browser tests pass; real Safari/iOS testing is additional.


## Visual reference

The Engineering Log index and Dagster article are the canonical design. Follow `docs/site-design-system.md`; preserve the ordinary Goku/Bulma page shell and use Distill-style scientific components within it. No per-article global typography, palette or shell overrides.

Editorial refinements may adjust type hierarchy, leading, whitespace and component styling, but must preserve Bulma's existing light/dark palette, navbar, title mark and page geometry. Use the shared component classes in `docs/site-design-system.md`; no new page-specific themes.

Use the original Dagster type scale and site identity. Scientific component refinements remain; long articles use the shared sticky right-hand Contents rail on desktop and a collapsible disclosure on mobile. Validate navigation and local scrolling, not a separate page theme.
