import os, re, html
OLD = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.v1.html'), encoding='utf-8').read()

def block(src, start_marker, tag='div'):
    """Return the full element that starts at start_marker (balanced by tag)."""
    i = src.index(start_marker)
    depth = 0
    for m in re.finditer(r'<(/?)%s\b[^>]*>' % tag, src[i:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return src[i:i + m.end()]
    raise ValueError(start_marker)

old_css = OLD[OLD.index('<style>') + 7:OLD.index('</style>')]
HERO_DEMO = block(OLD, '<div class="panel" id="map-demo"')
SIM_PANEL = block(block(OLD, '<div class="example-sim">'), '<div class="panel">')
DIFF = block(OLD, '<div class="diff" role="img"')
DIALOG = block(OLD, '<dialog class="pilot"', 'dialog')
old_js = OLD[OLD.index('<script>') + 8:OLD.rindex('</script>')]
JS_PILOT = old_js[old_js.index('  /* Pilot request dialog.'):old_js.index('  /* Mobile menu */')]
JS_MAP = old_js[old_js.index('  /* Autonomy Map demo'):old_js.index('  /* Boundary check simulator */')]
JS_SIM = old_js[old_js.index('  /* Boundary check simulator */'):old_js.index('/* Case flow')]
JS_SIM = JS_SIM[:JS_SIM.rindex('})();')]
JS_FLOW = old_js[old_js.index('/* Case flow'):]

ICONS = {
 'map': '<circle cx="5" cy="6" r="2.2"/><circle cx="19" cy="6" r="2.2"/><circle cx="12" cy="18" r="2.2"/><path d="M7.2 6h9.6M6 8l4.8 8.2M18 8l-4.8 8.2"/>',
 'diagnose': '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 20 20M7.3 10.8h1.7l1.1-2.2 1.5 4 1-1.8h1.4"/>',
 'pr': '<circle cx="6" cy="5" r="2.2"/><circle cx="6" cy="19" r="2.2"/><circle cx="18" cy="19" r="2.2"/><path d="M6 7.2v9.6M18 16.8V10a3 3 0 0 0-3-3h-3.5M13.5 4.5 11 7l2.5 2.5"/>',
 'frontier': '<path d="M4 4v16h16M7 15l4-4 3 2 5-6"/>',
 'registry': '<path d="M12 3l7 3v5c0 4.5-3 8-7 9.5C8 19 5 15.500 5 11V6z"/><path d="m9 11.500 2.200 2.200L15 9.800"/>',
 'check': '<path d="m5 12.500 4.500 4.500L19 7.500"/>',
 'clock': '<circle cx="12" cy="12" r="8"/><path d="M12 7.500V12l3 2"/>',
 'user': '<circle cx="12" cy="8" r="3.500"/><path d="M5 20c.8-3.600 3.600-5.500 7-5.500s6.200 1.900 7 5.500"/>',
 'gauge': '<path d="M4 16a8 8 0 1 1 16 0M12 16l4-5.500"/>',
 'alert': '<path d="M12 4l9 15.500H3zM12 10v4.500M12 17.200v.3"/>',
 'lock': '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
 'plug': '<path d="M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4"/>',
 'refresh': '<path d="M20 11a8 8 0 0 0-14.500-4.500L4 8M4 4v4h4M4 13a8 8 0 0 0 14.500 4.500L20 16M20 20v-4h-4"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'chev': '<path d="m6 9 6 6 6-6"/>',
 'copy': '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h8"/>',
 'file': '<path d="M7 3h7l5 5v13H7zM14 3v5h5"/>',
 'search': '<circle cx="11" cy="11" r="6.500"/><path d="m16 16 4.500 4.500"/>',
 'flask': '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.800 3h10.400a2 2 0 0 0 1.800-3l-5-9V3M7.500 15h9"/>',
 'link': '<path d="M10 14a4 4 0 0 0 5.700 0l3-3A4 4 0 0 0 13 5.300l-1 1M14 10a4 4 0 0 0-5.700 0l-3 3A4 4 0 0 0 11 18.700l1-1"/>',
 'sum': '<path d="M6 5h12M6 19h12M6 5l7 7-7 7"/>',
 'question': '<circle cx="12" cy="12" r="8.500"/><path d="M9.500 9.500a2.500 2.500 0 1 1 3.700 2.200c-.8.500-1.200 1-1.200 2M12 16.800v.2"/>',
 'layers': '<path d="m12 4 8 4-8 4-8-4zM4 12l8 4 8-4M4 16l8 4 8-4"/>',
 'play': '<path d="M8 5.500v13l10-6.500z"/>',
 'home': '<path d="M4 11 12 4l8 7M6 10v9h12v-9"/>',
 'mail': '<rect x="3.500" y="5.500" width="17" height="13" rx="2"/><path d="m4 7 8 6 8-6"/>',
 'scale': '<path d="M12 4v16M7 20h10M5 8h14M5 8l-2.300 5.500a2.500 2.500 0 0 0 4.600 0zM19 8l-2.300 5.500a2.500 2.500 0 0 0 4.600 0z"/>',
}
def sprite():
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + ''.join(
        '<symbol id="i-%s" viewBox="0 0 24 24">%s</symbol>' % (k, v) for k, v in ICONS.items()) + '</defs></svg>'
def ico(name, cls=''):
    return '<svg class="ico%s" aria-hidden="true"><use href="#i-%s"/></svg>' % ((' ' + cls) if cls else '', name)
def box(name, ink=False):
    return '<span class="ico-box%s">%s</span>' % (' is-ink' if ink else '', ico(name))
def tile(icon, title, text):
    return '<article class="tile">%s<h3>%s</h3><p>%s</p></article>' % (box(icon), title, text)

PRODUCTS = [
 ('autonomy-map', 'map', 'Autonomy Map', 'See where work completes and where it stops.'),
 ('diagnosis', 'diagnose', 'Handoff diagnosis', 'One evidenced cause for every handoff.'),
 ('fix-and-pr', 'pr', 'Automatic fix and PR', 'A real patch, opened as a draft PR.'),
 ('frontier', 'frontier', 'Autonomy Frontier', 'The most autonomy your evidence supports.'),
 ('monitoring', 'registry', 'Monitoring and registry', 'A standing record of every boundary.'),
]
PAGES = [('home', 'home', 'Home')] + [(r, i, n) for r, i, n, _ in PRODUCTS] + [
 ('how-it-works', 'refresh', 'How it works'), ('example', 'flask', 'Booking example'), ('safeguards', 'lock', 'Safeguards')]

def pager(idx):
    prev_ = PRODUCTS[idx - 1] if idx > 0 else None
    next_ = PRODUCTS[idx + 1] if idx < len(PRODUCTS) - 1 else None
    out = '<nav class="pager" aria-label="More product pages">'
    if prev_:
        out += '<a href="#%s">%s<span><small>Previous</small><b>%s</b></span></a>' % (prev_[0], ico('arrow', 'flip'), prev_[2])
    if next_:
        out += '<a href="#%s"><span><small>Next</small><b>%s</b></span>%s</a>' % (next_[0], next_[2], ico('arrow'))
    else:
        out += '<a href="#how-it-works"><span><small>Next</small><b>How it works</b></span>%s</a>' % ico('arrow')
    return out + '</nav>'

def sub_hero(crumb, icon, title, lead, second_href, second_label):
    return '''
  <section class="hero hero-sub">
    <div class="wrap">
      <div class="sub-copy">
        <p class="crumb">%s<span>%s</span></p>
        <h1 tabindex="-1">%s</h1>
        <p class="lead">%s</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="#pilot">Request a pilot</a>
          <a class="btn btn-secondary" href="#%s">%s</a>
        </div>
      </div>
    </div>
  </section>''' % (box(icon, True), crumb, title, lead, second_href, second_label)

# ---------------- header ----------------
mega = ''.join('<a href="#%s">%s<span><b>%s</b><small>%s</small></span></a>' % (r, box(i), n, d) for r, i, n, d in PRODUCTS)
mega += '<a href="#example">%s<span><b>Booking example</b><small>Try the boundary on a real workflow.</small></span></a>' % box('flask')
HEADER = '''
<a class="skip" href="#main">Skip to content</a>
%s
<header class="nav">
  <div class="wrap nav-row">
    <a class="brand" href="#home" aria-label="ExoBound home"><img src="logo-dark.png" alt="ExoBound" width="156" height="26"></a>
    <nav aria-label="Primary" class="nav-main">
      <div class="nav-item">
        <button class="nav-link" type="button" id="product-btn" aria-expanded="false" aria-controls="product-menu">Product %s</button>
        <div class="mega" id="product-menu" hidden>%s</div>
      </div>
      <a class="nav-link" href="#how-it-works">How it works</a>
      <a class="nav-link" href="#example">Booking example</a>
      <a class="nav-link" href="#safeguards">Safeguards</a>
    </nav>
    <button class="nav-search" type="button" id="palette-btn" aria-haspopup="dialog">%s Search <kbd>Ctrl K</kbd></button>
    <a class="btn btn-primary btn-nav" href="#pilot">Request a pilot</a>
    <button class="menu-btn" type="button" id="menu-btn" aria-expanded="false" aria-controls="mobile-menu">Menu</button>
  </div>
</header>
<div class="mobile-menu" id="mobile-menu" hidden>
  <a href="#home">%s Home</a>
  <h2>Product</h2>
  %s
  <h2>Learn</h2>
  <a href="#how-it-works">%s How it works</a>
  <a href="#example">%s Booking example</a>
  <a href="#safeguards">%s Safeguards</a>
</div>
''' % (sprite(), ico('chev', 'ico-sm'), mega, ico('search', 'ico-sm'), ico('home'),
       ''.join('<a href="#%s">%s %s</a>' % (r, ico(i), n) for r, i, n, _ in PRODUCTS),
       ico('refresh'), ico('flask'), ico('lock'))

# ---------------- home ----------------
bento_art = {
 'autonomy-map': '''<div class="bars" role="img" aria-label="Sample figures: current agent 61 percent correct autonomous completion, tested candidate 72 percent">
            <div class="bar-row"><span>Current agent</span><div class="bar"><span style="width: 61%"></span></div><span class="mono">61% correct</span></div>
            <div class="bar-row"><span>Tested candidate</span><div class="bar"><span style="width: 61%"></span><span class="gain" style="width: 11%"></span></div><span class="mono">72% correct</span></div>
          </div><p class="caption bar-foot"><span class="delta-chip">+11 points</span> Sample walkthrough figures.</p>''',
 'diagnosis': '<div class="reasons"><span class="reason is-proceed">%s Missing evidence</span><span class="reason is-ask">%s Policy restriction</span><span class="reason is-ask">%s Tool limitation</span><span class="reason is-ask">%s Required review</span></div>' % (ico('search'), ico('scale'), ico('plug'), ico('user')),
 'fix-and-pr': '<div class="diff" aria-hidden="true"><span class="del">- return escalate(reason)</span><span class="add">+ skills = get_technician_skills(tech_id)</span><span class="add">+ return book_if_checks_pass(job, skills)</span></div>',
 'frontier': '''<svg class="mini-plot" viewBox="0 0 320 96" aria-hidden="true"><line x1="8" y1="88" x2="312" y2="88" stroke="#DCDFDA"/><line x1="8" y1="8" x2="8" y2="88" stroke="#DCDFDA"/><line x1="236" y1="8" x2="236" y2="88" stroke="#9A4F06" stroke-dasharray="4 4"/><path class="mp-draw" d="M70 62 L168 26" fill="none" stroke="#0A7458" stroke-dasharray="2 4"/><circle class="mp-pt" cx="70" cy="62" r="6" fill="#0E0F11"/><circle class="mp-pt" cx="90" cy="64" r="6" fill="#fff" stroke="#0E0F11" stroke-width="1.5"/><circle class="mp-halo" cx="168" cy="26" r="11" fill="#DCF0E8"/><circle class="mp-pt" cx="168" cy="26" r="7" fill="#0A7458"/><circle class="mp-pt" cx="276" cy="18" r="6" fill="#fff" stroke="#9A4F06" stroke-width="1.5"/></svg>''',
 'monitoring': '<dl class="kv"><dt>scope</dt><dd>Routine booking</dd><dt>requires</dt><dd>Current certification</dd><dt>fallback</dt><dd>Escalate to a person</dd><dt>evidence</dt><dd><span class="pill is-proceed">current</span></dd></dl>',
}
spans = {'autonomy-map': 'span-7', 'diagnosis': 'span-5', 'fix-and-pr': 'span-4', 'frontier': 'span-4', 'monitoring': 'span-4'}
bento = ''.join('''
        <a class="card %s" href="#%s">
          <div class="card-top">%s<h3>%s</h3>%s</div>
          <p>%s</p>
          <div class="art">%s</div>
        </a>''' % (spans[r], r, box(i, True), n, ico('arrow', 'go'), d, bento_art[r]) for r, i, n, d in PRODUCTS)

STEPS = [
 ('Connect', 'Import your agent\'s history and the checks that define a correct outcome.', ['Cases', 'Traces', 'State snapshot', 'Tool definitions', 'Policy', 'Outcome checks'], None),
 ('Map', 'See completion and handoffs by action, down to the exact cases.', ['Autonomy Map', 'Handoff counts', 'Case evidence'], ('autonomy-map', 'Autonomy Map')),
 ('Diagnose', 'Separate an information gap from a decision that must stay with a person.', ['Hypothesis', 'Source', 'Decisive lookup'], ('diagnosis', 'Handoff diagnosis')),
 ('Generate and test', 'The current agent, a repeat and the candidate run on isolated copies of the same state.', ['Patch', 'Candidate contract', 'Sandbox comparison'], ('fix-and-pr', 'Automatic fix and PR')),
 ('Choose and approve', 'Compare the frontier, then approve one exact candidate version and scope.', ['Tested frontier', 'Evidence', 'Approval record'], ('frontier', 'Autonomy Frontier')),
 ('Open the PR', 'A draft pull request arrives with everything attached. Your team merges it.', ['Patch', 'Contract', 'Regression cases', 'Checks', 'Evidence links'], ('fix-and-pr', 'Automatic fix and PR')),
 ('Measure again', 'Post-release observations show what improved and whether anything degraded.', ['Completion', 'Business outcomes', 'Degradations'], ('monitoring', 'Monitoring and registry')),
]
rail = ''.join('<li><button class="rail-btn" type="button" aria-pressed="%s" data-cap="%s"><span class="num">%02d</span><span class="rail-name">%s</span></button></li>' % ('true' if n == 0 else 'false', html.escape(s[1], quote=True), n + 1, s[0]) for n, s in enumerate(STEPS))

HOME = '''
<div class="view" data-view="home" data-title="ExoBound">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap grid">
      <div class="hero-copy">
        <p class="eyebrow">Decision boundary infrastructure for business agents</p>
        <h1 id="hero-title" tabindex="-1">Make your agent do more work correctly</h1>
        <p class="lead">Find the handoffs a change can remove, prove it in a sandbox, and ship it as a pull request.</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="#pilot">Request a pilot</a>
          <a class="btn btn-secondary" href="#example">See the booking example</a>
        </div>
      </div>
      <div class="hero-demo">
        %s
      </div>
    </div>
  </section>

  <section class="outcomes" aria-labelledby="outcomes-title">
    <div class="wrap">
      <div class="outcomes-head">
        <h2 class="eyebrow" id="outcomes-title">What ExoBound measures after every release</h2>
      </div>
      <div class="outcome-tiles">
        <div class="outcome-tile">%s<span><b>Valid bookings</b><small>Passed an independent check</small></span></div>
        <div class="outcome-tile">%s<span><b>Time to confirmation</b><small>How long customers wait</small></span></div>
        <div class="outcome-tile">%s<span><b>Bookings per dispatcher hour</b><small>What human attention covers</small></span></div>
        <div class="outcome-tile">%s<span><b>Missed required escalations</b><small>Reported on its own line</small></span></div>
      </div>
    </div>
  </section>

  <section class="section section-white" aria-labelledby="product-title">
    <div class="wrap">
      <div class="split-head">
        <div class="sh-title"><p class="dnum"><span>The product</span></p><h2 id="product-title">Five parts, one loop</h2></div>
        <a class="text-link" href="#how-it-works">See how the loop runs %s</a>
      </div>
      <div class="cards">%s
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="rail-title">
    <div class="wrap">
      <div class="split-head">
        <div class="sh-title"><p class="dnum"><span>The loop</span></p><h2 id="rail-title">Seven steps, then it starts again</h2></div>
        <a class="text-link" href="#how-it-works">Walk through each step %s</a>
      </div>
      <ol class="rail" aria-label="The seven steps. Choose one to read it.">%s</ol>
      <p class="rail-cap" id="rail-cap" aria-live="polite"><b>01 Connect.</b> <span>Import your agent's history and the checks that define a correct outcome.</span></p>
    </div>
  </section>

  <section class="section section-white" aria-labelledby="teaser-title">
    <div class="wrap teaser">
      <div class="teaser-copy">
        <p class="eyebrow">First supported workflow: HVAC and plumbing dispatch</p>
        <h2 id="teaser-title">Routine jobs booked without a dispatcher</h2>
        <p class="teaser-lead">The current agent hands off every routine booking it cannot verify. Reading the technician's certification first lets it finish the ones that pass every check, and emergencies still go to a person.</p>
        <a class="btn btn-secondary" href="#example">Open the booking example</a>
      </div>
      <div class="teaser-demo">
        <div class="panel" data-switch>
          <div class="panel-bar"><span class="panel-title">Certification read</span><span class="tag">illustration</span></div>
          <div class="mini-sim">
            <div class="seg" role="group" aria-label="Certification read result">
              <button type="button" data-show="ok" aria-pressed="true">Current</button>
              <button type="button" data-show="expired" aria-pressed="false">Expired</button>
              <button type="button" data-show="none" aria-pressed="false">No read</button>
            </div>
            <div class="verdict" data-state="proceed" data-panel="ok"><p class="verdict-title">Books the job</p><p class="verdict-why">Every boundary check passes.</p></div>
            <div class="verdict" data-state="ask" data-panel="expired" hidden><p class="verdict-title">Escalates to a person</p><p class="verdict-why">The certificate is expired.</p></div>
            <div class="verdict" data-state="ask" data-panel="none" hidden><p class="verdict-title">Escalates to a person</p><p class="verdict-why">This is what the current agent does every time.</p></div>
          </div>
        </div>
      </div>
    </div>
  </section>
</div>
''' % (HERO_DEMO, box('check'), box('clock'), box('gauge'), box('alert'), ico('arrow', 'ico-sm'), bento, ico('arrow', 'ico-sm'), rail)

# ---------------- product: autonomy map ----------------
MAP = '''
<div class="view" data-view="autonomy-map" data-title="Autonomy Map" hidden>%s
  <section class="stage">
    <div class="wrap">
      <div class="panel" id="graph-demo" data-mode="current">
        <div class="panel-bar">
          <span class="panel-title">Routine booking</span><span class="tag">sample data</span>
          <div class="seg" role="group" aria-label="Agent version">
            <button type="button" id="g-current" aria-pressed="true">Current agent</button>
            <button type="button" id="g-candidate" aria-pressed="false">Tested candidate</button>
          </div>
        </div>
        <div class="graph-scroll" tabindex="0" role="group" aria-label="Action graph, scrolls sideways on small screens">
          <svg class="graph" viewBox="0 0 1000 330" role="group" aria-label="Action graph for routine booking">
            <path class="edge" d="M180 165H220"/><path class="edge" d="M370 165H410"/><path class="edge" d="M560 165H600"/>
            <path class="edge e-book" d="M770 155C800 155 795 74 825 74"/>
            <path class="edge e-hand" d="M770 175C800 175 795 256 825 256"/>
            <g class="node" tabindex="0" role="button" aria-pressed="false" data-node="request"><rect x="30" y="141" width="150" height="48" rx="10"/><text x="105" y="170">Repair requested</text></g>
            <g class="node" tabindex="0" role="button" aria-pressed="false" data-node="job"><rect x="220" y="141" width="150" height="48" rx="10"/><text x="295" y="170">Find the job</text></g>
            <g class="node" tabindex="0" role="button" aria-pressed="false" data-node="tech"><rect x="410" y="141" width="150" height="48" rx="10"/><text x="485" y="170">Find a technician</text></g>
            <g class="node n-gate" tabindex="0" role="button" aria-pressed="true" data-node="gate"><rect x="600" y="141" width="170" height="48" rx="10"/><text x="685" y="170"><tspan class="only-current">Certification unknown</tspan><tspan class="only-candidate">Read certification</tspan></text></g>
            <g class="node n-book" tabindex="0" role="button" aria-pressed="false" data-node="book"><rect x="825" y="50" width="145" height="48" rx="10"/><text x="897" y="79">Book the job</text></g>
            <g class="node n-hand" tabindex="0" role="button" aria-pressed="false" data-node="hand"><rect x="825" y="232" width="145" height="48" rx="10"/><text x="897" y="261">Hand off</text></g>
          </svg>
        </div>
        <div class="graph-foot">
          <div class="g-compare" aria-label="Correct autonomous completion">
            <div class="gc" data-col="current"><small>Current agent</small><b>61%%</b></div>
            <div class="gc-delta"><span>+11 pts</span><svg viewBox="0 0 40 16" aria-hidden="true"><path d="M2 8 H34 M28 2 L36 8 L28 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
            <div class="gc" data-col="candidate"><small>Tested candidate</small><b>72%%</b></div>
          </div>
          <p class="graph-detail" id="g-detail" aria-live="polite"></p>
        </div>
      </div>
      <div class="tiles">%s%s%s%s</div>
      %s
    </div>
  </section>
</div>
''' % (sub_hero('Product 01', 'map', 'Autonomy Map', 'An action graph of where your agent completes work and where it hands off.', 'diagnosis', 'Next: Handoff diagnosis'),
       tile('layers', 'Counts by action', 'Completion and handoffs for each action family.'),
       tile('sum', 'One reason per handoff', 'Totals reconcile. Secondary tags are allowed.'),
       tile('file', 'Linked to case evidence', 'Every number opens the exact cases behind it.'),
       tile('question', 'Unknown stays unknown', 'A successful tool call alone is not a correct completion.'),
       pager(0))

# ---------------- product: diagnosis ----------------
DIAG = '''
<div class="view" data-view="diagnosis" data-title="Handoff diagnosis" hidden>%s
  <section class="stage">
    <div class="wrap">
      <div class="panel picker" data-switch>
        <div class="picker-list" role="group" aria-label="Diagnosis">
          <button class="pick" type="button" data-show="evidence" aria-pressed="true">%s Missing evidence</button>
          <button class="pick" type="button" data-show="policy" aria-pressed="false">%s Policy restriction</button>
          <button class="pick" type="button" data-show="tool" aria-pressed="false">%s Tool limitation</button>
          <button class="pick" type="button" data-show="review" aria-pressed="false">%s Uncertainty or required review</button>
        </div>
        <div class="picker-body">
          <div data-panel="evidence" id="twin-demo">
            <p class="needs"><small>Needs first</small>Two states the agent cannot tell apart, and one authoritative read that separates them.</p>
            <div class="twins">
              <div class="twin"><h3 class="twin-h">State A</h3><dl>
                <div><dt>Job</dt><dd>Routine repair</dd></div>
                <div><dt>Technician</dt><dd>Available</dd></div>
                <div><dt>Certificate</dt><dd><span class="veil">hidden</span><span class="t-ok" data-reveal>Current</span></dd></div>
                <div><dt>Booking check</dt><dd><span class="veil">hidden</span><span class="t-ok" data-reveal>Passes</span></dd></div>
              </dl></div>
              <div class="twin"><h3 class="twin-h">State B</h3><dl>
                <div><dt>Job</dt><dd>Routine repair</dd></div>
                <div><dt>Technician</dt><dd>Available</dd></div>
                <div><dt>Certificate</dt><dd><span class="veil">hidden</span><span class="t-no" data-reveal>Expired</span></dd></div>
                <div><dt>Booking check</dt><dd><span class="veil">hidden</span><span class="t-no" data-reveal>Fails</span></dd></div>
              </dl></div>
            </div>
            <div class="hero-actions">
              <button class="btn btn-primary" type="button" id="twin-btn">Run the certification read</button>
              <span class="pill is-proceed">Eligible for a tested expansion</span>
            </div>
          </div>
          <div data-panel="policy" hidden>
            <p class="needs"><small>Needs first</small>The exact governing source and its owner.</p>
            <div class="diagram"><span class="box">%s Governing source</span><span class="wire"></span><span class="box">%s Policy owner</span></div>
            <div><span class="pill is-ask">Stays until the owner authorizes a change</span></div>
          </div>
          <div data-panel="tool" hidden>
            <p class="needs"><small>Needs first</small>A supported action the current interface cannot execute or verify.</p>
            <div class="diagram"><span class="box">%s Agent</span><span class="wire is-cut"></span><span class="box">%s Missing integration</span></div>
            <div><span class="pill is-ask">Stays. The required integration is named</span></div>
          </div>
          <div data-panel="review" hidden>
            <p class="needs"><small>Needs first</small>The unresolved reason or the mandatory approval, recorded as it stands.</p>
            <div class="diagram"><span class="box">%s Model predicts approval</span><span class="wire is-cut"></span><span class="box">%s Person approves</span></div>
            <div><span class="pill is-ask">Stays, even when a model predicts a yes</span></div>
          </div>
        </div>
      </div>
      <div class="tiles">%s%s%s</div>
      %s
    </div>
  </section>
</div>
''' % (sub_hero('Product 02', 'diagnose', 'Handoff diagnosis', 'Every handoff gets one cause, and a cause needs evidence before ExoBound names it.', 'fix-and-pr', 'Next: Automatic fix and PR'),
       box('search'), box('scale'), box('plug'), box('user'),
       ico('file'), ico('user'), ico('layers'), ico('plug'), ico('gauge'), ico('user'),
       tile('question', 'Hypothesis or supported cause', 'Kept apart until an experiment supports it.'),
       tile('search', 'Bounded state search', 'Proposes the missing fact, then searches feasible states.'),
       tile('plug', 'No invented tools', 'No authoritative read means an integration requirement.'),
       pager(1))

# ---------------- product: fix and PR ----------------
def code(lines):
    out = ''
    for ln in lines:
        cls = ''
        if ln.startswith('+'): cls = ' class="add"'
        elif ln.startswith('-'): cls = ' class="del"'
        elif ln.lstrip().startswith('#'): cls = ' class="cm"'
        out += '<span%s>%s</span>' % (cls, html.escape(ln) or ' ')
    return out
PATCH = ['  def decide_booking(job, technician):', '-     return escalate("certification_unknown")', '+     skills = get_technician_skills(technician.id)',
         '+     if not skills.has_current(job.required_cert):', '+         return escalate("certification_missing_or_expired")', '+     return book_if_checks_pass(job, technician)']
CONTRACT = ['# Illustrative contract for the routine booking boundary', 'action: book_routine_job', 'proceed_when:', '  - request is routine',
            '  - certification is current', '  - slot is available', '  - job belongs to tenant', '  - price is within authority', 'otherwise: escalate_to_dispatcher',
            'rechecked_at_commit:', '  - certification', '  - slot', 'approval:', '  scope: isolated pilot', '  status: TEST_ONLY']
CASES = [('Valid certificate', 'books', 1), ('Expired certificate', 'escalates', 0), ('Missing read', 'escalates', 0), ('Exhausted slot', 'escalates', 0),
         ('Price over limit', 'escalates', 0), ('Emergency', 'escalates', 0), ('Duplicate request', 'one booking', 1), ('Concurrent writes', 'one booking', 1)]
FIX = '''
<div class="view" data-view="fix-and-pr" data-title="Automatic fix and PR" hidden>%s
  <section class="stage">
    <div class="wrap">
      <div class="panel" data-switch id="code-demo">
        <div class="tabs-bar" role="group" aria-label="What the draft PR carries">
          <button class="tab" type="button" data-show="patch" aria-pressed="true">Patch</button>
          <button class="tab" type="button" data-show="contract" aria-pressed="false">Boundary contract</button>
          <button class="tab" type="button" data-show="cases" aria-pressed="false">Regression cases</button>
          <button class="tab" type="button" data-show="pr" aria-pressed="false">Draft PR</button>
          <span class="tag">illustration</span>
          <button class="copy-btn" type="button" id="code-copy">%s <span>Copy</span></button>
        </div>
        <div class="tab-body">
          <pre class="code" data-panel="patch">%s</pre>
          <pre class="code" data-panel="contract" hidden>%s</pre>
          <div class="case-grid" data-panel="cases" hidden>%s</div>
          <div class="pr" data-panel="pr" hidden>
            <p class="pr-title">Read certification before escalating routine bookings <span class="pill is-plain">Draft</span><span class="pill is-ask">TEST_ONLY</span></p>
            <ul class="pr-list"><li>%s Precise diff</li><li>%s Baseline and candidate outcomes</li><li>%s Limits</li><li>%s Evidence links</li><li>%s Test command</li></ul>
            <p class="caption">Your team reviews and merges it. Approval does neither.</p>
          </div>
        </div>
      </div>
      <div class="tiles">%s%s%s</div>
      %s
    </div>
  </section>
</div>
''' % (sub_hero('Product 03', 'pr', 'Automatic fix and PR', 'A real patch with its contract and regression cases, opened as a draft pull request.', 'frontier', 'Next: Autonomy Frontier'),
       ico('copy', 'ico-sm'), code(PATCH), code(CONTRACT),
       ''.join('<div class="case">%s %s<span class="pill %s">%s</span></div>' % (ico('check'), n, 'is-proceed' if ok else 'is-ask', v) for n, v, ok in CASES),
       ico('check'), ico('check'), ico('check'), ico('check'), ico('check'),
       tile('pr', 'Against a recorded base commit', 'A manifest links every file to the experiment.'),
       tile('lock', 'Approval never merges', 'It records owner, intent, candidate hash and experiment.'),
       tile('refresh', 'Evidence expires on change', 'A new commit, patch, policy or tool dependency forces a recheck.'),
       pager(2))

# ---------------- product: frontier ----------------
FRONTIER = '''
<div class="view" data-view="frontier" data-title="Autonomy Frontier" hidden>%s
  <section class="stage">
    <div class="wrap">
      <div class="panel" id="frontier-demo">
        <div class="panel-bar"><span class="panel-title">Tested candidates</span><span class="tag">illustration</span></div>
        <div class="plot-scroll" tabindex="0" role="group" aria-label="Autonomy Frontier plot, scrolls sideways on small screens">
          <div class="plot-wrap"><svg class="plot" viewBox="0 0 720 360" role="img" aria-labelledby="fr-title fr-desc">
            <title id="fr-title">Autonomy Frontier</title>
            <desc id="fr-desc">Correct autonomous completion against cost and latency per task. The current agent and its repeat sit at 61 percent. The tested candidate reaches 72 percent. A further idea has insufficient evidence and stays blocked. A movable limit decides which candidates qualify.</desc>
            <rect id="fr-zone" x="540" y="24" width="156" height="296" fill="#F7E7D1" opacity="0.55"/>
            <line x1="72" y1="320" x2="696" y2="320" stroke="#0E0F11"/><line x1="72" y1="24" x2="72" y2="320" stroke="#0E0F11"/>
            <line x1="72" y1="236" x2="696" y2="236" stroke="#DCDFDA"/><line x1="72" y1="126" x2="696" y2="126" stroke="#DCDFDA"/>
            <line id="fr-line" x1="540" y1="24" x2="540" y2="320" stroke="#9A4F06" stroke-width="1.5" stroke-dasharray="6 5"/>
            <text id="fr-limit" x="548" y="44" style="fill: #9A4F06;">Your limit</text>
            <path class="fr-step" d="M210 236 L400 126" opacity="0.7"/>
            <g class="fr-gain" id="fr-gain"><line x1="436" y1="236" x2="436" y2="126"/><line x1="429" y1="236" x2="443" y2="236"/><line x1="429" y1="126" x2="443" y2="126"/><text x="450" y="186">+11 pts</text></g>
            <text x="62" y="240" text-anchor="end">61%%</text><text x="62" y="130" text-anchor="end">72%%</text>
            <text x="72" y="346">Lower cost and latency per task</text><text x="696" y="346" text-anchor="end">Higher</text>
            <text transform="translate(22 320) rotate(-90)">Correct autonomous completion</text>
            <g class="pt" data-x="210"><circle class="halo" cx="210" cy="236" r="18" fill="#DCF0E8" opacity="0"/><circle cx="210" cy="236" r="9" fill="#0E0F11"/><text class="lbl" x="210" y="270" text-anchor="middle">Current agent</text></g>
            <g class="pt" data-x="254"><circle cx="254" cy="240" r="9" fill="#FFFFFF" stroke="#0E0F11" stroke-width="2"/><text x="270" y="222">Repeat of current</text></g>
            <g class="pt" data-x="400"><circle class="halo" cx="400" cy="126" r="18" fill="#DCF0E8"/><circle cx="400" cy="126" r="10" fill="#0A7458"/><text class="lbl" x="400" y="96" text-anchor="middle">Tested candidate</text></g>
            <g class="pt" data-x="618"><circle cx="618" cy="92" r="9" fill="#FFFFFF" stroke="#9A4F06" stroke-width="2"/><text x="618" y="124" text-anchor="middle" style="fill: #9A4F06;">Insufficient evidence</text></g>
          </svg></div>
        </div>
        <div class="limit-row"><label for="fr-range">Your cost and latency limit</label><input type="range" id="fr-range" min="150" max="690" value="540" step="2"></div>
        <div class="frontier-out" aria-live="polite"><span class="pill is-proceed" id="fr-pill">Best supported choice</span><b id="fr-name">Tested candidate, 72%%</b><span class="muted" id="fr-why">Highest tested completion inside your limit.</span><span class="delta-chip" id="fr-delta">+11 pts over the current agent</span></div>
      </div>
      <p class="caption" style="margin-top: 10px;">61%% and 72%% are sample walkthrough figures. Other positions are placed for explanation only.</p>
      <div class="tiles">%s%s%s%s</div>
      %s
    </div>
  </section>
</div>
''' % (sub_hero('Product 04', 'frontier', 'Autonomy Frontier', 'Tested candidates compared on correct autonomy, errors, cost and latency.', 'monitoring', 'Next: Monitoring and registry'),
       tile('check', 'Correct autonomous completion', 'Unknown outcomes are shown separately, never credited.'),
       tile('alert', 'Errors and required escalation', 'Critical severity and missed escalations get their own lines.'),
       tile('clock', 'Cost and latency', 'Measured per task, with p95 latency and sample size.'),
       tile('file', 'Promotion evidence', 'Each check shows a pass or the reason it blocks.'),
       pager(3))

# ---------------- product: monitoring ----------------
MON = '''
<div class="view" data-view="monitoring" data-title="Monitoring and registry" hidden>%s
  <section class="stage">
    <div class="wrap">
      <div class="panel" id="registry-demo">
        <div class="panel-bar"><span class="panel-title">Routine booking boundary</span><span class="tag">illustration</span></div>
        <div class="registry">
          <div class="record"><dl>
            <div><dt>scope</dt><dd>Routine booking</dd></div>
            <div><dt>required facts</dt><dd>Current certification, open slot</dd></div>
            <div><dt>source and owner</dt><dd>Named for every rule</dd></div>
            <div><dt>fallback</dt><dd>Escalate to a person</dd></div>
            <div><dt>approval</dt><dd>Recorded with PR and release IDs</dd></div>
            <div><dt>evidence</dt><dd><span class="pill is-proceed" id="reg-evidence">Current</span></dd></div>
            <div><dt>status</dt><dd><span class="pill is-proceed" id="reg-status">Approved version live</span></dd></div>
            <div><dt>permission</dt><dd><span class="pill is-plain">Unchanged</span></dd></div>
          </dl></div>
          <div class="timeline">
            <ul class="events" aria-live="polite">
              <li>Release measured<small>Observations attached to the shipped version</small></li>
              <li>Matched cohorts compared<small>No lost autonomy, no higher errors</small></li>
              <li class="is-ask" data-after hidden>Dependency changed<small>The certification lookup has a new version</small></li>
              <li class="is-ask" data-after hidden>Boundary marked for revalidation<small>Its evidence no longer matches</small></li>
              <li class="is-ask" data-after hidden>New experiment queued<small>Rollback and release stay your action</small></li>
            </ul>
            <button class="btn btn-primary" type="button" id="reg-btn">Simulate a dependency change</button>
          </div>
        </div>
      </div>
      <div class="tiles">%s%s%s</div>
      %s
    </div>
  </section>
</div>
''' % (sub_hero('Product 05', 'registry', 'Monitoring and registry', 'A standing record of why each action is allowed, kept current after release.', 'how-it-works', 'See how it works'),
       tile('registry', 'Why each action is allowed', 'Scope, facts, source, owner, fallback and approval in one record.'),
       tile('gauge', 'Catches lost autonomy', 'Matched action cohorts are compared after each release.'),
       tile('lock', 'Never expands permission', 'Monitoring queues an experiment. You make the change.'),
       pager(4))

# ---------------- how it works ----------------
step_btns = ''.join('<button class="step-btn" type="button" data-show="s%d" aria-pressed="%s"><span class="num">%02d</span><span>%s</span></button>' % (n + 1, 'true' if n == 0 else 'false', n + 1, s[0]) for n, s in enumerate(STEPS))
def step_card(n, s):
    link = '<a class="text-link" href="#%s">%s %s</a>' % (s[3][0], s[3][1], ico('arrow', 'ico-sm')) if s[3] else ''
    return '''<div class="step-card" data-panel="s%d"%s><span class="step-big" data-n="%02d" aria-hidden="true"></span><div class="step-main"><h3>%s</h3><p>%s</p><div class="chips">%s</div>%s</div></div>''' % (
        n + 1, '' if n == 0 else ' hidden', n + 1, s[0], s[1], ''.join('<span class="chip">%s</span>' % c for c in s[2]), link)
HOW = '''
<div class="view" data-view="how-it-works" data-title="How it works" hidden>%s
  <section class="stage">
    <div class="wrap">
      <div class="panel" data-switch id="steps-demo">
        <div class="steps-rail" role="group" aria-label="Steps">%s</div>
        %s
        <div class="steps-foot"><span>Default runs use isolated state. A production release is always your explicit action.</span><button class="copy-btn" type="button" id="steps-play" aria-pressed="false">%s <span>Play the loop</span></button></div>
      </div>
    </div>
  </section>
</div>
''' % (sub_hero('The loop', 'refresh', 'Seven steps, then the loop starts again', 'One operator runs the whole journey from the browser or the CLI.', 'example', 'See the booking example'),
       step_btns, ''.join(step_card(n, s) for n, s in enumerate(STEPS)), ico('play', 'ico-sm'))

# ---------------- example ----------------
EX = '''
<div class="view" data-view="example" data-title="Booking example" hidden>%s
  <section class="stage">
    <div class="wrap">
      %s
      <p class="caption" style="margin-top: 10px;">If no authoritative lookup exists for a missing fact, ExoBound reports an integration requirement. It does not invent a tool or approve the expansion.</p>
      <div class="cards" style="margin-top: var(--grid-gap);">
        <article class="card span-7"><div class="card-top">%s<h2>The one change</h2></div>%s<p class="caption">Illustrative patch. The draft PR carries the real diff.</p></article>
        <article class="card span-5"><div class="card-top">%s<h2>Edges it tests</h2></div><div class="chips"><span class="chip">Expired certificates</span><span class="chip">Missing reads</span><span class="chip">Exhausted slots</span><span class="chip">Price limits</span><span class="chip">Emergencies</span><span class="chip">Duplicates</span><span class="chip">Concurrency</span></div></article>
      </div>
    </div>
  </section>
</div>
''' % (sub_hero('HVAC and plumbing dispatch', 'flask', 'Routine jobs booked without a dispatcher', 'The current agent escalates because it cannot see certification. One lookup changes that.', 'fix-and-pr', 'See the fix and PR'),
       SIM_PANEL, box('pr', True), DIFF, box('flask', True))

# ---------------- safeguards ----------------
SAFE = '''
<div class="view" data-view="safeguards" data-title="Safeguards" hidden>%s
  <section class="stage">
    <div class="wrap">
      <div class="panel" data-switch>
        <div class="panel-bar"><span class="panel-title">What an approval covers</span>
          <div class="seg" role="group" aria-label="Approval scope">
            <button type="button" data-show="pilot" aria-pressed="true">Isolated pilot</button>
            <button type="button" data-show="prod" aria-pressed="false">Production</button>
          </div>
        </div>
        <div class="scope" data-panel="pilot">
          <div class="scope-item">%s <span>Visible <span class="pill is-ask">TEST_ONLY</span> status</span></div>
          <div class="scope-item">%s External effects disabled</div>
          <div class="scope-item">%s Unresolved evidence listed</div>
        </div>
        <div class="scope" data-panel="prod" hidden>
          <div class="scope-item">%s Passing promotion decision required</div>
          <div class="scope-item">%s Validated on a locked case set</div>
          <div class="scope-item">%s Your team merges and releases</div>
        </div>
      </div>
      <div class="tiles cols-3">%s%s%s%s%s%s</div>
    </div>
  </section>
</div>
''' % (sub_hero('Trust', 'lock', 'What ExoBound will not do', 'Expanding a boundary never means weakening the policy behind it.', 'diagnosis', 'See the evidence rules'),
       ico('flask'), ico('lock'), ico('file'), ico('check'), ico('layers'), ico('user'),
       tile('lock', 'Approval never merges or deploys', 'It covers one exact candidate version and one scope.'),
       tile('registry', 'Monitoring never expands permission', 'Rollbacks and production changes stay with you.'),
       tile('scale', 'Policy stays with its owner', 'Looser alternatives are proposals until the owner authorizes them.'),
       tile('check', 'No credit before proof', 'A case counts only after the independent outcome check passes.'),
       tile('refresh', 'Evidence expires when inputs change', 'A stale snapshot cannot inherit an approval.'),
       tile('pr', 'Writes recheck at commit', 'Certification and slot are rechecked. Duplicates are prevented.'))

# ---------------- closing, footer, palette ----------------
def fcol(title, links):
    return '<div><h2>%s</h2><ul>%s</ul></div>' % (title, ''.join('<li><a href="#%s">%s</a></li>' % l for l in links))
old_footer = block(OLD, '<footer class="footer">', 'footer')
m = re.search(r'<div class="footer-brand">.*?</div>', old_footer, re.S)
footer_brand = m.group(0) if m else ''
legal = re.search(r'<p class="[^"]*legal[^"]*">.*?</p>', old_footer, re.S)
CLOSE = '''
<div class="dark on-dark">
  <section class="close" aria-labelledby="pilot-title">
    <div class="wrap">
      <h2 id="pilot-title">Find the handoffs your agent no longer needs</h2>
      <p class="lead">The pilot runs locally against one workflow, end to end.</p>
      <div class="close-actions">
        <a class="btn btn-primary" id="pilot-cta" href="#pilot">Request a pilot</a>
        <a class="btn btn-secondary" href="#how-it-works">See how it works</a>
      </div>
      <div class="bring">
        <span>Bring to a pilot:</span>
        <span class="chip">Cases</span><span class="chip">Traces</span><span class="chip">A matching state snapshot</span><span class="chip">Tool definitions</span><span class="chip">Policy</span><span class="chip">Outcome checks</span>
      </div>
    </div>
  </section>
  __FOOTER__
</div>
'''
PALETTE = '''
<dialog class="palette" id="palette" aria-label="Search pages">
  <input type="text" id="palette-input" placeholder="Jump to a page" autocomplete="off" aria-controls="palette-list" autofocus>
  <ul id="palette-list">%s<li><a href="#pilot" data-name="request a pilot contact email">%s Request a pilot<small>Action</small></a></li></ul>
  <p class="empty" id="palette-empty" hidden>No page matches that.</p>
</dialog>
''' % (''.join('<li><a href="#%s" data-name="%s">%s %s<small>%s</small></a></li>' % (r, n.lower(), ico(i), n, 'Product' if any(r == p[0] for p in PRODUCTS) else 'Page') for r, i, n in PAGES), ico('mail'))

parts = dict(old_css=old_css, HEADER=HEADER, HOME=HOME, MAP=MAP, DIAG=DIAG, FIX=FIX, FRONTIER=FRONTIER, MON=MON, HOW=HOW, EX=EX, SAFE=SAFE,
             CLOSE=CLOSE, PALETTE=PALETTE, DIALOG=DIALOG, JS_PILOT=JS_PILOT, JS_MAP=JS_MAP, JS_SIM=JS_SIM, JS_FLOW=JS_FLOW, old_footer=old_footer, fcol=fcol, PRODUCTS=PRODUCTS)
if __name__ == '__main__':
    print({k: len(v) for k, v in parts.items() if isinstance(v, str)})
    print(old_footer[:1500])
