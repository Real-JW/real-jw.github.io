# Google Search Console

Ownership and indexing must be verified against the deployed site using your
Google account. Local checks cannot confirm Google's index.

1. Open [Google Search Console](https://search.google.com/search-console) and add
   the URL-prefix property `https://real-jw.github.io/`.
2. Choose **HTML file** verification. The supplied file is already stored in
   [src/data/googlec205ab2e97d1722b.html](../src/data/googlec205ab2e97d1722b.html), and `googleSiteVerificationFile` in
   [src/data/site.json](../src/data/site.json) tells the build to copy it unchanged to the site root.
   HTML-tag verification is also supported through `googleSiteVerification`.
3. Rebuild and deploy the site through your normal GitHub Pages process. Check
   `https://real-jw.github.io/googlec205ab2e97d1722b.html`, then return to Search
   Console and click **Verify**. Keep this file deployed after verification.
4. Submit `sitemap.xml` in **Sitemaps**.
5. Use **URL Inspection** on the homepage and the other six pages. Run **Test
   live URL**, review the retrieved HTML, and request indexing where appropriate.
6. Monitor indexing and search impressions for your name, ZKP hardware, hardware
   security, and LLM agents for EDA.

Validate the deployed profile markup with Google's
[Rich Results Test](https://search.google.com/test/rich-results).

Google provides instructions for
[ownership verification](https://support.google.com/webmasters/answer/9008080),
[URL inspection](https://support.google.com/webmasters/answer/9012289), and
[sitemap submission](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap).

The [sitemap](../sitemap.xml) lists all seven pages and uses `/` for the
homepage canonical. [robots.txt](../robots.txt) permits all crawlers,
including AI search and training crawlers, and allows access to CSS,
JavaScript, images and public PDFs. Permission to crawl does not guarantee
indexing, rankings or inclusion in AI answers.
