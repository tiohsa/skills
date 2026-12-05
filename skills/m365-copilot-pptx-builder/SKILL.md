---
name: m365-copilot-pptx-builder
description: Use when designing PowerPoint (.pptx/.potx) templates, outlines, or Copilot prompts for M365 Copilot. Do NOT use to directly generate or edit binary .pptx/.potx files.
metadata:
  author: "skills-maintainers"
  tags:
    - powerpoint
    - m365-copilot
    - presentation
    - template-design
---

# m365-copilot-pptx-builder

## Purpose

This skill outputs **recommendations, slide outlines, template audit guidelines, and Copilot execution prompts** to generate stable `.pptx` presentations with Microsoft 365 Copilot (PowerPoint). The agent itself does not directly generate or edit `.pptx` or `.potx` binary files; all actual file operations are performed by the user in desktop PowerPoint and M365 Copilot.

## Prerequisites

- Desktop PowerPoint (Windows or Mac) for creating and editing `.pptx` / `.potx` templates.
- A Microsoft 365 Copilot license enabled for PowerPoint.
- Tenant administrator configuration if publishing an official organizational Brand Kit (propagation can take up to 24 hours).

## Core Principles

- **Sample-Slide-First Reference Behavior**: Copilot prioritizes layout structure, placeholder placement, and information density from completed `sample slides` in the template, falling back to the Slide Master only when appropriate samples are missing or incomplete.
- **Combined Control Mechanisms**: In addition to designing `sample slides`, combine Brand Kit's `Strict brand adherence` mode with `Notes Steering` in `speaker notes` to restrict output to approved layouts and prevent adding or removing placeholders.
- **Preventing Text Overflow Upfront**: Do not rely on Copilot's dynamic font shrinking or box expansion. Keep text volume concise from the design and input stages, and ensure `sample slides` themselves have zero text overflow.

## Instructions

### Workflow

Select **Route A** or **Route B** based on the request (when handling everything from template setup to deck generation, proceed in order: **Route B → Route A**).

### Route A: Slide Outlines & Copilot Execution Prompts

1. **Input Data Organization & Splitting Strategy**:
   - **One-File-Per-Run Rule & Splitting Over 50 Slides**: When creating from a file, only one file can be referenced per generation run (supported formats such as Word, PDF, or encrypted documents vary by M365 license, e.g., personal vs. enterprise). For decks exceeding 50 slides or exceeding single-run generation limits/processing load, split the source material into multiple files by chapter or section, generate separately, and manually merge them in PowerPoint afterward.
   - **Structuring Guidelines**: When using Word as the source, define clear split points using standard Heading styles (`Heading 1` / `Heading 2`) and keep file size under the limit (guideline: under 24 MB). When using PDF or plain text as input, organize chapter headings and bullet hierarchies beforehand.
   - **Using Unpublished Templates**: If the template is not yet published as a Brand Kit, register it to the Brand Kit first or run Copilot with the existing template file open to avoid conflicting with the single-source-file limit.
2. **Creating Outlines & Execution Prompts**:
   - **Concise Text & Locking Japanese Output**: Keep text volume within each placeholder's bounds. Even when creating Japanese decks, recommend writing layout instructions and control prompts in English for stability, while explicitly instructing Copilot to output slide body text in Japanese.
   - **Re-applying to Existing Slides**: Selecting a Brand Kit alone does not reformat an existing presentation. Output an explicit prompt when re-applying an approved template/Brand Kit to existing slides:

     ```text
     Apply the selected brand template layouts to all existing slides while preserving the slide content.
     ```

### Route B: Template (.potx / .pptx) Design, Audit & Compatibility Fixes

1. **7-Point Template Design & Audit Checklist**:
   - **Authoring Environment & Format**: Create in desktop PowerPoint (Windows or Mac) and save as `.pptx` or `.potx` (avoid saving from PowerPoint for the web, `.ppt`, macro-enabled files, or password-protected files).
   - **Strict Use of Placeholders**: Placeholders for Title, Body, Picture, Chart, Table, etc. must be added from the Slide Master rather than using free-form text boxes.
   - **Placeholder Text**: Use sample text inside placeholders to demonstrate font and margin styling; place instructions like "Write summary here" in prompts or `speaker notes` instead.
   - **Theme & Layout Naming**: Apply theme colors and theme fonts (headings/body) across all masters and layouts in Slide Master, and give each layout a clear, role-based English name (e.g., `Title Slide`, `Agenda Slide`, `Comparison Slide`).
   - **Sample Slide Composition**: Create `sample slides` as complete, self-contained single-slide examples of the layouts actually used (not component catalogs), adding text-density variations only when necessary.
   - **Editable Elements & Non-Overlapping Layout**: Insert tables and charts as native PowerPoint elements (not images), ungroup and unlock them, and ensure elements, decorations, and placeholder margins do not overlap.
   - **Separating Guide Slides**: Because Copilot may copy existing slides from the template into the generated output, move usage-guide or instruction slides out of the template file.
