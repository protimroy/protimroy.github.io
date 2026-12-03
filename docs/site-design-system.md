# Publishing design contract — Engineering Log reference

The deployed Engineering Log index and /engineering-log/dagster/ define the accepted visual reference. Use the existing Goku/Bulma section, container, navbar, apple-title icon, title/subtitle hierarchy, original desktop 75% content scale and mobile 16px reflow. No new palette, ornamental hero or article-specific typography. The article template is the same page shell with a sticky right-hand Contents rail on desktop and an inline disclosure on smaller screens, plus scientific content. Distill-style diagrams, interactive experiments, mathematical exposition, citations, evidence tables, animations and static fallbacks are content components, not a global page theme.

Canonical shared sources: engineering-log/templates/page.html, engineering-log/assets/site-design.css. Keep identical copies in all three site repositories. Scientific components consume Bulma theme tokens; data-series colors may vary for semantic reasons. Preserve archival evidence and URLs. The existing gallery and search tools can use specialized controls; their visual frame must not dictate article layout.

Validate generated pages and screenshots in both schemes at phone/tablet/desktop widths. Check common computed typography, navigation and shell against the ordinary page template, and preserve local data scrolling and interactive behavior. A passing browser audit is not a substitute for manual visual review.

## Editorial refinement 1.1

Keep the same Bulma palette, navigation, page width and apple title mark. Retain the original native type hierarchy; use a shared spacing scale for scientific components, and keep figures visually distinct through whitespace and fine rules rather than large cards. Controls sit next to their output, metrics use quiet separators, captions explain what the figure shows and link to provenance, and details reveal supporting evidence progressively. Use `.scientific-metrics`, `.scientific-metric`, `.scientific-metric-label`, `.scientific-metric-value`, `.figure-label`, `.figure-explanation`, `.figure-source`, `.figure-controls`, and `.research-note` for new components. Use semantic HTML and native Goku figure/interactive directives first. No invented results or decorative charts.

References: [Distill article guide](https://distill.pub/guide/), [Communicating with Interactive Articles](https://distill.pub/2020/communicating-with-interactive-articles/), [Anthropic circuit tracing](https://www.anthropic.com/research/open-source-circuit-tracing). Adopt explanation and information hierarchy, not brand palettes.

## Reading navigation

Use an Anthropic-inspired sticky right-hand contents rail on screens at least 1024px wide. The article text begins at the same left edge as ordinary pages; reserve a sidebar column only when heading links exist. Highlight the current section, allow normal anchor navigation and keyboard disclosure, and keep long contents independently scrollable. Below 1024px the contents collapse into the ordinary page flow. No overlay, new color palette, or global typography changes. Keep original scientific diagrams and media unchanged.
