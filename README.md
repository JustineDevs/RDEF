<div align="center">
  <h1>Research-Driven Engineering Framework</h1>
  <p><strong>Traceable engineering from vision and research through implementation, validation, and release.</strong></p>
  <p>
    <img alt="Format: Markdown and GFM" src="https://img.shields.io/badge/format-Markdown%20%2B%20GFM-blue">
  </p>
</div>

A portable framework for traceable software and systems work. It combines AI-agent procedures with durable human-readable records, scoped evidence, and explicit authority boundaries.

## Start a project

Copy `starter/` into a project root. Replace starter prompts with confirmed context and constraints; do not overwrite existing records. Read `starter/AGENTS.md`, `starter/SECURITY.md`, `starter/CONTEXT.md`, and `starter/PROJECT-STATE.json`. Use `rdef-orchestrator` for broad requests or a specialist skill for focused work. Skills do not grant tools, credentials, network access, or execution authority.

## Framework map

- `references/standards.md` defines evidence, provenance, identifiers, lifecycle, authority, and quality rules.
- `templates/record-catalog.md` maps record families to purposes, ID prefixes, and canonical locations.
- `templates/` contains family-specific records; `skills/` provides procedures and acceptance checks.
- `starter/` contains project state, governance, context, roadmap, and canonical record directories.
- `examples/` contains conversational YAML structures and a linked traceability walkthrough. Examples are illustrative, not evidence.
- `schemas/` defines JSON Schema contracts for shared record metadata, project state, and indexed records.
- `scripts/validate.py` checks framework structure and project-state indexes without third-party Python dependencies.

## Record workflow

Create one durable record per material claim, decision, experiment, implementation milestone, or qualification outcome. Use stable IDs, explicit scope and status, sourced evidence, limitations, cross-links, and revision history. Keep project state as an index rather than a substitute for records. Preserve failures and historical records; mark missing inputs explicitly. A release remains on hold until all mandatory gates pass and an authorized approver decides.

## Validation

Run `python3 scripts/validate.py` from this package to check manifests, templates, examples, schemas, and starter state. Run `python3 scripts/validate.py --project /path/to/project` to check a project's state index and referenced record paths. YAML syntax can also be checked with an available parser:

```bash
ruby -e 'require "yaml"; Dir.glob("examples/*.yaml").each { |f| YAML.parse_file(f) }'
```

Structural validation does not prove research quality, security, or product behavior.

## Markdown and document formatting

Use the conventions below for durable project records. Prefer standard Markdown when it is sufficient; use embedded HTML or extended syntax only when it improves clarity and is supported by the target renderer.

### 1. Structural and layout containers

- **Accordion:** Use native `<details>` and `<summary>` for optional long logs, verbose output, or secondary configuration. Keep critical decisions and blockers visible outside the disclosure.

  ```html
  <details>
  <summary>Click to expand</summary>

  Hidden content goes after a blank line.
  </details>
  ```

- **HTML tables:** Use `<table>`, `<tr>`, `<th>`, and `<td>` when cells need multiple lines, nested lists, explicit widths, or embedded markup. Add headers for accessible column context.

  ```html
  <table>
    <tr>
      <th scope="col">Topic</th>
      <th scope="col">Details</th>
    </tr>
    <tr>
      <td width="30%">Scope</td>
      <td width="70%">First line<br>Second line</td>
    </tr>
  </table>
  ```

- **Pipe tables:** Use for compact comparisons. Alignment markers are `:---` (left), `:---:` (center), and `---:` (right).

  ```markdown
  | Item | Status | Count |
  | :--- | :---: | ---: |
  | Example | ready | 3 |
  ```

- **Horizontal rules:** Use `---`, `***`, or `___` sparingly to divide major topics; headings are usually more navigable.
- **Blockquotes:** Use `>` for quotations or cited excerpts. Attribute quoted material and keep interpretation separate.

### 2. Annotations and visual callouts

- **GitHub Flavored Markdown alerts:** Use blockquote alerts for notes that affect interpretation or action. Support depends on the renderer.

  ```markdown
  > [!NOTE]
  > Context that helps interpret this record.

  > [!TIP]
  > An optional technique.

  > [!IMPORTANT]
  > A requirement needed for the procedure to work.

  > [!WARNING]
  > A risk that may cause an unsafe or invalid result.

  > [!CAUTION]
  > A potentially destructive or difficult-to-reverse action.
  ```

