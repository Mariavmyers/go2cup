"""Keep generated HTML behind the same consent gates as hand-edited pages."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
def protect_generated_pages():
    for path in ROOT.rglob('*.html'):
        if '.git' in path.parts: continue
        original=path.read_text(errors='replace')
        def gate(match):
            attrs,body=match.group(1),match.group(2)
            if 'application/ld+json' in attrs or 'data-sdgx-category' in attrs: return match.group(0)
            category='analytics' if ('googletagmanager.com/gtag' in attrs or re.search(r"gtag\(['\"](?:js|config)['\"]",body)) else 'affiliates' if any(v in attrs+body for v in ['tp-em.com/','scripts.stay22.com/letmeallez.js']) else None
            if not category: return match.group(0)
            attrs=re.sub(r"\btype\s*=\s*([\"'])[^\"']*\1",'',attrs,flags=re.I)
            return '<script type="text/plain" data-sdgx-category="'+category+'"'+attrs+'>'+body+'</script>'
        updated=re.sub(r'<script\b([^>]*)>(.*?)</script>',gate,original,flags=re.S|re.I)
        if 'data-sdgx-category' in updated and '/assets/sdgx-consent.js' not in updated:
            updated=updated.replace('</body>','<script src="/assets/sdgx-consent.js" defer></script>\n</body>')
        if updated!=original: path.write_text(updated)
if __name__=='__main__': protect_generated_pages()
