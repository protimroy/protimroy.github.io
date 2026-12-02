# Publishing design contract — Engineering Log reference

The deployed Engineering Log index and /engineering-log/dagster/ define the accepted visual reference. Use the existing Goku/Bulma section, container, navbar, apple-title icon, title/subtitle hierarchy, desktop 15px and mobile 16px reading scale, with 1.65/1.6 line height. No new palette, alternate article shell, fixed reading width, ornamental hero or article-specific typography. The article template is the same page shell with an optional inline Contents disclosure and scientific content. Distill-style diagrams, interactive experiments, mathematical exposition, citations, evidence tables, animations and static fallbacks are content components, not a global page theme.

Canonical shared sources: engineering-log/templates/page.html, engineering-log/assets/site-design.css. Keep identical copies in all three site repositories. Scientific components consume Bulma theme tokens; data-series colors may vary for semantic reasons. Preserve archival evidence and URLs. The existing gallery and search tools can use specialized controls; their visual frame must not dictate article layout.

Validate generated pages and screenshots in both schemes at phone/tablet/desktop widths. Check common computed typography, navigation and shell against the ordinary page template, and preserve local data scrolling and interactive behavior. A passing browser audit is not a substitute for manual visual review.

## Editorial refinement 1.1

Keep the same Bulma palette, navigation, page width and apple title mark. Refine the native type hierarchy, use a shared spacing scale, and keep figures visually distinct through whitespace and fine rules rather than large cards. Controls sit next to their output, metrics use quiet separators, captions explain what the figure shows and link to provenance, and details reveal supporting evidence progressively. Use `.scientific-metrics`, `.scientific-metric`, `.scientific-metric-label`, `.scientific-metric-value`, `.figure-label`, `.figure-explanation`, `.figure-source`, `.figure-controls`, and `.research-note` for new components. Use semantic HTML and native Goku figure/interactive directives first. No invented results or decorative charts.

References: [Distill article guide](https://distill.pub/guide/), [Communicating with Interactive Articles](https://distill.pub/2020/communicating-with-interactive-articles/), [Anthropic circuit tracing](https://www.anthropic.com/research/open-source-circuit-tracing). Adopt explanation and information hierarchy, not brand palettes.
