#!/usr/bin/env python3
"""Build script — The Library of Alethia static site."""

import os
import re
import mammoth
from html import escape

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STYLE_MAP = """
p[style-name='Heading 1'] => h1
p[style-name='Heading 2'] => h2
p[style-name='Heading 3'] => h3
p[style-name='Heading 4'] => h4
p[style-name='Quote'] => blockquote
p[style-name='Intense Quote'] => blockquote
r[style-name='Strong'] => strong
"""

DOCUMENTS = [
    {
        'id': 'welcome',
        'title': 'Welcome to Alethia',
        'subtitle': 'An introduction to the digital nation',
        'docx': 'Welcome_to_Alethia.docx',
        'pdf': 'pdf/Welcome_to_Alethia.pdf',
        'html': 'welcome.html',
    },
    {
        'id': 'charter',
        'title': 'The Charter of Alethia',
        'subtitle': 'The supreme law of the digital nation',
        'docx': 'Alethia_Charter.docx',
        'pdf': 'pdf/Alethia_Charter.pdf',
        'html': 'charter.html',
    },
    {
        'id': 'civic-guide',
        'title': 'The Civic Guide',
        'subtitle': 'Preparation guide for the Alethian Entrance Examination',
        'docx': 'Alethia_Civic_Guide.docx',
        'pdf': 'pdf/Alethia_Civic_Guide.pdf',
        'html': 'civic-guide.html',
    },
    {
        'id': 'examination',
        'title': 'Entrance Examination',
        'subtitle': 'Official specification and question bank',
        'docx': 'Alethia_Examination.docx',
        'pdf': 'pdf/Alethia_Examination.pdf',
        'html': 'examination.html',
    },
    {
        'id': 'founding-pathway',
        'title': 'The Founding Pathway',
        'subtitle': 'How a digital nation comes into being',
        'docx': 'Alethia_Founding_Pathway.docx',
        'pdf': 'pdf/Alethia_Founding_Pathway.pdf',
        'html': 'founding-pathway.html',
    },
    {
        'id': 'technical-specification',
        'title': 'Technical Specification',
        'subtitle': 'Architecture, protocols, and the path to sovereignty',
        'docx': 'Alethia_Technical_Specification.docx',
        'pdf': 'pdf/Alethia_Technical_Specification.pdf',
        'html': 'technical-specification.html',
    },
    {
        'id': 'credential-specification',
        'title': 'Citizen Credential Specification',
        'subtitle': 'How citizenship is proven without being revealed',
        'docx': 'Alethia_Credential_Specification.docx',
        'pdf': 'pdf/Alethia_Credential_Specification.pdf',
        'html': 'credential-specification.html',
    },
    {
        'id': 'visual-identity-guide',
        'title': 'Visual Identity Guide',
        'subtitle': 'The mark, the pillars, and the standards of Alethia',
        'docx': 'Alethia_Visual_Identity_Guide.docx',
        'pdf': 'pdf/Alethia_Visual_Identity_Guide.pdf',
        'html': 'visual-identity-guide.html',
    },
]


def convert_docx(docx_path):
    """Convert docx to clean HTML fragment, stripping images and cover block."""
    with open(docx_path, 'rb') as f:
        result = mammoth.convert_to_html(f, style_map=STYLE_MAP)

    html = result.value

    # Remove all embedded images (base64 data URIs — the Alethia mark etc.)
    html = re.sub(r'<img[^>]*>', '', html)

    # Remove empty paragraphs left behind
    html = re.sub(r'<p>\s*</p>', '', html)

    # Strip the docx cover block (everything before the first heading)
    match = re.search(r'<h[1-4][\s>]', html)
    if match:
        html = html[match.start():]

    # Strip the docx closing convention at the end: ALETHIA + Truth. Reason. Dignity.
    html = re.sub(
        r'(<p[^>]*>\s*(<strong>)?\s*ALETHIA\s*(</strong>)?\s*</p>\s*)?'
        r'<p[^>]*>\s*(<em>)?\s*Truth[\.\s]+Reason[\.\s]+Dignity\.?\s*(</em>)?\s*</p>\s*$',
        '',
        html,
        flags=re.IGNORECASE,
    )

    return html.strip()


