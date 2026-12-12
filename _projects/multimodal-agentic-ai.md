---
title: "Multimodal Embedding and Agentic AI for Corporate Disclosure Analysis – Si-Hyeon Paik"
display_title: "Multimodal Embedding and Agentic AI for Corporate Disclosure Analysis"
category: Funded Research Projects
last_modified_at: 2026-12-13T03:36:00+09:00
description: "Research on multimodal embeddings and agentic AI for corporate disclosures, including structured financial documents, event extraction, and evidence-based summaries."
seo:
  type: WebPage
---
<h2 id="project-overview">Overview</h2>

This project focuses on developing integrated multimodal embedding and self-verifying, real-time agentic AI technologies for reliable corporate disclosure analysis.

The research aims to improve the understanding of textual, tabular, and numerical information in corporate disclosure documents through financial information extraction, event analysis, and relationship modeling, contributing to the advancement of the DartPoint AI service.

<h2 id="project-my-contributions">My Contributions</h2>

- Developed a **DART corporate disclosure preprocessing** pipeline.
- Performed **document structuring** and removed unnecessary formatting elements.
- Constructed a **sentence-level Korean financial disclosure dataset**.
- Developed **Financial NLP** modules for **entity and event extraction**.
- Implemented **LLM-based financial event classification** and **relationship extraction**.
- Constructed **node-edge graphs** and developed **evidence-based summarization** functionality.

<h2 id="project-methodology">Methodology</h2>

<ol class="methodology-list">
  <li><strong>Document Structuring</strong><p>Analyzed Markdown-based corporate disclosure documents and identified their headings, paragraphs, tables, images, and hierarchical structures.</p></li>
  <li><strong>Data Cleaning</strong><p>Removed unnecessary formatting elements while preserving financial information, document structures, and original source references.</p></li>
  <li><strong>Sentence-Level Dataset Construction</strong><p>Applied Korean sentence segmentation rules and generated sentence identifiers with metadata linking each sentence to its original disclosure document.</p></li>
  <li><strong>Financial NLP Analysis</strong><p>Applied large language models to classify disclosure sentences into major events, risks, financial changes, investment-related information, and other categories.</p></li>
  <li><strong>Entity and Event Extraction</strong><p>Extracted companies, individuals, monetary amounts, dates, financial indicators, and event information from disclosure sentences.</p></li>
  <li><strong>Relationship Analysis</strong><p>Identified causal and factual relationships between extracted financial events.</p></li>
  <li><strong>Graph Construction</strong><p>Constructed node-edge graphs representing extracted entities, events, and relationships while preserving links to their supporting source sentences.</p></li>
  <li><strong>Summarization and Validation</strong><p>Generated evidence-based summaries and validated the structure of the resulting JSON outputs.</p></li>
</ol>

<h2 id="project-results">Results</h2>

**Dataset Statistics**

| Metric | Result |
| --- | ---: |
| Corporate Disclosure Documents | **167,647** |
| Sentence-Level Records | **51,892,583** |
| Paragraph-Level Records | **30,172,739** |
| Disclosure Types | **5** |

**Key Outcomes**

- Constructed a **large-scale structured corporate disclosure dataset** with sentence- and paragraph-level records across five disclosure types.
- Developed **Financial NLP modules** for sentence classification, entity and event extraction, and relationship analysis; implemented financial information graphs and **evidence-based summarization**.
- **Validated the end-to-end financial NLP pipeline and final JSON output structure using a six-sentence disclosure subset.** This validation used a subset and did not run across the full dataset.