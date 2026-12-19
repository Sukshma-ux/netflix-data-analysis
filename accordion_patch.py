"""
Rewrites dist-block and rel-block elements in netflix_story.html
to use a click-to-expand accordion pattern.
Also replaces the JS block to add the toggle() function.
"""
import re

PATH = r"c:\IBM project\netflix_story.html"

with open(PATH, 'r', encoding='utf-8') as f:
    html = f.read()

# ── 1. WRAP dist-blocks ────────────────────────────────────────────────────
# Pattern: <div class="dist-block"> ... </div>
# We need to inject a .dist-header (clickable) and wrap the body in .dist-body

def wrap_dist_block(m):
    inner = m.group(1)

    # Extract the h3 title line
    h3_match = re.search(r'<h3 class="dist-title">(.*?)</h3>', inner, re.DOTALL)
    if not h3_match:
        return m.group(0)
    h3_content = h3_match.group(1)

    # Determine if numerical or categorical from the h3 text
    is_numerical = '— Numerical' in h3_content
    tag_class = 'dist-num-tag' if is_numerical else 'dist-cat-tag'
    tag_label = 'Numerical' if is_numerical else 'Categorical'

    # Clean the title: remove the " — Numerical/Categorical" span
    clean_title = re.sub(r'\s*<span[^>]*>.*?</span>', '', h3_content).strip()

    # Body = everything after the h3 line
    body = inner[h3_match.end():].strip()

    header = (
        f'<div class="dist-header" onclick="toggleBlock(this)">'
        f'<span class="dist-title">{clean_title}</span>'
        f'<span class="dist-type-tag {tag_class}">{tag_label}</span>'
        f'<span class="dist-arrow">&#9660;</span>'
        f'</div>'
    )
    result = (
        f'<div class="dist-block">\n'
        f'  {header}\n'
        f'  <div class="dist-body">\n'
        f'    {body}\n'
        f'  </div>\n'
        f'</div>'
    )
    return result

html = re.sub(
    r'<div class="dist-block">\s*(.*?)\s*</div>(?=\s*(?:<div class="dist-block">|</section>))',
    wrap_dist_block,
    html,
    flags=re.DOTALL
)

# ── 2. WRAP rel-blocks ─────────────────────────────────────────────────────
def wrap_rel_block(m):
    inner = m.group(1)

    # Extract header div content
    hdr_match = re.search(
        r'<div class="rel-block-header">(.*?)</div>',
        inner, re.DOTALL
    )
    if not hdr_match:
        return m.group(0)
    hdr_content = hdr_match.group(1)

    # Extract title text and kind badge
    title_match = re.search(r'<span class="rel-title">(.*?)</span>', hdr_content, re.DOTALL)
    kind_match  = re.search(r'<span class="rel-kind">(.*?)</span>',  hdr_content, re.DOTALL)

    title_text = title_match.group(1).strip() if title_match else ''
    kind_text  = kind_match.group(1).strip()  if kind_match  else ''

    # Body = everything after the header div
    body = inner[hdr_match.end():].strip()

    header = (
        f'<div class="rel-header" onclick="toggleBlock(this)">'
        f'<span class="rel-title">{title_text}</span>'
        f'<span class="rel-kind">{kind_text}</span>'
        f'<span class="rel-arrow">&#9660;</span>'
        f'</div>'
    )
    result = (
        f'<div class="rel-block">\n'
        f'  {header}\n'
        f'  <div class="rel-body">\n'
        f'    {body}\n'
        f'  </div>\n'
        f'</div>'
    )
    return result

html = re.sub(
    r'<div class="rel-block">\s*(.*?)\s*</div>(?=\s*(?:<div class="rel-block">|<div class="rel-group-title">|</section>))',
    wrap_rel_block,
    html,
    flags=re.DOTALL
)

# ── 3. INJECT toggleBlock JS + open-first-of-each-group logic ─────────────
toggle_js = """
function toggleBlock(header) {
  var block = header.parentElement;
  block.classList.toggle('open');
}
// Open the first dist-block and first rel-block automatically on section show
function openFirstInSection(sectionId) {
  var sec = document.getElementById(sectionId);
  if (!sec) return;
  var first = sec.querySelector('.dist-block,.rel-block');
  if (first && !first.classList.contains('open')) first.classList.add('open');
}
"""

# Append inside existing <script> block
html = html.replace(
    'function activate(el) {',
    toggle_js + '\nfunction activate(el) {'
)

# After activate() shows a section, also open its first block
html = html.replace(
    "document.getElementById(target).classList.add('active');\n  document.querySelector('.center').scrollTop = 0;",
    "document.getElementById(target).classList.add('active');\n  document.querySelector('.center').scrollTop = 0;\n  openFirstInSection(target);"
)

# Also open first block of the default section on page load
html = html.replace(
    "document.querySelector('.nav-link').classList.add('active');",
    "document.querySelector('.nav-link').classList.add('active');\n  openFirstInSection('about');"
)

with open(PATH, 'w', encoding='utf-8') as f:
    f.write(html)

print("Done. File updated.")
