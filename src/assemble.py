import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B
P = B.parts
new_css = open(HERE + '/new.css', encoding='utf-8').read()
new_js = open(HERE + '/new.js', encoding='utf-8').read()

footer = '''<footer class="footer">
    <div class="wrap">
      <div class="footer-grid cols-4">
        <div class="footer-brand">
          <img src="logo-light.png" alt="ExoBound" width="144" height="24">
          <p>Decision boundary infrastructure for business agents.</p>
        </div>
        <div><h3>Product</h3><ul>%s</ul></div>
        <div><h3>Learn</h3><ul><li><a href="#how-it-works">How it works</a></li><li><a href="#example">Booking example</a></li></ul></div>
        <div><h3>Trust</h3><ul><li><a href="#safeguards">Safeguards</a></li><li><a href="#diagnosis">Evidence rules</a></li></ul></div>
        <div><h3>Company</h3><ul><li><a href="#pilot">Request a pilot</a></li><li><a href="mailto:ben@exobound.com">ben@exobound.com</a></li><li><a href="#home">Home</a></li></ul></div>
      </div>
      <p class="legal">© 2026 ExoBound. Sample figures on this site come from a labeled demo fixture.</p>
    </div>
  </footer>''' % ''.join('<li><a href="#%s">%s</a></li>' % (r, n) for r, i, n, d in B.PRODUCTS)

flow = P['JS_FLOW']
a = flow.index('  var hero = document.querySelector(".hero");')
b = flow.rindex('})();')
flow_init = '''  var demo = document.getElementById("map-demo");
  Array.prototype.forEach.call(document.querySelectorAll(".hero"), function (hero) {
    var sub = hero.classList.contains("hero-sub");
    caseFlow(hero, {
      ink: [14, 15, 17], wait: [154, 79, 6], gain: [10, 116, 88], loss: [154, 79, 6], ground: "#F5F6F3",
      on: 0.26, off: 0.22, lane: 0, line: 0.12, label: 0, calm: 0.12,
      quiet: ".hero-copy, .sub-copy", ignore: "#map-demo",
      base: sub ? function () { return 0.64; } : function () { return demo && demo.getAttribute("data-mode") === "candidate" ? 0.44 : 0.3; }
    });
  });
  var close = document.querySelector(".close");
  if (close) {
    caseFlow(close, {
      ink: [255, 255, 255], wait: [232, 160, 74], gain: [69, 201, 160], loss: [232, 160, 74], ground: "#0E0F11",
      on: 0.3, off: 0.26, lane: 0, line: 0.14, label: 0, calm: 0.12,
      quiet: "h2, .lead, .close-actions, .bring", ignore: null,
      base: function () { return 0.62; }
    });
  }
'''
flow = flow[:a] + flow_init + flow[b:]
g = '      var nw = Math.round(rect.width), nh = Math.round(rect.height);\n      if (nw === w && nh === h) { return; }'
assert flow.count(g) == 1
flow = flow.replace(g, '      var nw = Math.round(rect.width), nh = Math.round(rect.height);\n      if (nw < 2 || nh < 2 || (nw === w && nh === h)) { return; }')

css = P['old_css'] + new_css + '\nh1[tabindex="-1"]:focus { outline: none; }\n'
doc = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ExoBound website</title>
<link rel="icon" href="mark.png">
<style>''' + css + '''</style>
</head>
<body>
''' + P['HEADER'] + '''
<main id="main">
''' + P['HOME'] + P['MAP'] + P['DIAG'] + P['FIX'] + P['FRONTIER'] + P['MON'] + P['HOW'] + P['EX'] + P['SAFE'] + '''
</main>
''' + P['CLOSE'].replace('__FOOTER__', footer) + P['DIALOG'] + P['PALETTE'] + '''
<script>
(function () {
  "use strict";
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

''' + P['JS_PILOT'] + new_js + '  (function () {\n    if (!document.getElementById("map-demo")) { return; }\n' + P['JS_MAP'] + '  })();\n  (function () {\n    if (!document.getElementById("sim")) { return; }\n' + P['JS_SIM'] + '  })();\n' + '''})();

