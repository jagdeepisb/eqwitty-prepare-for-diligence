"""Build the offline founder reading edition from canonical Markdown."""
import argparse
import base64
import html
from pathlib import Path
import posixpath
import re
from urllib.parse import urlsplit

import markdown

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAGES = {
    "methodology.md": "method",
    "handbook/commercial.md": "commercial",
    "handbook/operations.md": "operations",
    "handbook/decision-changes.md": "changes",
    "examples/loom-yard.md": "interview",
    "templates/decision-record.md": "workpaper",
    "prompts/review-an-answer.md": "second-reader",
    "tools/README.md": "calculator",
    "research/sources.md": "sources",
    "NOTICE.md": "rights",
}
REPO = "https://github.com/jagdeepisb/eqwitty-prepare-for-diligence"


def data_url(path, media):
    return "data:" + media + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def chapter(path, text, revision):
    def link(match):
        target = html.unescape(match.group(1))
        parts = urlsplit(target)
        if parts.scheme or not parts.path:
            return match.group()
        local = posixpath.normpath(posixpath.join(posixpath.dirname(path), parts.path))
        if local in PAGES or local == "prompts/master.md":
            href = "#" + PAGES.get(local, "prompt")
        else:
            href = (f"{REPO}/blob/{revision}/" if revision else "../") + local
            if parts.fragment:
                href += "#" + parts.fragment
        return 'href="' + html.escape(href, quote=True) + '"'

    body = markdown.markdown(text, extensions=["tables", "fenced_code"])
    body = re.sub(r'href="([^"]+)"', link, body)
    body = re.sub(r"<(/?)h([1-5])>", lambda m: f"<{m[1]}h{int(m[2])+1}>", body)
    return body.replace("<table>", '<div class="table-scroll"><table>').replace("</table>", "</table></div>")


def render(revision=None):
    css = (HERE / "brand.css").read_text()
    banners = ["../assets/banner-dark.svg", "../assets/banner-light.svg"]
    if revision:
        if not re.fullmatch("[0-9a-f]{40}", revision):
            raise ValueError("Portable companion links require a full commit ID")
        for name in ("DMSans-Regular.woff", "SpaceGrotesk-Bold.woff"):
            css = css.replace(name, data_url(HERE / name, "font/woff"))
        banners = [data_url(HERE / x, "image/svg+xml") for x in banners]
    chapters = []
    navigation = []
    for path, anchor in PAGES.items():
        source = (ROOT / path).read_text()
        title = html.escape(source.splitlines()[0].removeprefix("# "))
        navigation.append(f'<li><a href="#{anchor}">{title}</a></li>')
        chapters.append(f'<section id="{anchor}">{chapter(path, source, revision)}</section>')
    prompt = (ROOT / "prompts/master.md").read_text()
    # Supply the exact final newline in the textarea and copy from its value.
    prompt_panel = f'''<section id="prompt"><h2>Copy the master prompt</h2>
<label for="prompt-text">Replace the opening placeholders with your decision and the records you can review privately.</label>
<textarea readonly id="prompt-text" spellcheck="false">{html.escape(prompt)}</textarea>
<button type="button" id="copy">Copy prompt</button> <span class="status" role="status" id="feedback"></span>
<details><summary>Read the formatted prompt</summary>{chapter("prompts/master.md",prompt,revision)}</details></section>'''
    # Keep font attribution available even when the portable edition is read offline.
    notices = "".join("<details><summary>" + name + " font notice</summary><pre>" +
                      html.escape((ROOT / "assets/notices" / (name + "-OFL.txt")).read_text()) +
                      "</pre></details>" for name in ("DMSans", "SpaceGrotesk"))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prepare for Due Diligence · eqwitty.</title><style>{css}</style></head>
<body><a class="skip" href="#contents">Skip to contents</a><main>
<picture><source media="(prefers-color-scheme:dark)" srcset="{banners[0]}"><img src="{banners[1]}" alt="eqwitty. Which claims can you defend?"></picture>
<h1>Prepare for due diligence</h1><p>Choose a decision you need to defend. Trace the claim to its records, rehearse the hardest follow-up and write down what would change your answer.</p>
<nav id="contents" aria-label="Contents"><strong>Contents</strong><ul><li><a href="#prompt">Copy the master prompt</a></li>{''.join(navigation)}</ul></nav>
{prompt_panel}{''.join(chapters)}<footer>Original teaching materials by Eqwitty contributors, CC BY 4.0. Original code under MIT. Eqwitty branding reserved.{notices}</footer></main>
<script>
document.getElementById('copy').addEventListener('click',async()=>{{
 const field=document.getElementById('prompt-text'),feedback=document.getElementById('feedback');
 try{{await navigator.clipboard.writeText(field.value);feedback.textContent='Prompt copied.';}}
 catch{{field.focus();field.select();feedback.textContent='Prompt selected. Use your device’s copy command.';}}
}});
</script></body></html>
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portable-revision", help="Embed fonts and artwork for single-file delivery")
    parser.add_argument("--output", type=Path, default=HERE / "index.html")
    args = parser.parse_args()
    if args.portable_revision and args.output.resolve() == HERE / "index.html":
        parser.error("Choose a separate output for a portable edition")
    args.output.write_text(render(args.portable_revision), encoding="utf-8")
