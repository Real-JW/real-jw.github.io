# Maintaining the website

Run the [build and checks](../README.md#build-and-check) from the repository
root after making changes. The public pages work without JavaScript.

## Profile, publications and news

Edit [the profile source](../src/data/profile.json) and update `lastUpdated`.
The build uses the public fields to create [the published profile](../profile.json).
Every HTML page links to that file and to [llms.txt](../llms.txt).

Keep IDs in [publications.json](../src/data/publications.json) stable when
updating a venue or promoting a preprint to a conference paper. These IDs drive
links such as `research.html#zkpu`. The Research page includes JSON-LD for each
work. Entries in [studies.json](../src/data/studies.json) use the same IDs to
generate the ZKPU and EDATracer pages and their matching BibTeX citations.
To reorder Featured Work, edit the `featuredWork` list under `index.html` in
[site.json](../src/data/site.json). The full publication list keeps its own order.

[News and projects](../src/data/blog.json) accept dates in `YYYY-MM` or
`YYYY-MM-DD` format. The build formats dates in English, escapes content and
checks link protocols. Leave the URL empty for a plain text entry.

## CV and résumé

The [document templates](../src/templates/documents/) share education,
graduation, internship, skills and publication data. They use the
[print stylesheet](../assets/css/cv.css) and Nimbus Roman with Times New Roman
as a fallback. Build the two PDFs separately with Chrome or Chromium.

```sh
python3 scripts/build_cv.py
python3 scripts/build_cv.py --resume
```

Use `--browser chromium` to select Chromium or `--output /tmp/cv.pdf` to
preview a PDF. Check the page breaks after adding papers and keep the résumé
to one page. Commit updated PDFs under [assets/documents/](../assets/documents/).
The website build and CI checks do not require a browser.

## Images and styling

After replacing [ProfilePic.png](../assets/images/ProfilePic.png) or
[Banna.jpg](../assets/images/Banna.jpg), run the image optimizer with Pillow
installed.

```sh
python3 scripts/optimize_images.py
```

Commit the generated WebP variants and their PNG or JPEG fallbacks together
with the originals. The homepage loads the animated seal as the reader
approaches it and pauses it offscreen. With JavaScript disabled, the seal
uses a lazy-loaded image and email links still work.

The font stack starts with Helvetica, then Arial and the browser’s sans-serif
fallback. The theme follows the visitor’s OS preference by default. The nav
toggle stores an override and clears it when the visitor returns to the OS
scheme. [Site styles](../assets/css/style.css) use `light-dark()` for colors
and `corner-shape` for continuous corners where supported. Other browsers
use standard rounded corners.

## Build code

The commands in [scripts/](../scripts/) use [sitegen/](../scripts/sitegen/).

| Module | Responsibility |
| --- | --- |
| [paths.py](../scripts/sitegen/paths.py) | Repository paths and source JSON loading |
| [render.py](../scripts/sitegen/render.py) | HTML templates, cards, navigation and CSS and JavaScript version hashes |
| [studies.py](../scripts/sitegen/studies.py) | Study pages, benchmark comparisons and citations |
| [metadata.py](../scripts/sitegen/metadata.py) | Page metadata and structured data |
| [exports.py](../scripts/sitegen/exports.py) | Public profile and plain-text research summary |

The build uses a content hash in CSS and JavaScript URLs so visitors can
reuse cached files until they change.