''' + flow + '''
</script>
</body>
</html>
'''
ROUTES = ['home', 'autonomy-map', 'diagnosis', 'fix-and-pr', 'frontier', 'monitoring', 'how-it-works', 'example', 'safeguards']
def tag_routes(text):
    return re.sub(r'href="#(%s)"' % '|'.join(ROUTES), lambda m: 'href="#%s" data-route="%s"' % (m.group(1), m.group(1)), text)
doc = tag_routes(doc)

# ---------- deploy build: one URL per page ----------
import os, shutil, json
SITE_URL = os.environ.get('SITE_URL', '').rstrip('/')
OUT = os.path.normpath(os.path.join(HERE, '..'))
# The site is published from the repository root, so only the generated folders are cleared, never the root itself.
for name in ['assets'] + [r for r in ROUTES if r != 'home']:
    shutil.rmtree(os.path.join(OUT, name), ignore_errors=True)
os.makedirs(OUT + '/assets/fonts')
for f in ('logo-dark.png', 'logo-light.png', 'logo-dark.webp', 'logo-light.webp', 'mark.png', 'apple-touch-icon.png', 'og.png'):
    shutil.copy(HERE + '/assets/' + f, OUT + '/assets/' + f)
for f in sorted(os.listdir(HERE + '/assets/fonts')):
    shutil.copy(HERE + '/assets/fonts/' + f, OUT + '/assets/fonts/' + f)
script = doc[doc.index('<script>') + 8:doc.rindex('</script>')]
# Minify with esbuild when it is installed. The unminified sources stay in src/.
import subprocess
def minify(text, loader):
    exe = shutil.which('esbuild')
    if not exe:
        return text
    r = subprocess.run([exe, '--minify', '--loader=' + loader, '--target=es2017,chrome80,safari13,firefox78'] + (['--legal-comments=none'] if loader == 'js' else []),
                       input=text.encode('utf-8'), capture_output=True, check=True)
    return r.stdout.decode('utf-8')
open(OUT + '/assets/site.css', 'w', encoding='utf-8').write(minify(css, 'css'))
open(OUT + '/assets/site.js', 'w', encoding='utf-8').write(minify(script, 'js'))
META = {
 'home': ('ExoBound | Decision boundary infrastructure for business agents', 'Make your agent do more work correctly. ExoBound finds the handoffs a change can remove, proves it in a sandbox, and ships it as a pull request.'),
 'autonomy-map': ('Autonomy Map | ExoBound', 'An action graph of where your agent completes work and where it hands off, with counts, reasons and links to case evidence.'),
 'diagnosis': ('Handoff diagnosis | ExoBound', 'Every handoff gets one cause, and a cause needs evidence before ExoBound names it.'),
 'fix-and-pr': ('Automatic fix and PR | ExoBound', 'A real patch with its boundary contract and regression cases, opened as a draft pull request.'),
 'frontier': ('Autonomy Frontier | ExoBound', 'Tested candidates compared on correct autonomy, errors, cost and latency. See the best supported choice inside your limits.'),
 'monitoring': ('Monitoring and registry | ExoBound', 'A standing record of why each action is allowed, kept current after release.'),
 'how-it-works': ('How it works | ExoBound', 'Seven steps from connecting your agent to measuring the result, then the loop starts again.'),
 'example': ('Booking example | ExoBound', 'Routine HVAC and plumbing jobs booked without a dispatcher. Try the candidate boundary yourself.'),
 'safeguards': ('Safeguards | ExoBound', 'What ExoBound will not do: approval never merges or deploys, and monitoring never expands permission.'),
}
def path_of(route): return '/' if route == 'home' else '/%s/' % route
# Links are relative to each page, so the same files work at a domain root and under a sub-path.
# root is "./" on the home page, "../" on every other page, and "/" on the 404 page, which can be served at any depth.
def to_urls(text, root):
    text = re.sub(r'href="#(%s)"' % '|'.join(ROUTES), lambda m: 'href="%s"' % (root if m.group(1) == 'home' else root + m.group(1) + '/'), text)
    text = text.replace('src="logo-dark.png"', 'src="%sassets/logo-dark.webp"' % root).replace('src="logo-light.png"', 'src="%sassets/logo-light.webp"' % root)
    return text
def shell_bottom(root): return to_urls(tag_routes(P['CLOSE'].replace('__FOOTER__', footer)).replace('<section class="close" aria-labelledby="pilot-title">', '<section class="close" id="pilot" aria-labelledby="pilot-title">'), root) + P['DIALOG'] + to_urls(tag_routes(P['PALETTE']), root)
def header(root): return to_urls(tag_routes(P['HEADER']), root)
views = dict(zip(ROUTES, [P['HOME'], P['MAP'], P['DIAG'], P['FIX'], P['FRONTIER'], P['MON'], P['HOW'], P['EX'], P['SAFE']]))
import detail as D
def with_detail(route, view):
    if route == 'home':
        anchor = '  <section class="section section-white" aria-labelledby="product-title">'
        assert view.count(anchor) == 1
        view = view.replace(anchor, D.HOME_BOUNDARY + '\n' + anchor)
        end = view.rindex('</div>')
        return view[:end] + D.HOME_PILOT + D.HOME_FAQ_SEC + '\n' + view[end:]
    view = view.replace('<div class="tiles', '<h2 class="sr-only">Key properties</h2><div class="tiles', 1)
    view = view.replace('<div class="panel picker" data-switch>', '<h2 class="sr-only">The four kinds of handoff</h2><div class="panel picker" data-switch>', 1)
    view = view.replace('<div class="panel" data-switch id="steps-demo">', '<h2 class="sr-only">The seven steps</h2><div class="panel" data-switch id="steps-demo">', 1)
    m = re.search(r'\s*<nav class="pager".*?</nav>', view, re.S)
    pager = ''
    if m:
        pager = '\n  <section class="pager-sec"><div class="wrap">%s</div></section>' % m.group(0).strip()
        view = view[:m.start()] + view[m.end():]
    secs = D.DETAIL.get(route, [])
    view = view.replace('<section class="stage">', '<section class="stage" id="demo">', 1)
    items = [('', 'Try the illustration', 'demo')] if 'id="demo"' in view else []
    for sec in secs:
        h = re.search(r'<h2 id="([^"]+)">(.*?)</h2>', sec)
        n = re.search(r'<span class="dnum-n">(\d+)</span>', sec)
        items.append((n.group(1) if n else '', h.group(2), h.group(1)))
    if items:
        toc = '<nav class="onpage" aria-label="On this page"><p class="onpage-h">On this page</p><ol>%s</ol></nav>' % ''.join(
            '<li><a href="#%s"><span class="onpage-n">%s</span><span>%s</span></a></li>' % (i, n or '00', t) for n, t, i in items)
        hs = view.index('<section class="hero hero-sub">')
        he = view.index('</section>', hs)
        cut = view.rindex('</div>', hs, he)
        view = view[:cut] + toc + '\n    ' + view[cut:]
        view = view.replace('<section class="hero hero-sub">', '<section class="hero hero-sub has-toc">', 1)
    end = view.rindex('</div>')
    return view[:end] + ''.join(secs) + pager + '\n' + view[end:]
views = {r: with_detail(r, v) for r, v in views.items()}
def og_image():
    if not SITE_URL:
        return ''
    u = SITE_URL + '/assets/og.png'
    return ('<meta property="og:image" content="%s">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            '<meta property="og:image:alt" content="ExoBound: the same 100 booking cases, 61%% correct for the current agent and 72%% for the tested candidate. Sample figures.">\n'
            '<meta name="twitter:image" content="%s">\n') % (u, u)
def jsonld(route):
    if route != 'home' or not SITE_URL:
        return ''
    org = json.dumps({'@context': 'https://schema.org', '@type': 'Organization', 'name': 'ExoBound', 'url': SITE_URL + '/',
                      'logo': SITE_URL + '/assets/apple-touch-icon.png', 'description': 'Decision boundary infrastructure for business agents.'}, separators=(',', ':'))
    site = json.dumps({'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'ExoBound', 'url': SITE_URL + '/'}, separators=(',', ':'))
    return ''.join('<script type="application/ld+json">%s</script>\n' % j for j in (org, site, D.faq_jsonld()))
def page(route, body, title, desc, root, noindex=False):
    canonical = ('<link rel="canonical" href="%s%s">\n<meta property="og:url" content="%s%s">\n' % (SITE_URL, path_of(route), SITE_URL, path_of(route))) if SITE_URL and route else ''
    return '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
%s%s<meta property="og:type" content="website">
<meta property="og:site_name" content="ExoBound">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%s">
<meta name="twitter:description" content="%s">
%s<meta name="theme-color" content="#F5F6F3">
<link rel="icon" href="%sassets/mark.png">
<link rel="apple-touch-icon" href="%sassets/apple-touch-icon.png">
<link rel="preload" href="%sassets/fonts/lexend-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="%sassets/fonts/ibm-plex-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="%sassets/fonts/ibm-plex-mono-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="%sassets/site.css">
%s</head>
<body>
%s
<main id="main">
%s
</main>
%s
<script src="%sassets/site.js"></script>
</body>
</html>
''' % (title, desc, '<meta name="robots" content="noindex">\n' if noindex else '', canonical, title, desc, title, desc, og_image(), root, root, root, root, root, root, jsonld(route), header(root), body, shell_bottom(root), root)
for route in ROUTES:
    root = './' if route == 'home' else '../'
    body = to_urls(tag_routes(views[route]), root).replace(' hidden>', '>', 1) if route != 'home' else to_urls(tag_routes(views[route]), root)
    d = OUT if route == 'home' else OUT + '/' + route
    os.makedirs(d, exist_ok=True)
    open(d + '/index.html', 'w', encoding='utf-8').write(page(route, body, META[route][0], META[route][1], root))
