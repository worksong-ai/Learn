# Cybersecurity pathway: L1–L4

The pathway contains twelve independently authored courses matching the public
subject scope of the ThinkCyber Innovations L1–L4 catalog. The published entry
point is [the cybersecurity pathway](../cybersecurity-pathway.html).

## Course register

| Level | Reference code | Learning Hub course | Public modules |
| --- | --- | --- | ---: |
| L1 | XE101 | Intro to Cyber | 9 |
| L1 | XE103 | Linux Fundamentals | 7 |
| L1 | XE105 | Python Fundamentals | 8 |
| L1 | XE107 | Web Fundamentals | 5 |
| L1 | XE109 | AI Fundamentals | 6 |
| L2 | NX201 | Network Research | 10 |
| L3 | NX212 | Windows Forensics | 11 |
| L3 | NX220 | SOC Analyst | 10 |
| L3 | ZX301 | Penetration Testing | 9 |
| L4 | NX215 | Linux Forensics | 9 |
| L4 | NX216 | Network Forensics | 14 |
| L4 | ZX305 | Network Security | 10 |
| **Total** | | **12 courses** | **108** |

Every module includes three original concept explanations, a worked example,
a practical task with supplied data or a reproducible local fixture, a worked
solution, a short answer check, and two scenario questions with explanations.
Every course also contains a capstone brief, deliverables, a 100-point self-review
rubric, a source comparison and primary technical references. Each course ends
with a tailored **Cheat Sheet** of key concepts, commands, formulas and practical
checks, reachable from the section menu or the course review page.

The generated courses contain 108 labs, 216 knowledge checks, 12 capstones,
12 cheat sheets and 528 slides. These are Learning Hub counts, not the supplier's
lab or slide counts.
They provide self-study material and local exercises, not a hosted cyber range.

## Worked home-network examples

The [separate packet-journeys page](../network-packet-journeys.html), linked from
XE101's final Cheat Sheet, follows network setup, local SFTP file transfer,
a representative Slack conversation and email between two providers.
Each exchange explains all seven OSI positions, addresses and ports, protocol
fields, state changes, and what a capture can reveal. Searchable RFC references
and a glossary give concrete examples. The source lives in examples/ and is
rebuilt with the courses; it adds no slides or course registrations.

## Evidence and limits

Sources were checked on **2026-11-29**:

- [ThinkCyber Innovations catalog](https://www.thinkcyber-innovations.com/cybersecurity-training-catalog)
- Individual Innovations course pages listed in each JSON file's `source` object.
- [Official HQ course catalog](https://thinkcybergroup.com/programs) and the twelve
  syllabus PDFs linked from it. Every `source.syllabusUrl` is an opened source.

The public PDFs are **one-page summaries**, not the private complete course books.
They name all 108 modules and 330 of 841 advertised topics. Another 511 topic
headings are abbreviated as additional topics without being named. Version
**V261012 (2026-10-12)** applies to eleven courses; AI Fundamentals uses
**V261109 (2026-11-09)**.

The JSON files map the named topics to original lessons. Missing source material
is not invented. Content aligned to an outline is not a claim of equivalent
instruction hours, delivery quality, certification or all undisclosed exercises.
The pages do not copy the supplier's books, example challenges, paid lessons or
Cyberium lab environment. They have no supplier endorsement.

### Catalog and version differences

- Web Fundamentals and AI Fundamentals are available on request in the named
  Innovations catalog. Their module detail comes from the official HQ PDFs.
- Security Awareness is explicitly outside the level structure in Innovations.
  SOC AI and AI Engineering appear in a different Group catalog; they are not
  included in this twelve-course scope.
- NX201 has eleven headings on its Innovations page but ten modules in the dated
  PDF. TCP/IP is taught inside the traffic module, preserving both subjects.
- NX215 uses the dated PDF's nine-module order and also teaches the website's
  scripting, live analysis and security material. The different labels are
  recorded in that course's source limitations.
- XE105 covers the page's introductory user-defined functions as well as the
  PDF's builtins/methods; reusable functions receive a separate full module.
- Vendor prices, access periods and trainer-led hours are not assigned to these
  independently authored Learning Hub courses.

## Build and verification

The editable sources are `xe101.json` through `zx305.json`. The structure is
documented in [AUTHORING.md](AUTHORING.md). All text is HTML-escaped by the builder;
the course pages embed the runtime code and data needed to work offline.

```sh
python scripts/build-cybersecurity.py
python scripts/validate-cybersecurity.py
```

The builder creates twelve root-level `cyber-<code>.html` pages, the pathway
landing page, catalog registrations, glossary additions and `build-summary.json`.
It also refreshes the marked RFC reference block in `networking.html` from
`references/networking.json`. That same guide appears on XE101's existing
Further study slide, now labelled **RFC reference + key terms**. The guide
contains original explanations and examples with primary-source links; it is
supplementary teaching material, not an added vendor module. Run the builder
again after content changes.

The validator checks source counts against the separately verified register,
module completeness, substantive lesson content, answer indices, rubric totals,
HTML IDs, slide counts, final cheat sheets and their module coverage, section
navigation, local links, catalog and offline registration, and syntax
of every generated inline script. Local lab fixtures should also be executed
and their output compared with expected results before publication.

For browser verification, check navigation, module selection, wrong and correct
quiz feedback, lab answer checking, progress persistence, notes, dark mode and a
narrow viewport. Check the public GitHub Pages deployment after publishing.

## Learner progress

Progress uses `learn-cyber:<code>:v1` in the learner's local storage. A module
passes when its lab check and both knowledge checks are correct. Capstones use
self-review; completing the slides does not automatically award a pass.
No personal progress is sent to a server. Study notes can be exported as Markdown.
If local storage is unavailable, the course continues in memory and offers export.

The existing catalog's Offline mode includes all twelve courses automatically
and explicitly includes the new pathway page. External references and installed
local tools are not made available by the offline snapshot.
