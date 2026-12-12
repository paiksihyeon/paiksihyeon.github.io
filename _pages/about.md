---
title: "Si-Hyeon Paik – AI & Computer Vision Research"
description: "M.S. student at Chung-Ang University researching Artificial Intelligence, Machine Learning, Deep Learning, Computer Vision, and Unsupervised Visual Anomaly Detection."
permalink: /
---
{% assign profile_photo = site.static_files | where: 'path', '/assets/img/profile.jpg' | first %}
<section class="hero{% if profile_photo %} with-photo{% endif %}">
  <div class="hero-copy">
    <h1>{{ site.data.profile.name }}</h1>
    <p class="hero-position">{{ site.data.profile.position }} in {{ site.data.profile.department | remove: 'Department of ' }}</p>
    <p class="hero-affiliation"><a class="laboratory-link" href="{{ site.data.profile.laboratory_url }}" target="_blank" rel="noopener noreferrer">{{ site.data.profile.laboratory }}</a>, {{ site.data.profile.affiliation }}</p>
  </div>
  {% if profile_photo %}<div class="photo-wrap"><img class="profile-photo" src="{{ '/assets/img/profile.jpg' | relative_url }}" alt="Portrait of Si-Hyeon Paik"></div>{% endif %}
  <div class="social-links" aria-label="Social links">
    <a href="mailto:{{ site.data.social.email }}">{% include icon.html name='mail' %}<span>Email</span></a>
    {% if site.data.social.github != empty %}<a href="{{ site.data.social.github }}" target="_blank" rel="noopener noreferrer">{% include icon.html name='github' %}<span>GitHub</span></a>{% endif %}
    {% if site.data.social.linkedin != empty %}<a href="{{ site.data.social.linkedin }}" target="_blank" rel="noopener noreferrer">{% include icon.html name='linkedin' %}<span>LinkedIn</span></a>{% endif %}
    {% assign cv_pdf = site.static_files | where: 'path', '/assets/pdf/cv.pdf' | first %}{% if cv_pdf %}<a href="{{ '/assets/pdf/cv.pdf' | relative_url }}" target="_blank" rel="noopener noreferrer">{% include icon.html name='document' %}<span>CV</span></a>{% endif %}
  </div>
  <div class="intro">
    {% for paragraph in site.data.profile.introduction %}
      {% assign intro_text = paragraph | escape
        | replace: 'Artificial Intelligence (AI)', '<strong>Artificial Intelligence (AI)</strong>'
        | replace: 'Machine Learning (ML)', '<strong>Machine Learning (ML)</strong>'
        | replace: 'Computer Vision (CV)', '<strong>Computer Vision (CV)</strong>'
        | replace: 'Deep Learning (DL)', '<strong>Deep Learning (DL)</strong>'
        | replace: 'Anomaly Detection (AD)', '<strong>Anomaly Detection (AD)</strong>'
        | replace: 'Unsupervised Visual Anomaly Detection', '<strong>Unsupervised Visual Anomaly Detection</strong>'
        | replace: 'Chung-Ang University', '<span class="intro-affiliation">Chung-Ang University</span>' %}
      <p>{{ intro_text }}</p>
    {% endfor %}
  </div>
</section>
{% include profile-jsonld.html %}

{% assign selected_publications = site.data.publications | where: 'selected', true %}
{% if selected_publications.size > 0 %}
<section class="section about-section"><div class="section-heading"><h2>Publications</h2><a href="{{ '/publications/' | relative_url }}">View all {% include icon.html name='arrow-right' %}</a></div><div class="publication-list">{% for paper in selected_publications %}{% include publication.html paper=paper show_thumbnail=true %}{% endfor %}</div></section>
{% endif %}

{% assign selected_projects = site.data.projects | where: 'selected', true %}
{% assign about_projects = selected_projects | slice: 0, 3 %}
{% if selected_projects.size > 0 %}
<section class="section about-section"><div class="section-heading"><h2>Projects</h2><a href="{{ '/projects/' | relative_url }}">View all {% include icon.html name='arrow-right' %}</a></div><div class="about-project-list">{% for project in about_projects %}{% include about-project-card.html project=project %}{% endfor %}</div></section>
{% endif %}

{% if site.data.posts.size > 0 %}
{% assign recent_posts = site.data.posts | sort: 'published_at' | reverse | slice: 0, 2 %}
<section class="section about-section"><div class="section-heading"><h2>Recent Posts</h2><a href="{{ '/posts/' | relative_url }}">View all {% include icon.html name='arrow-right' %}</a></div><div class="about-post-list">{% for post in recent_posts %}<a class="about-post-card" href="{{ post.url | escape }}" target="_blank" rel="noopener noreferrer"><span class="about-post-main"><span class="post-meta">{% if post.category and post.category != empty %}<span class="post-category">{{ post.category }}</span>{% endif %}<time datetime="{{ post.published_at | escape }}">{{ post.published_at | date: '%B %-d, %Y' }}</time></span><span class="about-post-title-row"><span class="about-post-title">{{ post.title | escape }}</span><span class="external-icon" aria-hidden="true">{% include icon.html name='external' %}</span></span>{% if post.description and post.description != empty %}<span class="post-description">{{ post.description | escape }}</span>{% endif %}</span></a>{% endfor %}</div></section>
{% endif %}
