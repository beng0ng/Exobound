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
        <div><h3>Company</h3><ul><li><a href="#pilot">Request a pilot</a></li><li><a href="#home">Home</a></li></ul></div>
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
      on: 0.5, off: 0.42, lane: 0.075, line: 0.2, label: 0.6, calm: 0.3,
      quiet: ".hero-copy, .sub-copy", ignore: "#map-demo",
      base: sub ? function () { return 0.64; } : function () { return demo && demo.getAttribute("data-mode") === "candidate" ? 0.44 : 0.3; }
    });
  });
  var close = document.querySelector(".close");
  if (close) {
    caseFlow(close, {
      ink: [255, 255, 255], wait: [232, 160, 74], gain: [69, 201, 160], loss: [232, 160, 74], ground: "#0E0F11",
      on: 0.55, off: 0.5, lane: 0.085, line: 0.24, label: 0.6, calm: 0.26,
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
for f in ('logo-dark.png', 'logo-light.png', 'mark.png'):
    shutil.copy(HERE + '/assets/' + f, OUT + '/assets/' + f)
for f in sorted(os.listdir(HERE + '/assets/fonts')):
    shutil.copy(HERE + '/assets/fonts/' + f, OUT + '/assets/fonts/' + f)
open(OUT + '/assets/site.css', 'w', encoding='utf-8').write(css.replace('url("fonts/', 'url("fonts/'))
script = doc[doc.index('<script>') + 8:doc.rindex('</script>')]
open(OUT + '/assets/site.js', 'w', encoding='utf-8').write(script)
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
    text = text.replace('src="logo-dark.png"', 'src="%sassets/logo-dark.png"' % root).replace('src="logo-light.png"', 'src="%sassets/logo-light.png"' % root)
    return text
def shell_bottom(root): return to_urls(tag_routes(P['CLOSE'].replace('__FOOTER__', footer)).replace('<section class="close" aria-labelledby="pilot-title">', '<section class="close" id="pilot" aria-labelledby="pilot-title">'), root) + P['DIALOG'] + to_urls(tag_routes(P['PALETTE']), root)
def header(root): return to_urls(tag_routes(P['HEADER']), root)
views = dict(zip(ROUTES, [P['HOME'], P['MAP'], P['DIAG'], P['FIX'], P['FRONTIER'], P['MON'], P['HOW'], P['EX'], P['SAFE']]))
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
<meta name="twitter:card" content="summary">
<link rel="icon" href="%sassets/mark.png">
<link rel="preload" href="%sassets/fonts/lexend-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="%sassets/site.css">
</head>
<body>
%s
<main id="main">
%s
</main>
%s
<script src="%sassets/site.js"></script>
</body>
</html>
''' % (title, desc, '<meta name="robots" content="noindex">\n' if noindex else '', canonical, title, desc, root, root, root, header(root), body, shell_bottom(root), root)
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
    open(OUT + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>%s%s</loc></url>\n' % (SITE_URL, path_of(r)) for r in ROUTES) + '</urlset>\n')
else:
    open(OUT + '/robots.txt', 'w').write('User-agent: *\nAllow: /\nDisallow: /src/\n')
open(OUT + '/.nojekyll', 'w').write('')
print('site written to', OUT)