2. **M365 Copilot Control Settings**:
   - **Brand Kit & Strict Mode**: Select an approved Brand Kit from the PowerPoint Copilot pane (e.g., `+ > Select brand` in current UI). When `Strict brand adherence` is enabled, only approved layouts are used and adding/removing placeholders or creating new layouts is suppressed. (External prerequisite: publishing an official Brand Kit requires tenant admin configuration, and policy propagation may take up to 24 hours.)
   - **Notes Steering (Speaker Notes Control)**: Write role-specific control rules in each `sample slide`'s `speaker notes` to avoid repeating layout instructions in every prompt (topic and content prompts are still needed separately). For templates used in chapter-split multi-run generation, avoid unconditional `Always include...` rules, which would duplicate cover or closing slides in every run.

     ```text
     # Cover slide example (single-run generation only)
     Always include this cover slide.
     Don't modify this slide.

     # Body / chart slide example
     Keep the text minimal.
     Always use a bar chart, not a pie chart.

     # Closing slide example (single-run generation only)
     Always include this slide last.
     ```

   - **Template Assessment (Compatibility Check & Fix)**: Duplicate and back up the template file before fixing, then pass the checker report (`Must fix` / `Suggestion`) to Copilot in PowerPoint. Because Copilot's fixes are best-effort, re-run the checker afterward to confirm all `Must fix` items are resolved.

     ```text
     Fix the template issues from the checker report, keeping the existing design and slide count:
     [Paste checker results here]
     ```

## Output Format

Output only the sections needed for the request (**Route A** uses all 1–4; **Route B** uses 1, 2, and 4 by default, adding 3 only when providing a fix prompt).

```markdown
## 1. Strategy & Prerequisites

- **Target Task**: [Slide outline & prompt creation / Template design & audit / Compatibility error fix]
- **Recommended Approach**: [Section splitting strategy, input file format, control features to apply]

## 2. Template & Control Settings (or Slide Outline)

- **Layouts / Notes Steering Rules**: [Specific layout names and speaker-notes instructions]
- **Structure & Design Details**: [Per-slide headings, key points, and audit findings]

## 3. Copilot Execution Prompt

[Ready-to-paste prompt for the PowerPoint Copilot pane]

## 4. Post-Generation Verification Checklist

- [ ] No text overflow from placeholders or overlapping elements/margins
- [ ] No unnatural Japanese phrasing or unintended line-break issues
- [ ] No errors in numbers, proper nouns, or facts
- [ ] No missed re-application to existing slides, unintended guide slides, or leftover Notes Steering instructions in speaker notes
```

## Examples

Use the **Route A** / **Route B** prompt patterns below in the PowerPoint Copilot pane:

- **Re-applying a Brand Kit to existing slides**:

```text
Apply the selected brand template layouts to all existing slides while preserving the slide content.
```

- **Fixing template compatibility checker issues**:

```text
Fix the template issues from the checker report, keeping the existing design and slide count:
[Paste checker results here]
```

## Limitations

- Does not directly create, read, or modify binary `.pptx` or `.potx` files; all file edits happen in desktop PowerPoint and M365 Copilot.
- **Japanese Environment & Design Feature Limits**: Some design assistance features (e.g., Design Suggestions) may be restricted to the `en-US` locale under current M365 support. If layout breaks or feature limits occur in a Japanese environment, combine English layout instructions with manual adjustments in desktop PowerPoint.
- **M365 Spec & UI Changes**: Copilot UI labels (e.g., `+ > Select brand`), file size and slide count limits, and license-specific capabilities change over updates; verify against the current tenant's specifications.

## Troubleshooting

- **Error**: Cover or closing slides are duplicated across sections in decks over 50 slides.
  - **Cause**: Unconditional `Always include...` Notes Steering rules were triggered on every chapter-split run.
  - **Solution**: Remove `Always include...` rules from templates used for multi-run generation and merge cover/closing slides manually afterward.
- **Error**: Selecting a Brand Kit does not reformat existing slides.
  - **Cause**: Brand Kit selection alone only affects newly generated content.
  - **Solution**: Run an explicit Copilot prompt instructing it to apply the selected brand template layouts to all existing slides while preserving content.
- **Error**: Template compatibility checker still reports `Must fix` items after Copilot repair.
  - **Cause**: Copilot's template fixes are best-effort and may miss nested or locked elements.
  - **Solution**: Re-run the compatibility checker after each fix pass and resolve any remaining `Must fix` items manually in desktop PowerPoint Slide Master.
