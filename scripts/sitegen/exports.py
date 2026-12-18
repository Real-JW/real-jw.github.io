"""Machine-readable profile and plain-text research summary."""
from urllib.parse import urljoin

from .studies import study_links


def build_llms_txt(profile, publications, studies, base):
    personal = profile['personal']
    profiles = {s['platform']: s['url'] for s in profile['socialMedia'] if s['url'].startswith('https://')}
    target_text = ' and '.join(personal['targetAreas'])
    lines = [
        f'# {personal["name"]}',
        '',
        f'> {personal["title"]} in {personal["department"]}, {personal["university"]} (advised by {personal["advisor"]}). Researching {target_text}. {personal["availability"]}. Expected graduation: {personal["expectedGraduation"]}.',
        '',
        '## Key Links',
        '',
        f'- Homepage: {base}',
        f'- About & Experience: {urljoin(base, "aboutMe.html")}',
        f'- Research & Publications: {urljoin(base, "research.html")}',
        f'- News & Projects: {urljoin(base, "blog.html")}',
        f'- Contact: {urljoin(base, "contact.html")}',
        f'- Structured Profile (JSON): {urljoin(base, "profile.json")}',
        f'- Resume (PDF): {urljoin(base, personal["resume"])}',
        f'- CV (PDF): {urljoin(base, personal["cv"])}',
        f'- Email: mailto:{personal["email"]}',
    ]
    for platform, url in profiles.items():
        lines.append(f'- {platform}: {url}')
    lines.extend(['', '## Experience', ''])
    for job in profile['experience']:
        lines.append(f'- **{job["title"]}, {job["organization"]}** ({job["location"]}, {job["period"]}): {job["detail"]}')
    lines.extend(['', '## Technical Skills', ''])
    for group, items in profile['skills'].items():
        lines.append(f'- **{group}**: {", ".join(items)}')
    lines.extend(['', '## Honors, Teaching & Service', ''])
    for honor in profile.get('honors', []):
        lines.append(f'- Honor: {honor}')
    for role in profile.get('teaching', []):
        lines.append(f'- Teaching: {role["role"]}, {role["course"]}, {role["institution"]} ({role["period"]}). {role["detail"]}')
    for item in profile.get('service', []):
        lines.append(f'- Service: {item}')
    lines.extend(['', '## Publications', ''])
    for pub in publications:
        pub_url = urljoin(base, pub['url'] or 'research.html#' + pub['id'])
        extras = []
        if pub['id'] in studies:
            extras.append(f'[Project details]({urljoin(base, pub["id"] + ".html")})')
            extras.append(f'[BibTeX]({urljoin(base, pub["id"] + ".bib")})')
        if pub.get('code'):
            extras.append(f'[Source code]({pub["code"]})')
        extra_str = ' | ' + ' | '.join(extras) if extras else ''
        lines.append(f'- [{pub["title"]}]({pub_url}) ({pub["venue"]}, {pub["year"]}): {pub["summary"]}{extra_str}')
    return '\n'.join(lines) + '\n'


def public_profile(profile, education, publications, studies, base):
    """Export the public profile fields with absolute links."""
    personal = profile['personal']
    return {
        'updated': profile['lastUpdated'], 'website': base, 'name': personal['name'],
        'title': personal['title'], 'university': personal['university'],
        'department': personal['department'], 'advisor': personal['advisor'],
        'field': personal['field'], 'email': personal['email'], 'cv': urljoin(base, personal['cv']),
        'availability': personal['availability'], 'expectedGraduation': personal['expectedGraduation'],
        'targetAreas': personal['targetAreas'], 'resume': urljoin(base, personal['resume']),
        'profiles': {s['platform']: s['url'] for s in profile['socialMedia'] if s['url'].startswith('https://')},
        'researchInterests': personal['researchInterests'], 'skills': profile['skills'],
        'honors': profile.get('honors', []), 'teaching': profile.get('teaching', []),
        'service': profile.get('service', []),
        'education': education, 'experience': profile['experience'],
        'publications': [
            {**pub, 'url': urljoin(base, pub['url'] or 'research.html#' + pub['id']),
             **(study_links(pub, studies[pub['id']], base) if pub['id'] in studies else {})}
            for pub in publications
        ],
    }
