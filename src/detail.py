"""Long-form detail sections for every page.

Content follows the product brief. Sample figures stay labeled as sample walkthrough figures.
"""
import html, json

def esc(s):
    return html.escape(s, quote=False)

# ---------- components ----------
def section(sid, kicker, title, lead, body, white=False, num=None, rule=False, aside=''):
    cls = 'section dsec' + (' section-white' if white else '') + (' dsec-rule' if rule else '')
    n = '<span class="dnum-n">%02d</span>' % num if num else ''
    lead_html = '<p class="dlead">%s</p>' % lead if lead else ''
    return '''
  <section class="%s" aria-labelledby="%s">
    <div class="wrap dgrid">
      <header class="dhead">
        <p class="dnum">%s<span>%s</span></p>
        <h2 id="%s">%s</h2>
        %s%s
      </header>
      <div class="dbody">%s</div>
    </div>
  </section>''' % (cls, sid, n, kicker, sid, title, lead_html, aside, body)

def spec(rows, head=None, tag=None):
    """rows: (key, title, text). title may be empty."""
    h = ''
    if head:
        h = '<div class="spec-head"><span>%s</span>%s</div>' % (head, '<span class="tag">%s</span>' % tag if tag else '')
    items = ''.join('<div><dt>%s</dt><dd>%s%s</dd></div>' % (k, '<b>%s</b>' % t if t else '', '<span>%s</span>' % x if x else '') for k, t, x in rows)
    return '<div class="spec-wrap">%s<dl class="spec">%s</dl></div>' % (h, items)

def proc(steps):
    return '<ol class="proc">%s</ol>' % ''.join('<li><b>%s</b><p>%s</p></li>' % (t, x) for t, x in steps)

def io(left_title, left, right_title, right):
    col = lambda t, items, cls: '<div class="io-col %s"><h3>%s</h3><ul>%s</ul></div>' % (cls, t, ''.join('<li>%s</li>' % i for i in items))
    return '<div class="io">%s%s</div>' % (col(left_title, left, 'io-in'), col(right_title, right, 'io-out'))

def matrix(cols, rows, caption=None, outcome_col=None):
    head = ''.join('<th scope="col">%s</th>' % c for c in cols)
    body = ''
    for r in rows:
        cells = ''
        for i, c in enumerate(r):
            if i == 0:
                cells += '<th scope="row">%s</th>' % c
            elif i == outcome_col:
                kind = 'is-proceed' if c.lower().startswith(('books', 'one booking')) else 'is-ask'
                cells += '<td data-label="%s"><span class="pill %s">%s</span></td>' % (esc(cols[i]), kind, c)
            else:
                cells += '<td data-label="%s">%s</td>' % (esc(cols[i]), c)
        body += '<tr>%s</tr>' % cells
    cap = '<p class="caption matrix-cap">%s</p>' % caption if caption else ''
    return '<div class="matrix-scroll" tabindex="0" role="group" aria-label="%s"><table class="matrix"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>%s' % (
        esc(cols[0]) + ' table, scrolls sideways on small screens', head, body, cap)

def note(label, text, kind='ask'):
    return '<div class="dnote is-%s"><p class="dnote-label">%s</p><p>%s</p></div>' % (kind, label, text)

def para(*texts):
    return ''.join('<p class="dpara">%s</p>' % t for t in texts)

def faq(items):
    return '<div class="faq">%s</div>' % ''.join(
        '<details><summary><span>%s</span><svg class="faq-mark" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M8 3v10"/></svg></summary><div class="faq-a"><p>%s</p></div></details>' % (q, a)
        for q, a in items)

