# Jiawen Wu’s personal website

[real-jw.github.io](https://real-jw.github.io/) is a static site with five main
pages and two research summaries. GitHub Pages serves the files at the repository
root. Edit the sources under [src/](src/) and rebuild to update the site.

## Find the right file

| What you want to change | Where to edit |
| --- | --- |
| Biography, education, experience, skills and contact links | [src/data/profile.json](src/data/profile.json) |
| Publications and research summaries | [publications.json](src/data/publications.json) and [studies.json](src/data/studies.json) |
| News and projects | [src/data/blog.json](src/data/blog.json) |
| Page titles, descriptions and site URL | [src/data/site.json](src/data/site.json) |
| Page layouts | [src/templates/base.html](src/templates/base.html) and [pages/](src/templates/pages/) |
| Navigation, footer and shared sections | [src/templates/partials/](src/templates/partials/) |
| CV and résumé | [src/templates/documents/](src/templates/documents/) and [cv.css](assets/css/cv.css) |
| Site styling and interactions | [style.css](assets/css/style.css) and [assets/js/](assets/js/) |
| Photos, logo and downloads | [assets/images/](assets/images/) and [assets/documents/](assets/documents/) |

## Build and check

Run these commands from the repository root with Python 3.9 or newer. The site
build uses the standard library.

```sh
python3 scripts/build_site.py
python3 scripts/build_site.py --check
python3 scripts/check_site.py
```

To preview the site locally, run `python3 -m http.server 8000 --bind 127.0.0.1`
and open [localhost:8000](http://localhost:8000/).

Rebuild after editing content, templates, CSS or JavaScript. Commit the updated
root HTML, BibTeX, [profile.json](profile.json), [llms.txt](llms.txt),
[sitemap.xml](sitemap.xml) and [robots.txt](robots.txt) alongside their sources.
The [CI workflow](.github/workflows/check-site.yml) checks for stale files,
validates pages and links, and checks JavaScript syntax.

## Maintenance

- [Update the CV, résumé, images and content](docs/maintenance.md)
- [Manage Google verification and indexing](docs/search-console.md)
- [Browse the build commands](scripts/) and [shared Python modules](scripts/sitegen/)
- [Read the changelog](docs/CHANGELOG.md)

The [Jekyll configuration](_config.yml) excludes `src/`, `scripts/`, `docs/`
and this README from the published site.
