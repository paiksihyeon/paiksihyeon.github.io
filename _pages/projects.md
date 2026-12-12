---
title: Projects
permalink: /projects/
---
<header class="page-heading projects-heading"><h1>Projects</h1></header>
{% assign funded = site.data.projects | where: 'category', 'Funded Research Projects' %}
{% assign development = site.data.projects | where: 'category', 'Development Projects' %}
{% if funded.size > 0 %}<section class="project-group"><div class="group-heading"><h2>Funded Research Projects</h2></div><div class="project-grid">{% for project in funded %}{% include project-card.html project=project %}{% endfor %}</div></section>{% endif %}
{% if development.size > 0 %}<section class="project-group"><div class="group-heading"><h2>Development Projects</h2></div><div class="project-grid">{% for project in development %}{% include project-card.html project=project %}{% endfor %}</div></section>{% endif %}
{% if site.data.projects.size == 0 %}<p class="empty-state">No projects are listed yet.</p>{% endif %}
