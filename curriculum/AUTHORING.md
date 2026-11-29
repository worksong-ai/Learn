# Cybersecurity pathway content

These original Learning Hub courses cover the public subject scope of the 12
ThinkCyber Innovations L1–L4 offerings, checked on 2026-11-29. They are independent
learning materials, not licensed ThinkCyber courses, certification, or a copy of
Cyberium labs. The public one-page PDFs omit topic headings. Do not invent source
coverage, claim vendor endorsement, or claim access to the private full syllabus.

## JSON source format

One UTF-8 object per `curriculum/<lowercase-code>.json`. Plain text throughout;
the renderer escapes text. Code goes in `example.code`, `lab.code` or a cheat
sheet section's `code`, never HTML.
Every advertised public module must have its own entry, in source order. Cover
all visible topic headings through original teaching, with source/topic mapping.

```json
{
  "code": "XE101", "level": 1, "title": "Intro to Cyber",
  "filename": "cyber-xe101.html", "icon": "🛡️",
  "description": "Original concise description.",
  "prerequisites": ["What a learner needs"],
  "outcomes": ["Four to six measurable learning outcomes"],
  "tools": ["Only tools actually used"],
  "source": {
    "catalogUrl": "https://www.thinkcyber-innovations.com/cybersecurity-training-catalog",
    "courseUrl": "Official course page or catalog for request-only courses",
    "syllabusUrl": "Actual verified PDF URL", "version": "V261012",
    "date": "2026-10-12", "checkedAt": "2026-11-29",
    "moduleCount": 9, "topicCount": 50, "visibleTopicCount": 27,
    "limitations": ["Omitted headings and any page/PDF differences"]
  },
  "references": [{"title": "Technical primary documentation", "url": "https://..."}],
  "modules": [{
    "id": "m01", "sourceTitle": "Short public module name", "title": "Original teaching heading",
    "objective": "A specific skill the learner will demonstrate.",
    "sourceTopics": ["Concise paraphrases of every publicly named topic"],
    "lessons": [
      {"title": "Concept one", "body": "Substantive original explanation: mechanism, example, limits."},
      {"title": "Concept two", "body": "Substantive original explanation."},
      {"title": "Concept three", "body": "Substantive original explanation."}
    ],
    "example": {"title": "Worked example", "code": "Complete small code or synthetic dataset", "explanation": "Walk through the actual result and reasoning."},
    "lab": {
      "title": "Specific hands-on task", "setup": "Exact prerequisites/data for this lab. Offline fixture or own local VM.",
      "steps": ["Three to five executable, specific steps"],
      "code": "Optional complete copyable fixture/commands; omit if example data suffices",
      "expected": "Concrete outcome, not simply 'success'.",
      "solution": "Worked solution with reasoning, commands where useful, and interpretation limits.",
      "check": {"question": "Short objectively checkable answer from the provided lab", "answer": "canonical answer", "aliases": ["equivalent answer"], "explanation": "Why the answer follows from the data"}
    },
    "quiz": [
      {"question": "Scenario-based question?", "options": ["A", "B", "C"], "correct": 1, "explanation": "Why correct and why tempting alternative fails."},
      {"question": "Second distinctive question?", "options": ["A", "B", "C"], "correct": 0, "explanation": "Reasoning."}
    ]
  }],
  "capstone": {
    "title": "Integrative project", "scenario": "A concrete original brief.",
    "deliverables": ["Four specific deliverables"],
    "rubric": [{"criterion": "What is assessed", "points": 25}],
    "solution": "Substantive model approach and expected conclusions. Rubric totals 100."
  },
  "glossary": [{"term": "Relevant term", "definition": "Original definition", "example": "A concrete scenario, calculation or input/output showing what the term means."}],
  "cheatSheet": {
    "intro": "A short course-specific quick-reference introduction.",
    "sections": [{
      "title": "Short practical heading",
      "moduleIds": ["m01"],
      "items": [{"label": "Concept or command", "detail": "A concise rule, formula or practical example; backticks mark inline code."}],
      "code": "Optional compact copyable command or code example"
    }]
  }
}
```

## Quality bar

### Worked packet journeys

XE101's optional boolean field packetJourneys adds a companion link to its
existing final Cheat Sheet, preserving all slide positions. The separate
network-packet-journeys.html page is rendered by scripts/packet_journeys.py
as part of the normal cybersecurity build. It is included in the hub's offline
snapshot list, rather than registered as another course.

Edit the four scenario files in curriculum/examples/: home-bootstrap.json,
local-file-transfer.json, slack-message.json, and email-message.json.
Each step needs an id, title, from/to labels, ordered route, purpose, all seven
layers fields (l7 through l1), an illustrative wire transcript, a result
state change, and a visibility explanation. Each scenario states assumptions,
takeaways, primary sources, terms with examples and additional RFC reference
rows. foundation-terms.json supplies shared introductory vocabulary.

The page combines those RFC rows with references/networking.json. All key
terms must include a concrete example. Keep topology, MAC/IP assignments and
NAT mappings consistent across journeys; explicitly identify source-dependent
choices and distinguish explanatory plaintext from observable encrypted
traffic. Sessions and representation are conceptual OSI functions, not invented
mandatory headers. Rebuild with the normal cybersecurity build command.

### Course content

The optional course field `"referenceGuide": "networking"` embeds the shared,
original RFC reference table from `curriculum/references/networking.json` on the
existing Further study slide. The same build updates the marked reference block
in `networking.html`. Edit that JSON for reference-table changes so both courses
remain consistent. Each row needs a primary-source link, an accurate explanation
and a clearly illustrative course example. Preserve the distinction between
documentation-only addresses, actual interface assignments and observed routes.

- Write English to match the site. At least three substantive lesson explanations,
  one worked example, one reproducible lab with solution, two distinct questions,
  and a deterministic lab check per module. Aim for 300–500 useful words/module.
- No boilerplate repeated across modules. No empty sections, TODOs or placeholders.
- Add a concrete `example` to each new glossary entry. The renderer displays it
  beneath the definition; the field remains optional for existing course data.
- End every course with one tailored Cheat Sheet after the course review. Use
  5–8 scannable sections, practical formulas/commands and key interpretation
  rules. Cover every module in the sections' `moduleIds`; these mappings stay
  in the authoring data. Keep the reference concise, rather than restating the
  objectives. Preserve existing slide positions when adding final material.
- No destructive commands, real credentials, real victim targeting, or live
  malware. Use loopback, documentation IPs, reserved `.test`/`.example` domains,
  synthetic logs and isolated owned lab systems. Teach attack mechanisms and
  investigation/detection with benign simulations.
- Technical sources should be primary docs actually checked through browsing.
- Source curriculum counts describe the vendor outline. Our labs/questions/slides
  are counted from our files and must never be represented as vendor quantities.
- The existing ~20-slide guideline is superseded by this complete module scope:
  the build generates four learning slides per module plus orientation, source
  mapping, capstone and references. Do not cut modules to fit a slide target.
- Each agent owns only assigned JSON files. Root owns renderer, index, glossary,
  pathway landing page, validation and publishing. Do not push independently.
