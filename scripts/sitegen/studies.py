"""Generate project summaries, benchmark comparisons and preprint citations."""
from html import escape
from urllib.parse import quote, urljoin


def study_pages(publications, studies):
    pages = {}
    for pub in publications:
        if pub['id'] in studies:
            info = studies[pub['id']]
            pages[pub['id'] + '.html'] = {
                'paper': pub, 'title': f'{pub["shortTitle"]} | {info["headline"]}',
                'description': pub['summary'],
            }
    return pages


def citation(pub):
    if pub['type'] != 'preprint' or not pub['venue'].startswith('arXiv:'):
        raise ValueError('The study citation template requires an arXiv preprint')
    return f"""@misc{{{pub['id']}{pub['year']},
  title = {{{{{pub['title']}}}}},
  author = {{{' and '.join(pub['authors'])}}},
  year = {{{pub['year']}}},
  archivePrefix = {{arXiv}},
  eprint = {{{pub['venue'].split(':')[1]}}},
  url = {{{pub['url']}}}
}}
"""


def comparison(results, series):
    if len(results['labels']) != len(series['values']):
        raise ValueError('A benchmark needs a value for each label')
    unit = results['unit']
    max_value = max(series['values']) if series['values'] else 1
    rows = []
    for label, value in zip(results['labels'], series['values']):
        if unit == '%':
            width = min(100.0, max(0.0, float(value)))
        else:
            width = max(8.0, (float(value) / max_value) * 100.0) if max_value > 0 else 0.0
        rows.append(
            f'<div class="metric-row">'
            f'<span class="metric-label">{escape(label)}</span>'
            f'<div class="metric-track" aria-hidden="true"><div class="metric-bar" style="width: {width:.1f}%"></div></div>'
            f'<strong class="metric-value">{value:g}{escape(unit)}</strong>'
            f'</div>'
        )
    return f'''<div class="card">
      <h3>{escape(results["measure"])} {escape(series["name"])}</h3>
      <div class="metric-list">{"".join(rows)}</div>
      <p class="meta">{escape(series["note"])}</p>
    </div>'''


def citation_meta(pub):
    tags = [
        f'<meta name="citation_title" content="{escape(pub["title"])}">',
        *[f'<meta name="citation_author" content="{escape(author)}">' for author in pub['authors']],
        f'<meta name="citation_publication_date" content="{escape(pub["year"])}">',
    ]
    if pub.get('venue', '').startswith('arXiv:'):
        tags.append(f'<meta name="citation_arxiv_id" content="{escape(pub["venue"].split(":", 1)[1])}">')
    if pub.get('url'):
        tags.append(f'<meta name="citation_abstract_html_url" content="{escape(pub["url"])}">')
    return '\n'.join(tags) + '\n'


def study_values(pub, study, authors, safe_url):
    results = study['results']
    return {
        'paper-id': escape(pub['id']), 'paper-title': escape(pub['title']),
        'paper-url': safe_url(pub['url']), 'paper-year': escape(pub['year']),
        'short-title': escape(pub['shortTitle']),
        'venue': escape(pub['venue']), 'authors': authors,
        'bib': safe_url(pub['id'] + '.bib'), 'subject': quote(pub['shortTitle']),
        **{key: escape(study[key]) for key in ('headline', 'context', 'approach', 'method', 'takeaway')},
        'results-title': escape(results['title']),
        'results-description': escape(results['description']),
        'results-source': safe_url(results['source']), 'source-label': escape(results['sourceLabel']),
        'series': '\n'.join(comparison(results, item) for item in results['series']),
    }


def study_links(pub, study, base):
    return {
        'overview': urljoin(base, pub['id'] + '.html'),
        'bibtex': urljoin(base, pub['id'] + '.bib'),
        'method': study['method'], 'results': study['results'],
    }