def add_ids_and_toc(html):
    """Add id attributes to headings and return (modified_html, toc_html)."""
    seen_slugs = {}
    headings = []

    def make_slug(text):
        text = re.sub(r'<[^>]+>', '', text)
        slug = re.sub(r'[^\w\s-]', '', text.lower())
        slug = re.sub(r'[\s_]+', '-', slug).strip('-')
        return (slug or 'section')[:60]

    def replace_heading(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        text = re.sub(r'<[^>]+>', '', inner).strip()
        base = make_slug(text)
        if base in seen_slugs:
            seen_slugs[base] += 1
            uid = f'{base}-{seen_slugs[base]}'
        else:
            seen_slugs[base] = 0
            uid = base
        headings.append((tag, uid, text))
        return f'<{tag}{attrs} id="{uid}">{inner}</{tag}>'

    modified = re.sub(
        r'<(h[1-3])([^>]*)>(.*?)</\1>',
        replace_heading,
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )

    if len(headings) < 3:
        return modified, ''

    items = []
    for tag, uid, text in headings:
        items.append(f'<li class="toc-{tag}"><a href="#{uid}">{escape(text)}</a></li>')

    toc = (
        '<nav class="toc" aria-label="Contents">\n'
        '      <p class="toc-title">Contents</p>\n'
        '      <ul class="toc-list">\n        '
        + '\n        '.join(items)
        + '\n      </ul>\n    </nav>'
    )
    return modified, toc


def site_header(active_id=None):
    return '''  <header class="site-header">
    <div class="site-header-inner">
      <a href="index.html"><img src="icon/alethia_mark_reversed.svg" alt="The Alethia Mark" class="site-mark"></a>
      <div class="site-title-block">
        <span class="wordmark">ALETHIA</span>
        <span class="pronunciation">ah &middot; LEE &middot; thee &middot; ah</span>
        <span class="library-title">The Library of Alethia</span>
      </div>
    </div>
    <div class="gold-rule"></div>
  </header>'''


def site_footer():
    return '''  <footer class="site-footer">
    <div class="site-footer-inner">
      <span class="footer-motto">Truth. Reason. Dignity.</span>
    </div>
  </footer>'''


def doc_closing():
    return '''    <div class="doc-closing">
      <img src="icon/alethia_mark.svg" alt="The Alethia Mark">
      <span class="closing-wordmark">ALETHIA</span>
      <span class="closing-motto">Truth. Reason. Dignity.</span>
    </div>'''


def privacy_notice():
    return '''  <div id="privacy-notice" class="privacy-notice" role="note" aria-label="Privacy notice">
    <p><strong>This site does not track you.</strong> No analytics software, no advertising trackers, no cookies, and no other mechanisms that collect or transmit information about your visit are in use. The only information this site can collect is what you choose to provide by expressing interest.</p>
    <button class="privacy-dismiss" id="privacy-dismiss">Understood</button>
  </div>
  <script>
    (function () {
      var notice = document.getElementById('privacy-notice');
      if (localStorage.getItem('alethia_privacy_ok')) { notice.hidden = true; return; }
      document.getElementById('privacy-dismiss').addEventListener('click', function () {
        notice.hidden = true;
        localStorage.setItem('alethia_privacy_ok', '1');
      });
    })();
  </script>'''


def build_doc_page(doc, html_content):
    title = doc['title']
    subtitle = doc['subtitle']
    pdf = doc['pdf']

    pdf_btn = f'<a href="{pdf}" class="btn-secondary" download>&#8659;&nbsp;Download PDF</a>'
    subtitle_html = f'\n          <p class="doc-subtitle">{escape(subtitle)}</p>' if subtitle else ''

    html_content, toc_html = add_ids_and_toc(html_content)
    toc_block = f'\n    {toc_html}\n' if toc_html else ''

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)} | The Library of Alethia</title>
  <link rel="stylesheet" href="style.css">
  <link rel="icon" href="icon/alethia_favicon.svg" type="image/svg+xml">
