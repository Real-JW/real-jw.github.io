"""Page metadata and linked data for the website, person and publications."""
import json
from urllib.parse import urljoin

from .render import WORK_TYPES, escape, include
from .studies import citation_meta


def work_schema(pub, base, owner):
    work = {
        '@type': 'CreativeWork' if pub['type'] == 'presentation' else 'ScholarlyArticle',
        '@id': urljoin(base, 'research.html#' + pub['id']),
        'name': pub['title'], 'datePublished': pub['year'],
        'description': pub['summary'], 'genre': WORK_TYPES[pub['type']],
        'author': [
            {'@id': base + '#person'} if author == owner else {'@type': 'Person', 'name': author}
            for author in pub['authors']
        ],
    }
    if pub['url']:
        work['url'] = urljoin(base, pub['url'])
    if pub.get('code'):
        work['hasPart'] = {'@type': 'SoftwareSourceCode', 'codeRepository': pub['code']}
    if pub['type'] == 'preprint':
        work['identifier'] = pub['venue']
    else:
        work['isPartOf'] = {'@type': 'CreativeWork', 'name': pub['venue']}
    return work


def person_schema(profile, education, site):
    personal = profile['personal']
    base = site['url']
    knows_about = list(dict.fromkeys(
        personal['researchInterests'] + [skill for items in profile['skills'].values() for skill in items]
    ))
    person_id = base + '#person'
    return {
        '@type': 'Person', '@id': person_id, 'name': personal['name'],
        'url': base, 'jobTitle': personal['title'], 'email': personal['email'],
        'description': f'{site["pages"]["index.html"]["description"]} {personal["availability"]}. Expected graduation {personal["expectedGraduation"]}.',
        'image': urljoin(base, personal['profileImage']),
        'affiliation': {'@type': 'CollegeOrUniversity', 'name': personal['university']},
        'alumniOf': [{'@type': 'CollegeOrUniversity', 'name': edu['institution']}
                     for edu in education if not edu.get('current')],
        'knowsAbout': knows_about,
        'award': profile.get('honors', []),
        'hasOccupation': [
            {
                '@type': 'Occupation',
                'name': job['title'],
                'description': job['detail'],
                'occupationLocation': {'@type': 'Place', 'name': job['location']},
            }
            for job in profile['experience']
        ],
        'sameAs': [s['url'] for s in profile['socialMedia'] if s['url'].startswith('https://')],
    }


def page_metadata(page, info, site, person, publications, studies):
    base = site['url']
    person_id = person['@id']
    paper = info.get('paper')
    canonical = base if page == 'index.html' else urljoin(base, page)
    is_profile = page in ('index.html', 'aboutMe.html')
    page_schema = {
        '@type': 'ProfilePage' if is_profile else 'WebPage',
        '@id': canonical + '#webpage', 'url': canonical,
        'name': info['title'], 'description': info['description'], 'inLanguage': 'en',
        'isPartOf': {'@id': base + '#website'},
        'mainEntity' if is_profile else 'about': {'@id': person_id},
    }
    graph = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'WebSite', '@id': base + '#website', 'url': base, 'name': person['name'], 'author': {'@id': person_id}},
            person if is_profile else {'@type': 'Person', '@id': person_id, 'name': person['name'], 'url': base},
            page_schema,
        ],
    }
    if page == 'research.html':
        works = [work_schema(pub, base, person['name']) for pub in publications]
        page_schema['hasPart'] = [{'@id': work['@id']} for work in works]
        graph['@graph'].extend(works)
    if paper:
        work = work_schema(paper, base, person['name'])
        page_schema['about'] = {'@id': work['@id']}
        page_schema['author'] = {'@id': person_id}
        page_schema['citation'] = studies[paper['id']]['results']['source']
        graph['@graph'].append(work)
    # Prevent content values from closing the JSON-LD script element.
    structured_data = json.dumps(graph, ensure_ascii=False, indent=2).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    og_type = 'profile' if is_profile else 'article' if paper else 'website'
    extra_meta = citation_meta(paper) if paper else ''
    return include('head', {
        'title': escape(info['title']), 'description': escape(info['description']),
        'canonical': escape(canonical), 'name': escape(person['name']),
        'image': escape(person['image']),
        'og-type': og_type, 'extra-meta': extra_meta,
        'structured-data': structured_data,
        'verification': f'<meta name="google-site-verification" content="{escape(site["googleSiteVerification"])}">' if site.get('googleSiteVerification') else '',
    })