- **Status badges:** Use a badge only for a clearly defined, current fact such as a verified build status, version, or license. Prefer badges generated from authoritative sources; avoid badges that imply unverified quality or release readiness.

  ```markdown
  ![Format: Markdown and GFM](https://img.shields.io/badge/format-Markdown%20%2B%20GFM-blue)
  ```

- **Footnotes:** Use reference-style footnotes for secondary citations or clarifications when the renderer supports them.

  ```markdown
  A claim that needs a citation.[^source]

  [^source]: Full citation or evidence locator.
  ```

- **Definition lists:** Use only when the publishing tool supports them; they are not part of GitHub Flavored Markdown.

  ```markdown
  Provenance
  : Where a claim or artifact came from.
  ```

- **Task lists:** Use checkboxes for actionable work, and update them when evidence changes.

  ```markdown
  - [x] Verified the schema parses
  - [ ] Review unresolved limitations
  ```

### 3. Machine-readable and hidden metadata

- **HTML comments:** Use `<!-- ... -->` only for noncritical maintainer notes or documented tooling anchors. Do not hide decisions, blockers, security information, or user-facing requirements in comments.
- **YAML frontmatter:** Place it at the beginning of Markdown records when metadata tools consume it. Keep field names consistent with the record contract in `references/standards.md`.

  ```yaml
  ---
  id: "TR-001"
  title: "Example research record"
  record_type: technical_research
  status: draft
  provenance: conversation
  evidence_class: E0
  created: "YYYY-MM-DD"
  updated: "YYYY-MM-DD"
  owner: unassigned
  related_ids: []
  canonical_path: "docs/research/technical/TR-001-example.md"
  ---
  ```

- **Reference-style links:** Keep repeated or long URLs separate from prose. Use real, verified destinations rather than example URLs in project records.

  ```markdown
  Read the [record catalog][catalog] for the family and path conventions.

  [catalog]: templates/record-catalog.md
  ```

- **Anchor links:** Prefer heading-generated anchors for normal navigation. Use explicit HTML anchors only when a stable custom target is needed and the renderer supports it.

### 4. Code and technical formatting

- **Fenced code blocks:** Use triple backticks and a language identifier such as `bash`, `json`, `yaml`, `python`, or `diff` for syntax highlighting.

  ```diff
  - OLD_SETTING=false
  + NEW_SETTING=true
  ```

- **Inline code:** Use single backticks for paths, commands, flags, variables, identifiers, and short code references, such as `scripts/validate.py`.
- **Keyboard keys:** Use `<kbd>` when showing literal keystrokes, such as <kbd>Ctrl</kbd> + <kbd>C</kbd>.
- **Directory trees:** Use a `text` or `tree` fenced block and box-drawing characters to show hierarchy.

  ```text
  project/
  ├── docs/
  ├── skills/
  └── templates/
  ```

### 5. Media and visual alignment

- **Centered headers:** Use a small `<div align="center">` block for a title, short tagline, and badge row. Keep meaningful text in the document body for accessibility and plain-text readers.
- **Theme-aware images:** Use `<picture>` with a dark-mode `<source>` and a useful fallback when separate assets exist.

  ```html
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="logo-dark.png">
    <img alt="Project logo" src="logo-light.png">
  </picture>
  ```

- **Constrained images:** Use `<img width="..." height="...">` only when intrinsic sizing is inadequate. Always provide meaningful `alt` text and avoid layout that depends on fixed dimensions on narrow screens.
- **Mermaid diagrams:** Use fenced `mermaid` blocks for useful flow, sequence, and state diagrams. Keep labels readable and diagram claims consistent with linked evidence.

### 6. Cleanliness and linting

- Leave a blank line around headings, lists, code fences, tables, blockquotes, and HTML blocks so parsers render consistently.
- Use one top-level title and do not skip heading levels. The centered `<h1>` above is the document's only H1.
- Escape literal Markdown characters with backslashes when they would otherwise trigger formatting, for example `\*`, `\#`, and `\|`.
- Avoid hard line breaks for layout. In HTML table cells, use `<br>` only when a line break is necessary; for plain Markdown, use separate paragraphs or list items.
- Keep accessibility and portability in mind: descriptive link text, image alternatives, table headers, and renderer support take precedence over visual decoration.