</head>
<body>
{site_header(doc['id'])}
  <main>
    <div class="doc-header">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <a href="index.html">The Library of Alethia</a>
        <span class="breadcrumb-sep" aria-hidden="true">&#8250;</span>
        <span>{escape(title)}</span>
      </nav>
      <div class="doc-header-row">
        <div class="doc-title-block">
          <h1>{escape(title)}</h1>{subtitle_html}
        </div>
        <div class="doc-actions">
          {pdf_btn}
        </div>
      </div>
    </div>{toc_block}
    <div class="doc-content">
      {html_content}
    </div>
  </main>
{site_footer()}
{privacy_notice()}
</body>
</html>'''


def build_index():
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>The Library of Alethia</title>
  <link rel="stylesheet" href="style.css">
  <link rel="icon" href="icon/alethia_favicon.svg" type="image/svg+xml">
</head>
<body>
{site_header('index')}
  <main>

    <!-- Welcome -->
    <section class="welcome-section" aria-label="Welcome">
      <img src="icon/alethia_mark.svg" alt="The Alethia Mark" class="welcome-mark">
      <div class="welcome-text">
        <h2>Welcome to Alethia</h2>
        <p>Alethia is a digital nation. Not a country in the traditional sense &#8212; it has no territory, no flag, no military. It is a community that exists online, governed by its own constitution, with its own laws, currency, services, and citizens.</p>
        <p>It exists because many of us believe the internet, as it stands, has been built badly. Designed to harvest attention. Engineered to manipulate behaviour. We think there is another way to build a digital space &#8212; and Alethia is our attempt to demonstrate it.</p>
        <p>This is a thought experiment. It may become something more. Everything is here to read.</p>
        <a href="welcome.html" class="read-more">Read the full welcome &#8250;</a>
      </div>
    </section>

    <!-- Charter -->
    <section class="charter-section" aria-labelledby="charter-heading">
      <div class="section-label">The Foundation</div>
      <div class="charter-feature">
        <span class="charter-badge">Supreme Law</span>
        <div class="charter-feature-inner">
          <img src="icon/alethia_mark.svg" alt="" class="charter-mark">
          <div>
            <h2 id="charter-heading">The Charter of Alethia</h2>
            <p class="charter-quote">&#8220;A digital nation founded on reason, truth, and the inviolable dignity of every mind within its borders.&#8221;</p>
            <p>The supreme law of the digital nation. No policy, ruling, or act of the Sovereign Arbiter may contradict it. No amendment may be made except by the will of the citizens themselves. All other Alethian documents derive their authority from this Charter.</p>
            <div class="doc-links">
              <a href="charter.html" class="btn-primary">Read the Charter</a>
              <a href="pdf/Alethia_Charter.pdf" class="btn-secondary" download>&#8659;&nbsp;Download PDF</a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Pathway to Citizenship -->
    <section class="pathway-section" aria-labelledby="pathway-heading">
      <div class="section-label">Pathway to Citizenship</div>
      <p class="pathway-intro">Citizenship in Alethia is earned, not assigned. The pathway is open to any mind willing to engage with it seriously. It begins with the Civic Guide and ends with the Entrance Examination.</p>
      <div class="pathway-grid">
        <div class="pathway-card">
          <div class="pathway-step">Step 1</div>
          <h3>The Civic Guide</h3>
          <p>A free preparation guide covering the reasoning skills and ethical frameworks assessed in the examination. This guide does not contain the answers &#8212; it teaches you how to think. Read it slowly. Argue with it.</p>
          <div class="doc-links">
            <a href="civic-guide.html" class="btn-primary">Read the Guide</a>
            <a href="pdf/Alethia_Civic_Guide.pdf" class="btn-secondary" download>&#8659;&nbsp;PDF</a>
          </div>
        </div>
        <div class="pathway-card">
          <div class="pathway-step">Step 2</div>
          <h3>Entrance Examination</h3>
          <p>50 questions across two pillars: Logical Reasoning and Ethical Reasoning. Pass mark: 70% overall, with a minimum of 60% in each pillar. Free of charge. Unlimited attempts after a 30&#8209;day cooling&#8209;off period.</p>
          <div class="doc-links">
            <a href="examination.html" class="btn-primary">Read the Specification</a>
            <a href="pdf/Alethia_Examination.pdf" class="btn-secondary" download>&#8659;&nbsp;PDF</a>
          </div>
        </div>
      </div>
    </section>

    <!-- What's Next -->
    <section class="whats-next-section" aria-labelledby="whats-next-heading">
      <div class="section-label">What Comes Next</div>
      <div class="whats-next-card">
        <h2 id="whats-next-heading">Alethia is not yet open</h2>
        <p>The infrastructure described in these documents has not yet been built. The entrance examination is not active. There are currently no citizens of Alethia.</p>
        <p>What exists is the vision &#8212; a complete and principled specification for how a digital nation built on truth, reason, and dignity could work. Volunteers continue to plan, design, and lay the foundations. When the systems are ready and the examination opens, Alethia&#8217;s first citizens will come into being. When that day comes, it will be announced here.</p>
        <p class="interest-note">Clicking this button adds one to a counter. No personal details are recorded &#8212; only the number of people who are interested.</p>
        <button class="btn-primary" id="interest-btn">I&#8217;m Interested</button>
      </div>
    </section>

    <!-- Reference Library -->
    <section class="reference-section" aria-labelledby="reference-heading">
      <div class="section-label" id="reference-heading">The Reference Library</div>
      <p class="reference-intro">The following documents provide the detailed technical, legal, and operational foundations of Alethia. Most visitors will not need them on a first reading. They are here for those who want to understand how everything works.</p>
      <div class="reference-grid">
        <div class="reference-card">
          <h3>The Founding Pathway</h3>
          <p>How Alethia is brought into being &#8212; volunteers, funding, phases of growth, and the conditions for each phase to succeed.</p>
          <div class="doc-links">
            <a href="founding-pathway.html" class="btn-primary">Read</a>
            <a href="pdf/Alethia_Founding_Pathway.pdf" class="btn-secondary" download>&#8659;&nbsp;PDF</a>
          </div>
        </div>
        <div class="reference-card">
          <h3>Technical Specification</h3>
          <p>The architecture of Alethia &#8212; how it is built, what protocols it uses, and how the infrastructure evolves toward full sovereignty.</p>
          <div class="doc-links">
            <a href="technical-specification.html" class="btn-primary">Read</a>
            <a href="pdf/Alethia_Technical_Specification.pdf" class="btn-secondary" download>&#8659;&nbsp;PDF</a>
          </div>
        </div>
        <div class="reference-card">
          <h3>Citizen Credential Specification</h3>
          <p>The cryptographic credential system that lets citizens prove their standing within Alethia without disclosing their identity.</p>
          <div class="doc-links">
            <a href="credential-specification.html" class="btn-primary">Read</a>
            <a href="pdf/Alethia_Credential_Specification.pdf" class="btn-secondary" download>&#8659;&nbsp;PDF</a>
          </div>
        </div>
        <div class="reference-card">
          <h3>Visual Identity Guide</h3>
          <p>The visual standards of Alethia &#8212; the mark, the colour palette, typography, and the principles of restraint and clarity.</p>
          <div class="doc-links">
            <a href="visual-identity-guide.html" class="btn-primary">Read</a>
            <a href="pdf/Alethia_Visual_Identity_Guide.pdf" class="btn-secondary" download>&#8659;&nbsp;PDF</a>
          </div>
        </div>
      </div>
    </section>

  </main>

  <!-- Interest modal -->
  <div id="interest-modal" class="modal-overlay" hidden role="dialog" aria-modal="true" aria-labelledby="modal-title">
    <div class="modal">
      <button class="modal-close-x" id="modal-close" aria-label="Close">&#215;</button>
      <h2 id="modal-title">Your interest has been noted</h2>
      <p class="modal-thanks">Thank you. You have been counted among those who want to see Alethia come into being.</p>

      <div class="modal-notify-section">
        <p class="modal-notify-offer">If you would like a single notification when the examination opens, you can leave your email address below. We will contact you once and then delete it &#8212; nothing else, ever.</p>
        <form id="notify-form" novalidate>
          <label for="interest-email" class="form-label">Email address <span class="form-optional">(optional)</span></label>
          <input type="email" id="interest-email" name="email" class="form-input"
                 placeholder="you@example.com" autocomplete="email">
          <button type="submit" class="btn-secondary notify-btn">Notify me when it opens</button>
        </form>
        <p id="notify-success" class="notify-success" hidden>We will let you know when the time comes.</p>
      </div>

      <div class="modal-close-row">
        <button class="btn-primary" id="modal-close-btn">Close</button>
      </div>
    </div>
  </div>

  <script>
    (function () {{
      var btn        = document.getElementById('interest-btn');
      var modal      = document.getElementById('interest-modal');
      var notifyForm = document.getElementById('notify-form');
      var notifyOk   = document.getElementById('notify-success');

      function openModal() {{
        modal.hidden = false;
        document.body.style.overflow = 'hidden';
        document.getElementById('modal-close').focus();
      }}

      function closeModal() {{
        modal.hidden = true;
        document.body.style.overflow = '';
        btn.focus();
      }}

      /* Record interest immediately on click, then show the thank-you modal. */
      btn.addEventListener('click', function () {{
        fetch('/interest', {{ method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: '{{}}' }})
          .catch(function () {{}});
        openModal();
      }});

      document.getElementById('modal-close').addEventListener('click', closeModal);
      document.getElementById('modal-close-btn').addEventListener('click', closeModal);

      modal.addEventListener('click', function (e) {{
        if (e.target === modal) closeModal();
      }});

      document.addEventListener('keydown', function (e) {{
        if (e.key === 'Escape' && !modal.hidden) closeModal();
      }});

      /* Optional email notification — separate from the interest count. */
      notifyForm.addEventListener('submit', function (e) {{
        e.preventDefault();
        var email = document.getElementById('interest-email').value.trim();
        if (!email) return;
        fetch('/interest/notify', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{ email: email }})
        }})
          .then(function () {{ notifyForm.hidden = true; notifyOk.hidden = false; }})
          .catch(function () {{ notifyForm.hidden = true; notifyOk.hidden = false; }});
      }});
    }})();
  </script>

{site_footer()}
{privacy_notice()}
</body>
</html>'''


def main():
    os.chdir(BASE_DIR)

    for doc in DOCUMENTS:
        docx_path = os.path.join(BASE_DIR, doc['docx'])
        print(f"Converting {doc['docx']}...")
        html_content = convert_docx(docx_path)

        page = build_doc_page(doc, html_content)
        out_path = os.path.join(BASE_DIR, doc['html'])
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(page)
        print(f"  → {doc['html']}")

    print("Building index.html...")
    with open(os.path.join(BASE_DIR, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(build_index())
    print("  → index.html")

    print("\nDone. Open index.html to view the site.")


if __name__ == '__main__':
    main()
