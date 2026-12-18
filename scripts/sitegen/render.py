"""Render HTML for the static pages and printable documents."""
from hashlib import sha256
import html
import re
from urllib.parse import urlsplit

from .paths import ROOT, TEMPLATES
from .studies import study_values

TOKEN = re.compile(r"^([ \t]*)\{\{([\w-]+)\}\}$|\{\{([\w-]+)\}\}", re.MULTILINE)
MONTHS = ("January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December")
WORK_TYPES = {
    'preprint': 'Preprint', 'conference': 'Conference paper',
    'journal': 'Journal article', 'presentation': 'Talk and poster',
}
NAVIGATION = (
    ('index.html', 'Home'), ('aboutMe.html', 'About<span> Me</span>'),
    ('research.html', 'Research'), ('blog.html', 'Blog'), ('contact.html', 'Contact'),
)


def escape(value):
    return html.escape(str(value), quote=True)


def safe_url(value):
    if value and (urlsplit(value).scheme not in ('', 'https', 'http', 'mailto') or value.startswith('//')):
        raise ValueError(f'Unsupported content URL: {value!r}')
    return escape(value)


def asset(path):
    """Change the cache key only when this file changes."""
    version = sha256((ROOT / path).read_bytes()).hexdigest()[:12]
    return f'{path}?v={version}'


def render(source, values):
    """Indent multiline components to match their placeholders, without expanding data as markup."""
    def substitute(match):
        indent, block, inline = match.groups()
        if inline:
            return values[inline]
        return '\n'.join(indent + line if line else '' for line in values[block].splitlines())

    return TOKEN.sub(substitute, source)


def include(name, values):
    return render((TEMPLATES / 'partials' / f'{name}.html').read_text(), values)


def month_year(value):
    year, month = value.split('-')[:2]
    return f'{MONTHS[int(month) - 1]} {year}'


def education_period(edu, graduation):
    if edu.get('current'):
        return f'{edu["period"]} – {graduation} (Expected)'
    return edu['period']


def authors(pub, owner):
    names = [f'<strong>{escape(author)}</strong>' if author == owner else escape(author)
             for author in pub['authors']]
    if len(names) < 3:
        return ' and '.join(names)
    return ', '.join(names[:-1]) + ', and ' + names[-1]


def card(title, detail='', url=''):
    body = f'<h3>{title}</h3>{detail}'
    if url:
        return f'<a class="card" href="{safe_url(url)}">{body}</a>'
    return f'<div class="card">{body}</div>'


def publication(pub, owner, studies, detailed, include_id=True):
    title = escape(pub['title'])
    if pub['url']:
        title = f'<a class="paper-link" href="{safe_url(pub["url"])}">{title}</a>'
    slug = escape(pub['id'])
    links = []
    if pub['id'] in studies:
        label = escape(pub['shortTitle'])
        links.append(f'<a href="{slug}.html" aria-label="Project details for {label}">Project details</a>')
        links.append(f'<a href="{slug}.bib" aria-label="Download BibTeX for {label}" download>BibTeX</a>')
    if pub.get('code'):
        links.append(f'<a href="{safe_url(pub["code"])}">Source code</a>')

    venue = escape(pub['venue'])
    if pub['type'] in ('preprint', 'presentation'):
        venue += f' ({WORK_TYPES[pub["type"]].lower()})'
    id_attr = f' id="{slug}"' if include_id else ''
    lines = [f'<article class="card"{id_attr}>', f'  <h3>{title}</h3>']
    if detailed:
        lines.append(f'  <p>{escape(pub["summary"])}</p>')
    lines.append(f'  <p class="meta">{authors(pub, owner)}<br><i>{venue}, {escape(pub["year"])}</i></p>')
    if links:
        lines.append('  <div class="resources">' + ' '.join(links) + '</div>')
    lines.append('</article>')
    return '\n'.join(lines)


