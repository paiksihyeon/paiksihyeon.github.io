---
title: "CV – Si-Hyeon Paik"
description: "Academic curriculum vitae of Si-Hyeon Paik, including education, research interests, publications, projects, awards, and technical skills."
permalink: /cv/
---
<div class="cv-layout">
  <aside class="cv-sidebar" aria-label="CV table of contents">
    <p class="sidebar-kicker">On this page</p>
    <nav id="cv-toc-desktop" class="cv-toc" aria-label="CV sections"></nav>
  </aside>
  <div class="cv-main">
    <div class="cv-header">
      <header class="page-heading cv-page-heading"><h1>CV</h1></header>
      {% assign cv_pdf = site.static_files | where: 'path', '/assets/pdf/cv.pdf' | first %}
      {% if cv_pdf %}<a class="button cv-download" href="{{ '/assets/pdf/cv.pdf' | relative_url }}" download>{% include icon.html name='document' %}<span>Download PDF</span></a>{% endif %}
    </div>

    <details class="cv-mobile-toc"><summary>On this page {% include icon.html name='chevron-down' %}</summary><nav id="cv-toc-mobile" class="cv-toc" aria-label="CV sections"></nav></details>

    <section class="cv-section" data-cv-section>
      <h2>Basics</h2>
      <dl class="cv-basics">
        <dt>Name</dt><dd>{{ site.data.profile.name }}</dd>
        <dt>Position</dt><dd>{{ site.data.profile.position }}</dd>
        <dt>Affiliation</dt><dd>{{ site.data.profile.department }}, {{ site.data.profile.affiliation }}</dd>
        <dt>Laboratory</dt><dd><a class="cv-link" href="{{ site.data.profile.laboratory_url }}" target="_blank" rel="noopener noreferrer">{{ site.data.profile.laboratory }}</a></dd>
        <dt>Email</dt><dd><a class="cv-link" href="mailto:{{ site.data.profile.email }}">{{ site.data.profile.email }}</a></dd>
      </dl>
    </section>

    <section class="cv-section" data-cv-section>
      <h2>Research Interests</h2>
      <ul class="cv-interest-tags">{% for interest in site.data.research_interests %}<li>{{ interest }}</li>{% endfor %}</ul>
    </section>

    <section class="cv-section" data-cv-section>
      <h2>Education</h2>
      {% for item in site.data.education %}
      <div class="cv-entry cv-education-entry">
        <div class="cv-date"><span class="cv-period">{{ item.period }}</span></div>
        <div class="cv-entry-content">
          <h3>{{ item.institution }}</h3>
          {% if item.institution == 'Hanshin University' %}<p class="cv-detail-line">Major: {{ item.degree }}</p>{% else %}<p class="cv-detail-line">{{ item.degree }}</p>{% endif %}
          {% assign education_details = item.details | split: ' · ' %}
          {% for detail in education_details %}
            {% if detail contains 'GPA ' %}<p class="cv-detail-line">GPA: <strong>{{ detail | remove_first: 'GPA ' }}</strong></p>
            {% elsif detail contains 'Double Major in ' %}<p class="cv-detail-line">Double Major: {{ detail | remove_first: 'Double Major in ' }}</p>
            {% elsif detail == site.data.profile.laboratory %}<p class="cv-detail-line"><a class="cv-link" href="{{ site.data.profile.laboratory_url }}" target="_blank" rel="noopener noreferrer">{{ detail }}</a></p>
            {% elsif detail != empty %}<p class="cv-detail-line">{{ detail }}</p>{% endif %}
          {% endfor %}
          <p class="cv-supporting">{{ item.location }}</p>
        </div>
      </div>
      {% endfor %}
    </section>

    <section class="cv-section" data-cv-section>
      <div class="cv-section-heading"><h2>Publications</h2><a href="{{ '/publications/' | relative_url }}">View all</a></div>
      {% for paper in site.data.publications %}{% include publication.html paper=paper %}{% endfor %}
    </section>

    <section class="cv-section" data-cv-section>
      <div class="cv-section-heading"><h2>Projects</h2><a href="{{ '/projects/' | relative_url }}">View all</a></div>
      {% for project in site.data.projects %}
      <div class="cv-entry cv-project-entry">
        <div class="cv-date"><span class="cv-period">{{ project.period }}</span></div>
        <div class="cv-entry-content">
          <h3><a href="{{ project.url | relative_url }}">{{ project.title }}</a></h3>
          {% if project.funding_agency and project.funding_agency != empty %}<p class="cv-detail-line">{{ project.funding_agency }}</p>{% endif %}
          {% if project.program and project.program != empty %}<p class="cv-supporting">{{ project.program }}</p>{% endif %}
          {% if project.industry_partner and project.industry_partner != empty %}<p class="cv-supporting">{{ project.industry_partner }}</p>{% endif %}
        </div>
      </div>
      {% endfor %}
    </section>

    <section class="cv-section" data-cv-section>
      <h2>Awards</h2>
      {% for item in site.data.awards %}
      <div class="cv-entry cv-award-entry">
        <div class="cv-date"><span class="cv-period">{{ item.date }}</span></div>
        <div class="cv-entry-content">
          <p class="cv-entry-title cv-award-grade"><strong>{{ item.award }}</strong></p>
          {% if item.competition and item.competition != empty %}<p class="cv-award-competition">{{ item.competition }}</p>{% endif %}
          {% if item.organization and item.organization != empty %}<p class="cv-supporting">{{ item.organization }}</p>{% endif %}
          {% if item.awarded_work and item.awarded_work != empty %}<p class="cv-award-work">{{ item.awarded_work }}</p>{% endif %}
          {% if item.description and item.description != empty %}<p class="cv-award-description">{{ item.description }}</p>{% endif %}
        </div>
      </div>
      {% endfor %}
    </section>

    <section class="cv-section" data-cv-section>
      <h2>Activities</h2>
      {% for item in site.data.activities %}
      <div class="cv-entry cv-activity-entry">
        <div class="cv-date"><span class="cv-period">{{ item.period }}</span></div>
        <div class="cv-entry-content">
          <p class="cv-entry-title"><strong>{{ item.role }}</strong></p>
          <p class="cv-supporting">{{ item.organization }}</p>
        </div>
      </div>
      {% endfor %}
    </section>

    <section class="cv-section" data-cv-section>
      <h2>Skills</h2>
      <div class="cv-skills">{% for group in site.data.skills %}
        <div class="cv-skill-group"><h3>{{ group.category }}</h3><ul class="cv-skill-tags">{% for skill in group.items %}<li>{{ skill }}</li>{% endfor %}</ul></div>
      {% endfor %}</div>
    </section>

    <section class="cv-section" data-cv-section>
      {% if site.data.languages.size > 0 %}<h2>Certifications &amp; Languages</h2>{% else %}<h2>Certifications</h2>{% endif %}
      <ul class="cv-certifications">{% for item in site.data.certifications %}
        <li>{% include icon.html name='document' %}<span>{{ item }}{% if item == 'Engineer Information Processing' %} <span class="cv-cert-translation">(정보처리기사)</span>{% elsif item == 'Network Administrator, Level 2' %} <span class="cv-cert-translation">(네트워크관리사 2급)</span>{% endif %}</span></li>
      {% endfor %}</ul>
      {% if site.data.languages.size > 0 %}<h3 class="cv-subheading">Languages</h3><ul class="cv-certifications">{% for item in site.data.languages %}<li>{% include icon.html name='document' %}<span>{{ item }}</span></li>{% endfor %}</ul>{% endif %}
    </section>
  </div>
</div>
