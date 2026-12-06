---
name: enhance-infographic-visuals
description: Use when a user provides an existing infographic HTML/output folder and wants generated visuals added in-theme, saved locally, inserted selectively, re-rendered, and QA-checked.
---

# Enhance Infographic Visuals

Use this skill to add generated supporting visuals to an existing LinkedIn infographic output bundle.

The source of truth remains the existing HTML artboard. Final readability and composition outrank using every generated image.

## Required Input

- An existing `infographic.html` path, or a folder containing `infographic.html`.

If the target cannot be resolved, ask for the exact HTML or output folder path.

## Read Before Enhancing

Read these references before changing the infographic:

1. `../../references/shared-art-direction-principles.md`
2. `../generate-infographic/references/production-render-workflow.md`
3. `../generate-infographic/references/qa-checklist.md`
4. `../generate-infographic/references/render-environment-preflight.md`
5. `../generate-infographic/references/linkedin-mobile-optimization.md`
6. `../generate-infographic/scripts/validate-mobile-linkedin-infographic.mjs`

Also use the built-in `imagegen` skill/tool for raster asset generation.

## Workflow

1. Resolve the infographic folder from the provided path.
2. Inspect the current bundle:
   - read `infographic.html`
   - read `manifest.yaml`, `alt.txt`, `post.txt`, or `slides.txt` when present and useful
   - inspect the current rendered PNG before deciding placements
   - record existing PNG dimensions and PDF page ratio when present
3. Identify visual opportunities that add semantic value:
   - hero, support, takeaway, diagram, or compact card accents
   - prefer fewer stronger visuals over filling empty space
   - avoid decorative images that merely caption the text
4. Generate candidate assets with `imagegen`:
   - no embedded text unless explicitly required
   - match the infographic's content, palette, density, brand tone, and visual language
   - keep prompts project-bound and placement-aware
5. Persist selected assets locally:
   - create `<infographic-folder>/images/` if needed
   - copy project-bound outputs from `$CODEX_HOME/generated_images/...` into that folder
   - use stable descriptive filenames
   - do not overwrite existing assets unless the user explicitly requests replacement
6. Update `infographic.html` selectively:
   - insert only visuals that improve comprehension
   - preserve the existing 4:5 artboard, typography hierarchy, safe padding, and footer
   - keep CSS compact and deterministic for the fixed artboard
   - remove or omit any generated image that clips, competes with text, crowds the layout, weakens hierarchy, or feels off-theme
7. Validate and render:
   - if the HTML already includes `mobile-linkedin-compliance` and content-block markers, run the existing validator before final render
   - if the inherited HTML lacks that contract, do not invent a full contract during enhancement; use visual QA plus dimension checks
   - if validation fails because of the enhancement, revise or remove the offending image
   - reuse existing Playwright/Chromium runtimes where available
   - render PNG using the existing artboard settings, commonly `1080x1350` with `deviceScaleFactor: 2`
8. Export PDF from the verified PNG.
9. Verify:
   - PNG dimensions match the prior output unless the user explicitly asked for new dimensions
   - PDF is one page and preserves the PNG ratio
   - final PNG has no overlap, clipping, footer interference, unreadable text, or image crowding
10. Update `manifest.yaml` when present:
    - generated image assets
    - used image assets
    - unused or discarded image assets when relevant
    - render method and verification result
    - QA result

If no manifest exists, do not require creating one for v1 unless the folder already follows the content-generation output bundle pattern.

## Quality Bar

Generated visuals must clarify the argument, not decorate the page.

Hard reject a placement when:

- important text becomes harder to read
- an image is clipped or hidden unintentionally
- the image competes with the primary visual system
- the page becomes crowded or muddy
- the image feels generic, off-brand, or disconnected from the content
- the footer or attribution zone is squeezed

It is acceptable to leave generated-but-unused assets in `images/` unless the user asks for cleanup. Report what was generated, what was used, and what was omitted.

## Final Response

Report:

- generated asset paths
- used asset paths
- unused or removed assets, with a short reason
- updated output paths
- PNG dimensions
- PDF page size or ratio
- validation and visual QA result