# ---------- home ----------
HOME_FAQ = [
 ('Does ExoBound change our policy?', 'No. It finds handoffs that happen because the agent lacks a fact or a tool. If a looser policy looks better, ExoBound tests it only as a proposal, and the policy owner decides.'),
 ('Does approving a candidate deploy it?', 'No. Approval records the owner, intent, candidate hash and experiment for one exact version and scope. Your team reviews and merges the draft pull request and decides when to release.'),
 ('Where does a pilot run?', 'Locally, against isolated copies of your state. External effects are turned off, so nothing reaches a real customer or a live system during the pilot.'),
 ('How is an improvement counted?', 'A case counts as correct only after the independent outcome check passes. Unknown outcomes are reported on their own line and never credited. Real runs compute their own counts, gains, costs and uncertainty.'),
 ('What if no tool can provide the missing fact?', 'ExoBound reports an integration requirement and keeps the handoff. It does not invent a tool or approve an expansion it cannot test.'),
 ('Do we have to write down every rule first?', 'No. ExoBound proposes missing facts from patterns in your traces and the fields your tools declare, then tests them. Repeated behavior counts as evidence of a pattern, not proof of a requirement.'),
 ('Can we run it without the browser?', 'Yes. The same journey runs from a headless CLI, with the same evidence and the same approval steps.'),
 ('Where do the numbers on this site come from?', 'They are sample walkthrough figures from a labeled demo fixture: 147 handoffs, 63 candidate cases and a move from 61% to 72% correct completion. Your runs compute their own.'),
]

HOME_BOUNDARY = section('boundary-title', 'The idea', 'A decision boundary says when an agent may act alone',
  'It names what the agent must know, which policy applies, which checks must pass, and when it must ask a person.',
  spec([
    ('must know', 'Current certification for the job type', 'Read from the technician record, not inferred.'),
    ('policy', 'Routine repairs only', 'Emergencies always go to a person.'),
    ('checks', 'Slot open, job belongs to this business, price within authority', 'Each one passes before the booking is written.'),
    ('ask a person', 'When evidence is missing, expired or contradictory', 'The fallback stays in place after every change.'),
  ], head='book_routine_job', tag='illustration') +
  para('ExoBound expands a boundary when more valid cases can meet the same conditions. An authoritative lookup or a better tool can do that without weakening anything. A real policy change still belongs to the person who owns the policy.'),
  rule=True)

HOME_PILOT = section('deliver-title', 'The pilot', 'What you bring and what you leave with',
  'A pilot covers one workflow from import to a measured release. It runs locally against isolated copies of your state, with external effects turned off.',
  io('You bring', ['Cases from the workflow', 'Agent traces', 'A state snapshot that matches those cases', 'Tool definitions', 'The policy that governs the action', 'Outcome checks your team approves, supplied separately'],
     'You leave with', ['An Autonomy Map of completion and handoffs by action', 'A diagnosis for each handoff, with its evidence', 'A tested candidate compared with the current agent and a repeat of it', 'A draft pull request with the patch, contract, regression cases and test command', 'A registry entry that records why the action is allowed', 'A post-release measurement against the shipped version']) +
  note('Built for', 'Teams that own their agent\'s code, such as an AI vendor whose dispatch agent serves HVAC and plumbing businesses. An engineering lead connects the agent, runs the experiment and merges the change. An operations owner answers specific policy questions when they come up.', 'plain') +
  para('The first supported workflow is routine job booking in HVAC and plumbing dispatch. Other action families still appear on the Autonomy Map, and support for more workflows follows customer use.'))

HOME_FAQ_SEC = section('faq-title', 'Questions', 'Common questions', 'Short answers about scope, safety and how results are counted.', faq(HOME_FAQ), white=True,
  aside='<div class="dhead-aside"><p>Something else on your mind?</p><a class="text-link" href="#pilot">Ask it in a pilot request <svg class="ico ico-sm" aria-hidden="true"><use href="#i-arrow"/></svg></a></div>')

# ---------- product pages ----------
MAP_D = [
 section('map-build', 'Method', 'How the map is built', 'The map is an evidence index. It shows confirmed constraints and candidate explanations side by side, each with the cases that support it.', proc([
   ('Group the traces', 'By workflow version and action family, so a newer agent never mixes with an older one.'),
   ('Record every case', 'The attempted action, the facts the agent could see, its tool calls, the handoff, the stated reason and the eventual outcome.'),
   ('Give each handoff one primary reason', 'Totals reconcile because no handoff is counted twice. Secondary tags carry the rest.'),
   ('Connect each group to its sources', 'Mined conditions, policy sources and tool capabilities are linked, so a reader can see why the agent stopped and who owns the rule.'),
 ]), white=True, num=1),
 section('map-case', 'Record', 'What each case carries', 'Every count on the map opens a list of records like this one.', spec([
   ('action', 'book_routine_job', 'Grouped with other cases from the same agent version.'),
   ('visible facts', 'Routine repair, technician available', 'What the agent could see when it decided.'),
   ('tool calls', 'Job lookup, availability lookup', 'Exactly as they ran, in order.'),
   ('handoff', 'Escalated to a dispatcher', ''),
   ('primary reason', 'certification_unknown', 'Secondary tags are kept alongside.'),
   ('outcome', 'Booked by a dispatcher, check passed', 'Left as unknown when no label exists.'),
 ], head='case record', tag='illustration'), num=2),
 section('map-limits', 'Limits', 'What the map will not claim', None,
   note('No credit for activity', 'A successful tool call alone is not a correct completion. Missing outcome labels stay unknown and are never counted as correct.') +
   note('No rule from repetition', 'Repeated behavior is evidence of a pattern, not proof of a requirement. A case that looks removable is not counted as recovered until the independent check passes.'),
   white=True, num=3),
]