notfound = '''<div class="view" data-view="not-found" data-title="Page not found">
  <section class="hero hero-sub"><div class="wrap"><div class="sub-copy">
    <p class="crumb"><span>404</span></p>
    <h1 tabindex="-1">This page does not exist</h1>
    <p class="lead">The link may be old. The home page has everything.</p>
    <div class="hero-actions"><a class="btn btn-primary" href="/">Go to the home page</a></div>
  </div></div></section>
</div>'''
open(OUT + '/404.html', 'w', encoding='utf-8').write(page('', notfound, 'Page not found | ExoBound', 'This page does not exist.', '/', noindex=True))
if SITE_URL:
    # GitHub Pages reads the custom domain from this file when publishing from a branch.
    open(OUT + '/CNAME', 'w').write(SITE_URL.split('://', 1)[1] + '\n')
    open(OUT + '/robots.txt', 'w').write('User-agent: *\nAllow: /\nDisallow: /src/\nSitemap: %s/sitemap.xml\n' % SITE_URL)
    open(OUT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (SITE_URL, path_of(r), __import__('datetime').date.today().isoformat()) for r in ROUTES) + '</urlset>\n')
else:
    open(OUT + '/robots.txt', 'w').write('User-agent: *\nAllow: /\nDisallow: /src/\n')
open(OUT + '/.nojekyll', 'w').write('')
print('site written to', OUT)
