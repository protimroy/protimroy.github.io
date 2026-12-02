# Discoverability operations

## Public deployment
The root domain and both blog prefixes publish public sitemaps, llms.txt, llms-full.txt, research.json, search-index.json and per-page index.md. Farout LLMs is explicitly registered as static content, including the already public architecture catalog. The global search page is /search/; it fetches all three indexes on demand and processes queries in the browser. No search telemetry is sent by this implementation.

After all three production builds reach gh-pages, run:
    python3 scripts/audit-live-discovery.py
This checks HTTP status, sitemap/catalog agreement, and canonical/alternate text links. It does not prove indexing or verified crawler access.

## Search Console (requires account ownership)
1. Open https://search.google.com/search-console and add a Domain property for protimroy.com.
2. Add the exact DNS TXT verification value supplied by Google in your DNS dashboard. Do not remove it after verification.
3. Submit these sitemaps:
   https://www.protimroy.com/sitemap.xml
   https://www.protimroy.com/pro-log/sitemap.xml
   https://www.protimroy.com/engineering-log/sitemap.xml
4. Inspect the canonical root, Farout LLMs, and representative Pro-Log and Engineering Log URLs. Monitor indexing reports rather than assuming that submission guarantees indexing.

## Browser quality
Each consumer repository has an opt-in GitHub Actions Browser and performance quality workflow. It runs Lighthouse CI on prefix-aware local production builds and archives reports in GitHub Actions. Initial thresholds are warnings, not hard deployment gates. The isolated publishing and generated discovery checks are mandatory in the build workflow. Manual desktop/mobile, dark-mode, video and interactive playback checks remain necessary.

## Cloudflare
The analytics mode remains cloudflare-auto. Account-side Web Analytics and AI Crawl Control are intentionally left to the site owner. Confirm the live robots.txt is not overridden and monitor verified crawler activity separately. Never use sitemap inclusion as evidence of inclusion in model weights.