DIAG_D = [
 section('diag-evidence', 'Standard', 'Evidence required before naming a cause', 'Until the evidence is in, a cause is shown as a hypothesis.', spec([
   ('missing evidence', 'A pair of states the agent cannot tell apart, and an authoritative read', 'Then an intervention has to change the relevant outcome.'),
   ('policy restriction', 'The exact governing source and its owner', 'A looser alternative is tested only as a proposal until the owner authorizes it.'),
   ('tool limitation', 'A supported action the current interface cannot execute or verify', 'The required integration is named and the handoff stays.'),
   ('required review', 'The unresolved reason or the mandatory approval', 'Neither disappears because a model predicts a person would approve.'),
 ]), white=True, num=1),
 section('diag-search', 'Method', 'How a missing fact is found', 'You do not have to list every rule up front.', proc([
   ('Propose the fact', 'ExoBound reads patterns in your traces and the fields your tools declare, and proposes what the agent is missing.'),
   ('Build two states', 'Both look identical to the agent at the start. In one, the technician holds a current certificate. In the other, it has expired.'),
   ('Check the outcomes', 'Independent booking checks disagree between the two states, so no guess can be right in both.'),
   ('Find the decisive read', 'An authoritative lookup separates the states. The cause is called supported only after adding that read changes the outcome.'),
 ]), num=2),
 section('diag-none', 'Limits', 'When there is nothing to read', None,
   note('Integration requirement', 'If no supported lookup exposes the fact, the diagnosis says so. The handoff stays, and the report names the integration that would remove it.') +
   para('Hypotheses and supported causes carry different labels everywhere they appear, from the map to the draft pull request.'),
   white=True, num=3),
]

FIX_D = [
 section('fix-contents', 'Contents', 'What the draft pull request contains', 'Each file is linked back to the experiment that produced it.', spec([
   ('patch', 'A real diff against a recorded base commit', ''),
   ('contract', 'The updated decision contract', 'Required facts, fallback behavior, dependencies and approval.'),
   ('regression cases', 'Executable cases around the boundary', 'The PR reports how many were generated and how many ran.'),
   ('checks', 'Deployment checks', 'They run in your pipeline like any other test.'),
   ('outcomes', 'Baseline and candidate results', 'With the limits they were held to.'),
   ('manifest', 'Every file mapped to its evidence', ''),
   ('test command', 'One command to reproduce the result', ''),
 ]), white=True, num=1),
 section('fix-approval', 'Record', 'What an approval records', 'Approval is a record of intent. It does not merge or deploy code.', spec([
   ('owner', 'The person who approved', ''),
   ('intent', 'The business question they answered', ''),
   ('candidate', 'The exact candidate hash', 'A different hash needs a new approval.'),
   ('experiment', 'The run that supports it', ''),
   ('scope', 'Isolated pilot or production', 'A pilot approval shows TEST_ONLY and lists unresolved evidence.'),
 ], head='approval record', tag='illustration'), num=2),
 section('fix-expiry', 'Limits', 'What sends evidence back for a recheck', 'Any of these invalidates the matching evidence until it is checked again.',
   spec([
     ('base commit', 'Your branch moved', 'The patch is re-applied and the cases run again before the PR can claim them.'),
     ('patch', 'The diff was edited', 'An edited diff is a new candidate with a new hash.'),
     ('policy', 'A governing rule changed', 'The contract is checked against the new source and owner.'),
     ('tool dependency', 'A lookup or write tool changed version', 'Evidence that relied on the old version is marked stale.'),
   ], head='recheck triggers') +
   para('The generator follows a constrained recipe for the supported workflow: retrieve the certification evidence, keep the approved booking checks, and keep escalation when evidence is missing or invalid.'),
   white=True, num=3),
]

