# Paper Reproduction Notes

This note keeps the generic lessons that fit paper-reproduction tasks but do not belong in `SKILL.md`.

## Identify the target quantity first

Before building geometry, decide what the paper is actually asking for:

- S-parameters or return loss
- far-field pattern, gain, or efficiency
- RCS or scattering pattern
- phase response or unit-cell comparison

Lock the target figure first, then choose ports, boundaries, and post-processing.

## Build a low-cost analytical baseline

For coded metasurfaces or periodic arrays, make a quick analytical or approximate baseline first:

- use array-factor logic to verify lobe count, lobe angle, and symmetry
- then port the same coding logic into HFSS for full-wave validation

This usually tells you quickly whether the problem is physics setup or solver convergence.

## Check the size chain

Paper dimensions are usually hierarchical. Verify them step by step:

- unit-cell size
- lattice size
- total aperture
- operating frequency

If one link is wrong, the beam angle and scattering pattern will drift.

## Keep the full-wave process recoverable

For large arrays or long sweeps, prioritize:

- saving the project
- preserving `results/`
- keeping logs
- being able to resume after interruption

Getting a low-cost analytical result first and full-wave later is a normal workflow.

## Export compatibility

Different AEDT versions do not always use the same far-field / RCS report names. Use a try-and-record export path instead of hard-coding one expression name.

## Deliverables

Keep at least these files for paper reproduction:

- `.aedt` project
- CSVs and plots under `results/`
- logs
- Markdown report
- a screenshot or page image from the paper

