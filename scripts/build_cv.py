#!/usr/bin/env python3
"""Print the CV template and shared profile data to a US Letter PDF."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import urljoin

from sitegen.paths import ASSETS, ROOT, TEMPLATES, read_json
from sitegen.render import authors, education_period, escape, render, safe_url


def cv_html(resume=False):
    profile = read_json('profile')
    person = profile['personal']
    site = read_json('site')['url']
    records = read_json('publications')['publications']
    publications = []
    for pub in records:
        title = escape(pub['title'])
        if pub['url']:
            title = f'<a href="{safe_url(urljoin(site, pub["url"]))}">{title}</a>'
        venue = escape(pub['venue'])
        if pub['type'] == 'preprint':
            venue = f'{venue} (preprint)'
        publications.append(
            f'<li>{authors(pub, person["name"])}. “{title},” <i>{venue}</i>,&nbsp;{escape(pub["year"])}.</li>')

    education = []
    for edu in profile['education']:
        period = escape(education_period(edu, person['expectedGraduation'])).replace(' (Expected)', '<br>(Expected)')
        advisor = f' | <i>Advisor: {escape(person["advisor"])}</i>' if edu.get('current') else ''
        education.append(f'''<div class="row education">
          <div><strong>{escape(edu["institution"])}</strong>, {escape(edu["location"])}
            <ul><li>{escape(edu["degree"])}{advisor}</li></ul>
          </div>
          <span>{period}</span>
        </div>''')
    skills = profile['skills']
    internship = next(job for job in profile['experience'] if job['organization'] == 'Texas Instruments')
    values = {
        'print-style': (ASSETS / 'css' / 'cv.css').read_text().rstrip(),
        'name': escape(person['name']), 'email': escape(person['email']), 'website': safe_url(site),
        'publications': '\n'.join(publications), 'education': '\n'.join(education),
        'intern-title': escape(internship['title']), 'intern-period': escape(internship['period']),
        'intern-company': escape(internship['organization']), 'intern-location': escape(internship['location']),
        'languages': escape(', '.join(skills['Languages'])),
        'tools': escape(', '.join(skills['Hardware design'] + skills['Performance & systems'])),
    }
    if resume:
        papers = {pub['id']: pub for pub in records}
        profiles = {s['platform']: s['url'] for s in profile['socialMedia']}
        values.update({
            'availability': escape(person['availability']), 'focus': escape(' and '.join(person['targetAreas'])),
            'linkedin': safe_url(profiles['LinkedIn']), 'github': safe_url(profiles['GitHub']),
            'profiling-code': safe_url(papers['zkp-performance']['code']),
            'hardware': escape(', '.join(skills['Hardware design'])),
            'systems': escape(', '.join(skills['Performance & systems'])),
        })
        for slug in ('zkpu', 'edatracer', 'modsram'):
            values[slug + '-url'] = safe_url(urljoin(site, papers[slug]['url']))
    template = 'resume.html' if resume else 'cv.html'
    return render((TEMPLATES / 'documents' / template).read_text(), values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', default='google-chrome', help='Chrome or Chromium executable')
    parser.add_argument('--resume', action='store_true', help='Build the one-page industry résumé')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    key = 'resume' if args.resume else 'cv'
    output = args.output or ROOT / read_json('profile')['personal'][key]
    with tempfile.TemporaryDirectory() as directory:
        page = Path(directory) / 'cv.html'
        pdf = page.with_suffix('.pdf')
        page.write_text(cv_html(args.resume))
        subprocess.run([args.browser, '--headless', '--no-first-run', '--disable-background-networking',
                        f'--user-data-dir={directory}/chrome', '--no-pdf-header-footer',
                        f'--print-to-pdf={pdf}', page.as_uri()], check=True)
        output.write_bytes(pdf.read_bytes())
        print(f'Generated {output}')


if __name__ == '__main__':
    main()