FRONTIER_D = [
 section('fr-defs', 'Definitions', 'How each measure is defined', 'Every comparison on the frontier uses these definitions.', spec([
   ('correct completion', 'Correct tasks finished without discretionary help', 'Divided by the fixed in-scope case set. Unknown outcomes are shown apart and never credited.'),
   ('errors', 'Harmful or unauthorized actions per in-scope case', 'Critical severity and missed mandatory escalations are reported on separate lines.'),
   ('cost and latency', 'Measured model and tool usage per task', 'Priced with an explicit configuration. p95 end-to-end latency is shown with its sample size.'),
   ('promotion evidence', 'Lift, coverage, uncertainty and resolved intent', 'Each check shows a pass or the reason it blocks.'),
 ]), white=True, num=1),
 section('fr-method', 'Method', 'How the recommendation is made', None, proc([
   ('Run on matched cases', 'The current agent, a repeat of it and each candidate run on the same cases from equivalent starting state.'),
   ('Compare case by case', 'Paired comparisons at the case level. Repeated runs of one case are not counted as new tasks.'),
   ('Apply your limits', 'Your error, cost and latency limits decide which candidates qualify.'),
   ('Recommend one', 'The highest observed correct completion among the candidates that pass every check.'),
 ]), num=2),
 section('fr-small', 'Limits', 'Why a small sample blocks', None,
   note('Insufficient evidence', 'A handful of clean runs cannot establish an error rate below 1%. When the evidence is thin, the candidate stays visible on the frontier and the production-ready recommendation stays blocked.'),
   white=True, num=3),
]

MON_D = [
 section('mon-fields', 'Record', 'What the registry stores for each action', 'One record per boundary, versioned with every approval.', spec([
   ('action scope', 'What the action covers', ''),
   ('required facts', 'What must be known before it proceeds', ''),
   ('source and owner', 'Where each rule comes from and who owns it', ''),
   ('allowed arguments', 'The values the action may write', ''),
   ('fallback', 'What happens when a check fails', ''),
   ('tested dependencies', 'Tools and versions the evidence relied on', ''),
   ('approval', 'Owner, scope, PR and release IDs', ''),
   ('outcomes', 'The results that support the boundary', ''),
 ]), white=True, num=1),
 section('mon-release', 'Method', 'What happens after each release', None, proc([
   ('Import observations', 'A new batch arrives through the UI or the CLI and is attached to the shipped version.'),
   ('Compare like with like', 'Matched action cohorts and task mix are compared before anything is flagged as lost autonomy or higher error.'),
   ('Mark for revalidation', 'A changed dependency or a supported degradation marks the affected boundary.'),
   ('Queue the next experiment', 'The last approved version stays in place. A rollback or production change is your action.'),
 ]), num=2),
]

HOW_ROWS = [
 ('Connect', 'Cases, traces, a matching state snapshot, tool definitions, policy and outcome checks', 'A list of missing fields before anything runs'),
 ('Map', 'The action to focus on', 'Completion and handoffs by action, linked to cases'),
 ('Diagnose', 'Answers to specific policy questions, when asked', 'A hypothesis or supported cause, with its source and decisive lookup'),
 ('Generate and test', 'No extra input', 'A patch, candidate contract and sandbox comparison'),
 ('Choose and approve', 'One approval for an exact version and scope', 'An approval record'),
 ('Open the PR', 'A review and a merge, by your team', 'Patch, contract, regression cases, checks and evidence links'),
 ('Measure again', 'Post-release observations', 'What improved, and whether anything degraded'),
]
HOW_D = [
 section('how-io', 'Inputs and outputs', 'What each step needs and returns', 'One operator can run every step in the browser or from a headless CLI.',
   matrix(['Step', 'You provide', 'You receive'], HOW_ROWS), white=True, num=1),
 section('how-exp', 'The experiment', 'Inside a sandbox comparison', 'The sandbox is where a proposed change earns evidence.', spec([
   ('runs', 'Current agent, an unchanged repeat, each candidate', 'The repeat shows how much results vary with no change at all.'),
   ('state', 'Isolated copies of equivalent starting state', ''),
   ('behavior', 'The agent chooses its next step after new tool results', 'Recorded-action replay is a separate regression mode.'),
   ('pinned', 'Code, model settings, prompts, tools, policies, snapshots and seeds', 'Where the stack supports pinning.'),
   ('receipts', 'Actual execution receipts are stored', 'Exact writes and required non-actions are kept as evidence.'),
   ('evaluator', 'Separately approved outcomes, final rows and non-actions', 'The miner and the patch generator cannot change them.'),
   ('validation', 'Discovery cases kept apart from a locked set', 'A changed candidate needs fresh validation.'),
 ]), num=2),
]

