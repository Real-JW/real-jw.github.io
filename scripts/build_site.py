#!/usr/bin/env python3
"""Generate crawler-readable pages using only the Python standard library."""
import argparse
import json
import re
from urllib.parse import urljoin
import xml.etree.ElementTree as ET

from sitegen.exports import build_llms_txt, public_profile
from sitegen.metadata import page_metadata, person_schema
from sitegen.paths import DATA, ROOT, read_json
from sitegen.render import education_period, profile_values, render_page
from sitegen.studies import citation, study_pages


def crawler_files(pages, site, last_updated):
    base = site['url']
    outputs = {}
    ET.register_namespace('', 'http://www.sitemaps.org/schemas/sitemap/0.9')
    namespace = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    sitemap = ET.Element(namespace + 'urlset')
    for page in pages:
        entry = ET.SubElement(sitemap, namespace + 'url')
        ET.SubElement(entry, namespace + 'loc').text = base if page == 'index.html' else urljoin(base, page)
        ET.SubElement(entry, namespace + 'lastmod').text = last_updated
    ET.indent(sitemap, space='  ')
    outputs['sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(sitemap, encoding='unicode') + '\n'
    outputs['robots.txt'] = f'''# Public pages and assets are available to search engines and AI crawlers.
# No crawl delay or restrictions on rendering resources.
User-agent: *
Allow: /

Sitemap: {urljoin(base, 'sitemap.xml')}
'''
    verification_file = site.get('googleSiteVerificationFile')
    if verification_file:
        if not re.fullmatch(r'google[a-f0-9]+\.html', verification_file):
            raise ValueError('Invalid Google verification filename')
        verification_content = (DATA / verification_file).read_text()
        if verification_content.strip() != f'google-site-verification: {verification_file}':
            raise ValueError('Google verification file content does not match its filename')
        outputs[verification_file] = verification_content
    return outputs


def generate():
    profile = read_json('profile')
    personal = profile['personal']
    publications = read_json('publications')['publications']
    studies = read_json('studies')
    blog = read_json('blog')['blogPosts']
    site = read_json('site')
    pages = {**site['pages'], **study_pages(publications, studies)}
    base = site['url']
    if not base.startswith('https://') or not base.endswith('/'):
        raise ValueError('src/data/site.json url must be an absolute HTTPS URL ending in /')
    graduation = personal['expectedGraduation']
    education = [dict(edu, period=education_period(edu, graduation)) for edu in profile['education']]
    values = profile_values(profile, education)
    person = person_schema(profile, education, site)
    public = public_profile(profile, education, publications, studies, base)
    outputs = {
        'profile.json': json.dumps(public, ensure_ascii=False, indent=2) + '\n',
        'llms.txt': build_llms_txt(profile, publications, studies, base),
    }
    for page, info in pages.items():
        metadata = page_metadata(page, info, site, person, publications, studies)
        paper = info.get('paper')
        if paper:
            outputs[paper['id'] + '.bib'] = citation(paper)
        outputs[page] = render_page(page, info, metadata, values, profile, publications, studies, blog)
    outputs.update(crawler_files(pages, site, profile['lastUpdated']))
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if committed output differs from the current content and templates')
    args = parser.parse_args()
    stale = []
    for name, content in generate().items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_text() != content:
                stale.append(name)
        else:
            path.write_text(content)
            print(f'Generated {name}')
    if stale:
        parser.exit(1, 'Generated files are out of date: ' + ', '.join(stale) + '\nRun python3 scripts/build_site.py and commit the results before deploying.\n')
    if args.check:
        print('All generated pages, profile.json, metadata, sitemap, and robots.txt are up to date.')


if __name__ == '__main__':
    main()
