---
title: "AI Research Notes & Paper Reviews – Si-Hyeon Paik"
description: "AI paper reviews, research notes, and the latest AI research trends in machine learning, deep learning, computer vision, and anomaly detection by Si-Hyeon Paik."
permalink: /posts/
---
<header class="posts-heading">
  <h1>Posts</h1>
  <a class="blog-link" href="{{ site.data.blog.site_url }}" target="_blank" rel="noopener noreferrer">Tistory {% include icon.html name='external' %}</a>
</header>
{% if site.data.posts.size > 0 %}
<div class="filter-list" role="group" aria-label="Filter posts by category"><button type="button" data-post-filter="All" aria-pressed="true">All</button><button type="button" data-post-filter="Paper Review" aria-pressed="false">Paper Review</button><button type="button" data-post-filter="Research Notes" aria-pressed="false">Research Notes</button><button type="button" data-post-filter="AI Trends" aria-pressed="false">AI Trends</button></div>
<div id="posts-list">
{% assign sorted_posts = site.data.posts | sort: 'published_at' | reverse %}
{% assign current_year = '' %}
{% for post in sorted_posts %}
  {% assign post_year = post.published_at | date: '%Y' %}
  {% if post_year != current_year %}{% unless forloop.first %}</div>{% endunless %}<h2 class="post-year" data-post-year>{{ post_year }}</h2><div class="post-year-list">{% assign current_year = post_year %}{% endif %}
  <a class="post-card" data-post-category="{{ post.category | default: '' | escape }}" href="{{ post.url | escape }}" target="_blank" rel="noopener noreferrer"><time class="post-date" datetime="{{ post.published_at | escape }}">{{ post.published_at | date: '%b %-d' }}</time><span class="post-content">{% if post.category and post.category != empty %}<span class="post-category">{{ post.category }}</span>{% endif %}<span class="post-title-row"><span class="post-title">{{ post.title | escape }}</span><span class="external-icon" aria-hidden="true">{% include icon.html name='external' %}</span></span>{% if post.description and post.description != empty %}<span class="post-description">{{ post.description | escape }}</span>{% endif %}</span></a>
{% endfor %}</div>
</div>
<nav class="post-pagination" aria-label="Posts pages" hidden>
  <button type="button" data-page-direction="previous" aria-label="Previous page" disabled>{% include icon.html name='arrow-left' %}</button>
  <span class="post-page-numbers"></span>
  <button type="button" data-page-direction="next" aria-label="Next page" disabled>{% include icon.html name='arrow-right' %}</button>
</nav>
<p class="post-page-status visually-hidden" role="status" aria-live="polite"></p>
{% else %}<p class="empty-state">No posts are available yet.</p>{% endif %}
