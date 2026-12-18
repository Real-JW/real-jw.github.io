#!/usr/bin/env python3
"""Validate the delivered HTML without JavaScript or third-party dependencies."""
from html.parser import HTMLParser
import json
from urllib.parse import unquote, urljoin, urlsplit
from urllib.robotparser import RobotFileParser
import xml.etree.ElementTree as ET

from sitegen.paths import DATA, ROOT, read_json


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.elements = []
        self.body_text = []
        self.schemas = []
        self.in_body = False
        self.schema = None
        self.ids = set()
        self.feed(source)

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        self.elements.append((tag, attributes))
        if 'id' in attributes:
            assert attributes['id'] not in self.ids, f'Duplicate ID: {attributes["id"]}'
            self.ids.add(attributes['id'])
        if tag == 'body':
            self.in_body = True
        if tag == 'script' and attributes.get('type') == 'application/ld+json':
            self.schema = ''

    def handle_data(self, value):
        if self.in_body:
            self.body_text.append(value)
        if self.schema is not None:
            self.schema += value

    def handle_endtag(self, tag):
        if tag == 'body':
            self.in_body = False
        if tag == 'script' and self.schema is not None:
            self.schemas.append(json.loads(self.schema))
            self.schema = None


def main():
    site = read_json('site')
    profile = read_json('profile')
    personal = profile['personal']
    public = json.loads((ROOT / 'profile.json').read_text())
    publications = read_json('publications')['publications']
    studies = read_json('studies')
    metadata_by_page = dict(site['pages'])
    posts = read_json('blog')['blogPosts']
    base = site['url']
    assert all(public[key] == personal[key] for key in ('name', 'availability', 'expectedGraduation', 'email'))
    assert public['targetAreas'] == personal['targetAreas']
    for key in ('resume', 'cv'):
        assert public[key] == urljoin(base, personal[key])
        assert (ROOT / personal[key]).read_bytes().startswith(b'%PDF-')
    assert public['experience'] == profile['experience'] and public['skills'] == profile['skills']
    for key in ('honors', 'teaching', 'service'):
        assert public[key] == profile[key]
    assert public['advisor'] == personal['advisor'] and public['department'] == personal['department']
    assert len(public['publications']) == len(publications)
    for pub, exported in zip(publications, public['publications']):
        assert exported['title'] == pub['title'] and exported['authors'] == pub['authors']
        assert exported['url'] == urljoin(base, pub['url'] or 'research.html#' + pub['id'])
        assert personal['name'] in pub['authors']
        if pub['id'] in studies:
            study = studies[pub['id']]
            metadata_by_page[pub['id'] + '.html'] = {
                'title': f'{pub["shortTitle"]} | {study["headline"]}',
                'description': pub['summary'], 'paper': pub,
            }
            assert exported['overview'] == urljoin(base, pub['id'] + '.html')
            assert exported['bibtex'] == urljoin(base, pub['id'] + '.bib')
            assert exported['results'] == study['results'] and exported['method'] == study['method']
            bib = (ROOT / (pub['id'] + '.bib')).read_text()
            assert pub['title'] in bib and ' and '.join(pub['authors']) in bib
            assert pub['url'] in bib and pub['year'] in bib
    assert len(metadata_by_page) == len(site['pages']) + len(studies)
    sources = {name: (ROOT / name).read_text() for name in metadata_by_page}
    pages = {name: Page(source) for name, source in sources.items()}
    canonicals = set()
    titles = set()
    descriptions = set()
    for filename, metadata in metadata_by_page.items():
        assert '{{' not in sources[filename], f'{filename}: unresolved template'
        page = pages[filename]
        text = ' '.join(page.body_text)
        hrefs = {attrs.get('href') for tag, attrs in page.elements if tag == 'a'}
        assert any(tag == 'link' and attrs.get('rel') == 'alternate' and attrs.get('href') == 'profile.json'
                   for tag, attrs in page.elements)
        assert any(tag == 'link' and attrs.get('rel') == 'alternate' and attrs.get('type') == 'text/markdown' and attrs.get('href') == 'llms.txt'
                   for tag, attrs in page.elements)
        assert '\u2014' not in sources[filename], f'{filename}: unexpected em-dash'
        assert sum(tag == 'h1' for tag, _ in page.elements) == 1, f'{filename}: expected one h1'
        assert sum(tag == 'main' for tag, _ in page.elements) == 1, f'{filename}: expected one main'
        assert any(tag == 'main' and attrs.get('id') == 'main' and attrs.get('tabindex') == '-1'
                   for tag, attrs in page.elements), f'{filename}: missing keyboard skip target'
        assert {'#main', '#top'} <= hrefs, f'{filename}: missing in-page navigation'
        for tag, attrs in page.elements:
            if attrs.get('id') in ('theme-toggle', 'logo-toggle', 'copy-email'):
                assert tag == 'button' and 'hidden' in attrs, f'{filename}: inactive control without JavaScript'
        canonical = [attrs['href'] for tag, attrs in page.elements if tag == 'link' and attrs.get('rel') == 'canonical']
        expected = base if filename == 'index.html' else urljoin(base, filename)
        assert canonical == [expected], f'{filename}: wrong canonical'
        canonicals.add(expected)
        descriptions_on_page = [attrs['content'] for tag, attrs in page.elements if tag == 'meta' and attrs.get('name') == 'description']
        assert descriptions_on_page == [metadata['description']]
        titles.add(metadata['title'])
        descriptions.add(metadata['description'])
        links = [attrs for tag, attrs in page.elements if tag == 'a' and 'nav-link' in attrs.get('class', '').split()]
        assert {attrs['href'] for attrs in links} == set(site['pages']), f'{filename}: missing navigation'
        active = ('research.html', 'location') if 'paper' in metadata else (filename, 'page')
        assert [(a['href'], a['aria-current']) for a in links if 'aria-current' in a] == [active]
        assert len(page.schemas) == 1, f'{filename}: missing structured data'
        graph = page.schemas[0]['@graph']
        person = next(item for item in graph if item['@type'] == 'Person')
        assert person['name'] == profile['personal']['name']
        if 'paper' in metadata:
            paper = metadata['paper']
            study = studies[paper['id']]
            results = study['results']
            assert paper['title'] in text and study['headline'] in text
            assert {paper['url'], results['source'], paper['id'] + '.bib'} <= hrefs
            article = next(item for item in graph if item['@type'] == 'ScholarlyArticle')
            assert article['url'] == paper['url'] and article['name'] == paper['title']
            assert all(label in text for label in results['labels'])
            for series in results['series']:
                assert series['name'] in text and series['note'] in text
                assert all(f'{value:g}{results["unit"]}' in text for value in series['values'])
            assert any(url.startswith('mailto:' + personal['email'] + '?subject=') for url in hrefs)
            assert any(tag == 'meta' and attrs.get('name') == 'citation_title' and attrs.get('content') == paper['title']
                       for tag, attrs in page.elements), f'{filename}: missing citation_title meta'
        if filename in ('index.html', 'contact.html', 'aboutMe.html'):
            assert {personal['resume'], personal['cv'], 'mailto:' + personal['email']} <= hrefs
            assert personal['availability'].lower() in text.lower() and personal['expectedGraduation'] in text
            assert all(area in text for area in personal['targetAreas'])
        if filename in ('index.html', 'aboutMe.html'):
            assert set(profile['personal']['researchInterests']) <= set(person['knowsAbout'])
            assert profile['personal']['title'] in text
            assert all(topic in text for topic in profile['personal']['researchInterests'])
            assert all(edu['degree'] in text for edu in profile['education'])
            assert 'Texas Instruments' in text
        if filename == 'index.html':
            assert all(job['organization'] in text for job in profile['experience'])
            assert 'Featured Work' in text
        if filename == 'aboutMe.html':
            assert all(job['organization'] in text and job['detail'] in text for job in profile['experience'])
        if filename in ('index.html', 'research.html'):
            assert all(pub['title'] in text for pub in publications), f'{filename}: publications require JavaScript'
            assert all(slug + '.html' in hrefs for slug in studies)
            for pub in publications:
                assert pub['id'] in page.ids
                if pub['url']:
                    assert pub['url'] in hrefs
            assert all(slug + '.bib' in hrefs for slug in studies)
        if filename == 'research.html':
            works = [item for item in graph if item['@type'] in ('ScholarlyArticle', 'CreativeWork')]
            assert len(works) == len(publications)
            for work, pub in zip(works, publications):
                assert work['@id'] == expected + '#' + pub['id']
                assert work['name'] == pub['title'] and work['datePublished'] == pub['year']
                assert work['description'] == pub['summary'] and pub['summary'] in text
                assert [person['name'] if a.get('@id') == person['@id'] else a['name']
                        for a in work['author']] == pub['authors']
                if pub['url']:
                    assert work['url'] == urljoin(base, pub['url']) and pub['url'] in hrefs
                if pub.get('code'):
                    assert work['hasPart']['codeRepository'] == pub['code'] and pub['code'] in hrefs
        if filename == 'blog.html':
            assert all(post['title'] in ' '.join(page.body_text) for post in posts)
        for tag, attrs in page.elements:
            if tag in ('a', 'link'):
                url = attrs.get('href')
            elif tag in ('img', 'script'):
                url = attrs.get('src')
            elif tag == 'object':
                url = attrs.get('data') or attrs.get('data-src')
            else:
                continue
            if url is None:
                continue
            assert url, f'{filename}: empty {tag} URL'
            parts = urlsplit(url)
            if not parts.scheme and not parts.netloc and parts.path:
                assert (ROOT / unquote(parts.path)).is_file(), f'{filename}: missing local target {url}'
            if not parts.scheme and not parts.netloc and parts.fragment:
                target = unquote(parts.path) or filename
                assert unquote(parts.fragment) in pages[target].ids, f'{filename}: missing anchor {url}'
        print(f'Validated {filename}: static content, links, headings, metadata, and JSON-LD')
    assert len(titles) == len(pages) and len(descriptions) == len(pages)
    sitemap = ET.parse(ROOT / 'sitemap.xml')
    assert {loc.text for loc in sitemap.findall('.//{*}loc')} == canonicals
    assert len(sitemap.findall('.//{*}lastmod')) == len(canonicals)
    llms_text = (ROOT / 'llms.txt').read_text()
    assert '\u2014' not in llms_text, 'llms.txt: unexpected em-dash'
    assert '\u2014' not in (ROOT / 'profile.json').read_text(), 'profile.json: unexpected em-dash'
    assert personal['name'] in llms_text and 'Texas Instruments' in llms_text
    assert all(pub['title'] in llms_text for pub in publications)
    robots = RobotFileParser()
    robots.parse((ROOT / 'robots.txt').read_text().splitlines())
    for agent in ('Googlebot', 'Bingbot', 'OAI-SearchBot', 'GPTBot', 'ClaudeBot', 'PerplexityBot'):
        assert all(robots.can_fetch(agent, url) for url in canonicals)
        assert robots.can_fetch(agent, urljoin(base, 'assets/js/script.js'))
        assert robots.can_fetch(agent, urljoin(base, 'profile.json'))
        assert robots.can_fetch(agent, urljoin(base, 'llms.txt'))
        assert robots.can_fetch(agent, public['cv'])
        assert robots.can_fetch(agent, public['resume'])
    assert robots.site_maps() == [urljoin(base, 'sitemap.xml')]
    verification_file = site.get('googleSiteVerificationFile')
    if verification_file:
        assert (ROOT / verification_file).read_bytes() == (DATA / verification_file).read_bytes()
        assert robots.can_fetch('Googlebot', urljoin(base, verification_file))
    print('Validated sitemap and search/AI crawler access.')


if __name__ == '__main__':
    main()