def profile_values(profile, education):
    personal = profile['personal']
    interests = [f'<span class="highlight">{escape(topic)}</span>' for topic in personal['researchInterests']]
    values = {
        'stylesheet': asset('assets/css/style.css'),
        'site-script': asset('assets/js/script.js'),
        'logo-script': asset('assets/js/logo.js'),
        'name': escape(personal['name']), 'cv': safe_url(personal['cv']), 'resume': safe_url(personal['resume']),
        'email': escape(personal['email']), 'focus': escape(' and '.join(personal['targetAreas'])),
        'title-role': escape(personal['title']), 'university': escape(personal['university']),
        'department': escape(personal['department']), 'advisor': escape(personal['advisor']),
        'location': escape(personal['location']), 'graduation': escape(personal['expectedGraduation']),
        'seeking': escape(personal['availability'][0].lower() + personal['availability'][1:]),
        'year': escape(profile['lastUpdated'][:4]), 'last-update': escape(month_year(profile['lastUpdated'])),
        'interests': ', '.join(interests[:-1]) + ', and ' + interests[-1],
        'education-items': '\n'.join(card(
            f'{escape(edu["degree"])}, <span class="university-name">{escape(edu["institution"])}</span>',
            f'<p class="meta">{escape(edu["location"])} · {escape(edu["period"])}</p>'
        ) for edu in education),
        'experience-items': '\n'.join(card(
            f'{escape(job["title"])}, {escape(job["organization"])}',
            f'<p>{escape(job["detail"])}</p>'
            f'<p class="meta">{escape(job["location"])} · {escape(job["period"])}</p>'
        ) for job in profile['experience']),
        'skills': '\n'.join(card(escape(group), f'<p>{escape(", ".join(skills))}</p>')
                           for group, skills in profile['skills'].items()),
        'back-home': '<a class="back-link" href="index.html">Back to Home</a>',
    }
    for social in profile['socialMedia']:
        key = 'social-' + social['platform'].lower().replace(' ', '-')
        values[key] = safe_url(social['url'])
    return values


def credentials(profile):
    cards = [card(escape(honor)) for honor in profile.get('honors', [])]
    for item in profile.get('teaching', []):
        cards.append(card(
            f'{escape(item["role"])}, {escape(item["course"])}',
            f'<p>{escape(item["detail"])}</p>'
            f'<p class="meta">{escape(item["institution"])} · {escape(item["period"])}</p>'
        ))
    if profile.get('service'):
        cards.append(card('Peer Review', f'<p>{escape("; ".join(profile["service"]))}</p>'))
    return '\n'.join(cards)


def navigation(page, paper):
    active = 'research.html' if paper else page
    current = 'location' if paper else 'page'
    links = []
    for href, label in NAVIGATION:
        marker = f' aria-current="{current}"' if href == active else ''
        links.append(f'<a class="nav-link" href="{href}"{marker}>{label}</a>')
    return include('nav', {'nav-links': '\n'.join(links)})


def render_page(page, info, metadata, values, profile, publications, studies, blog):
    paper = info.get('paper')
    personal = profile['personal']
    owner = personal['name']
    context = {**values, 'title': escape(info['title']), 'metadata': metadata,
               'nav': navigation(page, paper), 'footer': include('footer', values)}
    if paper:
        context.update(study_values(paper, studies[paper['id']], authors(paper, owner), safe_url))
    if page in ('index.html', 'research.html'):
        context['publication-heading'] = 'h1' if page == 'research.html' else 'h2'
        context['publication-items'] = '\n'.join(
            publication(pub, owner, studies, page == 'research.html') for pub in publications)
    if page == 'index.html':
        context['about-heading'] = '<h2><a class="section-link" href="aboutMe.html">About Me</a></h2>'
        context['greeting'] = '<p>Hi there! Welcome to Jiawen’s homepage.</p>'
        context['service'] = ''
        by_id = {pub['id']: pub for pub in publications}
        context['featured-work'] = '\n'.join(
            publication(by_id[slug], owner, studies, detailed=True, include_id=False)
            for slug in info['featuredWork'])
    if page == 'aboutMe.html':
        context['about-heading'] = '<h1>About Me</h1>'
        context['greeting'] = ''
        context['service'] = (f'<p>I started my Ph.D. in {escape(personal["startDate"])}. '
                              f'I serve as a reviewer for {escape(personal["reviewer"])}.</p>')
        context['credentials'] = credentials(profile)
    if page == 'blog.html':
        for kind in ('news', 'project'):
            context[kind + '-items'] = '\n'.join(card(
                escape(post['title']), f'<p class="meta">{escape(month_year(post["date"]))}</p>', post['url']
            ) for post in blog if post.get('type') == kind)

    context['banner-priority'] = 'fetchpriority="high"' if page == 'aboutMe.html' else 'loading="lazy"'
    source = (TEMPLATES / 'pages' / ('study.html' if paper else page)).read_text()
    for component in ('profile-header', 'about-summary', 'education', 'publications',
                      'social-links', 'experience', 'banner'):
        if '{{' + component + '}}' in source:
            context[component] = include(component, context)
    context['content'] = render(source, context)
    return render((TEMPLATES / 'base.html').read_text(), context)
