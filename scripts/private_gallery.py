"""Build a private static gallery from the local catalog. No server or dependencies."""
from html import escape
from pathlib import Path
import argparse
import json


def render(tasks):
    cards = []
    for task in tasks:
        title = escape(str(task.get("title") or "Untitled"))
        category = escape(str(task.get("category") or "Other"))
        level = escape(str(task.get("difficulty") or "Unrated"))
        checks = [label for key, label in (("has_tests", "Tests"), ("has_oracle", "Oracle"),
                  ("has_logs", "Logs")) if task.get(key) is True]
        cards.append(f"<article><small>{category} · {level}</small><h2>{title}</h2>"
                     f"<span>{' / '.join(checks) or 'No checks recorded'}</span></article>")
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'">
<title>Environment catalog</title>
<style>
body{background:#f7f5ef;color:#162b28;font:16px/1.55 system-ui;margin:4vw}
h1{font:clamp(36px,5vw,72px) Georgia;margin:.3em 0}h2{font:23px Georgia;overflow-wrap:anywhere}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,315px),1fr));gap:14px}
article{background:white;border:1px solid #dedcd4;border-radius:12px;padding:22px}
small,span{font-size:13px;color:#216654}input{font:inherit;padding:10px;width:min(95%,480px)}
</style><header>TERMINUS / PRIVATE</header><h1>Environment catalog</h1>
<label>Filter by title, category or check<br><input id="query" type="search"></label>
<p aria-live="polite" id="count"></p><main>""" + "".join(cards) + """</main>
<script>
const q=document.querySelector('#query'), cards=Array.from(document.querySelectorAll('article'));
function filter(){
 const term=q.value.trim().toLowerCase();
 let shown=0;
 for(const card of cards){
  card.hidden=!card.textContent.toLowerCase().includes(term);
  if(!card.hidden)shown++;
 }
 document.querySelector('#count').textContent=shown+' of '+cards.length+' environments';
}
q.addEventListener('input',filter);filter();
</script></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New .html outside the checkout. Keep private.")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.output.resolve().is_relative_to(root) or args.output.suffix.lower() != ".html":
        parser.error("Choose an HTML file outside the repository.")
    with (root / "catalog" / "tasks.jsonl").open(encoding="utf-8") as f:
        result = render(json.loads(line) for line in f if line.strip())
    with args.output.open("x", encoding="utf-8") as f:
        f.write(result)