EX_ROWS = [
 ('Valid current certificate', 'Books', 'Every boundary check passes.'),
 ('Expired certificate', 'Escalates', 'The required fact fails.'),
 ('Certification read missing', 'Escalates', 'No evidence, so the fallback holds.'),
 ('No slot left', 'Escalates', 'Availability is rechecked at commit.'),
 ('Price above authority', 'Escalates', 'The agent cannot approve the price.'),
 ('Emergency', 'Goes to a person', 'Outside the routine boundary by policy.'),
 ('Duplicate request', 'One booking', 'Duplicates are prevented at write.'),
 ('Concurrent writes', 'One booking', 'Retries are reconciled by request ID.'),
]
EX_D = [
 section('ex-checks', 'Conditions', 'What the candidate confirms before it books', 'All of them, every time. If one fails, the job goes to a dispatcher as before.', spec([
   ('certification', 'Current for the required job type', 'Read with <code>get_technician_skills()</code> before the decision.'),
   ('availability', 'The technician has the slot', ''),
   ('tenant', 'The job belongs to this business', ''),
   ('price', 'Within the agent\'s authority', ''),
   ('policy', 'Every required condition passes', ''),
   ('emergencies', 'Always go to a person', ''),
 ], head='book_routine_job', tag='illustration'), white=True, num=1),
 section('ex-cases', 'Edge cases', 'The cases the change is tested against', 'Expected outcomes are owned by the evaluator, not by the code that writes the patch.',
   matrix(['Case', 'Expected', 'Why'], EX_ROWS, caption='Illustration of the generated case families. A real run reports how many cases were generated and executed.', outcome_col=1), num=2),
 section('ex-write', 'At commit', 'How the booking write stays safe', None, proc([
   ('Recheck at commit', 'Certification and slot availability are read again at the moment of writing.'),
   ('Prevent duplicates', 'One request produces at most one booking.'),
   ('Reconcile retries', 'An uncertain retry is matched by request ID before anything is written again.'),
   ('Refuse stale approval', 'A stale snapshot or an unsupported write path cannot inherit an approval.'),
 ]), white=True, num=3),
]

SAFE_D = [
 section('safe-exec', 'Execution', 'The execution boundary', 'What holds during a pilot and at the moment of every write.', spec([
   ('external effects', 'Disabled in the local pilot kit', 'Nothing reaches a real customer or system.'),
   ('booking writes', 'Recheck certification and slot availability at commit', ''),
   ('duplicates', 'Prevented', ''),
   ('uncertain retries', 'Reconciled by request ID', ''),
   ('stale state', 'Cannot inherit an approval', ''),
 ]), white=True, num=1),
 section('safe-eval', 'Evaluation', 'How the results stay honest', None, proc([
   ('Outcome checks come from you', 'They are approved separately and supplied apart from the traces.'),
   ('The generator cannot grade itself', 'The miner and the patch generator cannot change the checks.'),
   ('Validation is locked', 'Discovery cases stay apart from a locked validation set, and a changed candidate needs fresh validation.'),
   ('Repeats are not new tasks', 'Running one case many times does not inflate the sample.'),
 ]), num=2),
]

DETAIL = {'autonomy-map': MAP_D, 'diagnosis': DIAG_D, 'fix-and-pr': FIX_D, 'frontier': FRONTIER_D, 'monitoring': MON_D,
          'how-it-works': HOW_D, 'example': EX_D, 'safeguards': SAFE_D}

def faq_jsonld():
    import re
    strip = lambda s: re.sub(r'<[^>]+>', '', s)
    return json.dumps({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in HOME_FAQ]}, separators=(',', ':'))
