---
title: "Publications – Si-Hyeon Paik"
description: "Research publications and submitted manuscripts by Si-Hyeon Paik on unsupervised visual anomaly detection, printed circuit boards, and semiconductor defect detection."
permalink: /publications/
---
<header class="page-heading publications-heading"><h1>Publications</h1></header>
{% if site.data.publications.size > 0 %}
<div class="publication-list">{% for paper in site.data.publications %}{% include publication.html paper=paper show_thumbnail=true show_details=true %}{% endfor %}</div>
{% else %}<p class="empty-state">No publications are listed yet.</p>{% endif %}
