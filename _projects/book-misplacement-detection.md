---
title: "Vision-based Book Misplacement Detection – Si-Hyeon Paik"
display_title: "Vision-based Book Misplacement Detection"
category: Development Projects
last_modified_at: 2026-12-13T03:36:00+09:00
description: "A computer vision system for detecting misplaced library books with YOLOv11n label detection, OCR call-number recognition, shelf-order analysis, and real-time video processing."
seo:
  type: WebPage
---
<h2 id="project-overview">Overview</h2>

This project focuses on developing an AI-based library management system that automatically detects misplaced books on library shelves.

The system analyzes smartphone camera footage to detect and recognize book call number labels, determine the arrangement of books on shelves, and identify incorrectly positioned books in real time.

<h2 id="project-my-contributions">My Contributions</h2>

- Collected and constructed a **custom image dataset** for book call number label detection.
- Trained and validated a **YOLO-based object detection model**.
- Implemented an **OCR-based call number recognition pipeline**.
- Developed a **book misplacement detection algorithm** using **spatial coordinates and call number ordering**.
- Integrated real-time video processing using **WebRTC**.
- Improved response latency by optimizing **video frame processing**.

<h2 id="project-methodology">Methodology</h2>

<ol class="methodology-list">
  <li><strong>Data Collection</strong><p>Collected 1,236 book call number label images using a smartphone under various lighting conditions, camera angles, and book arrangements.</p></li>
  <li><strong>Dataset Construction</strong><p>Annotated images using Roboflow and applied data augmentation techniques, including rotation, brightness adjustment, exposure adjustment, and cropping.</p></li>
  <li><strong>Object Detection Model Training</strong><p>Trained and validated a YOLOv11n model for detecting book call number labels.</p></li>
  <li><strong>Optical Character Recognition</strong><p>Integrated OCR with the detected label regions to extract book call number information.</p></li>
  <li><strong>Book Misplacement Detection</strong><p>Grouped detected books into shelf rows using their spatial coordinates and analyzed call number sequences to identify misplaced books.</p></li>
  <li><strong>Real-Time Video Integration</strong><p>Integrated smartphone video streaming and AI analysis results using WebRTC.</p></li>
  <li><strong>Latency Optimization</strong><p>Designed a queue that retains only the latest video frame to reduce processing delays caused by accumulated frames.</p></li>
</ol>

<h2 id="project-results">Results</h2>

**Implementation Summary**

| Component | Result |
| --- | --- |
| Custom Image Dataset | 1,236 Images |
| Object Detection Model | YOLOv11n |
| Video Frame Processing | Latest-Frame Queue |

**Key Outcomes**

- Trained and validated the **YOLOv11n call number label detection model** using the custom image dataset.
- Developed an **automatic book misplacement detection system** using detected labels, shelf positions, and call number order.
- Integrated the system with real-time smartphone video processing using a **latest-frame queue**.