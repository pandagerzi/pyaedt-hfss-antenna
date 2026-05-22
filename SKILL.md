---
name: pyaedt-hfss-antenna
description: Use when the user wants HFSS / AEDT antenna or RF simulations driven by PyAEDT, including S-parameters, far-field, gain, efficiency, RCS, frequency sweeps, parametric sweeps, or paper/figure reproduction with HFSS.
---

# pyaedt-hfss-antenna

Use this skill for HFSS / RF simulation work driven by PyAEDT.

## Trigger

- HFSS / AEDT / PyAEDT / `ansys.aedt.core`
- S-parameter, far-field, gain, efficiency, RCS
- frequency sweep or parametric sweep
- paper / figure reproduction that needs HFSS

## Main flow

1. Check the local AEDT / Python / PyAEDT environment.
2. Open or create the project with `Hfss(...)`.
3. Build geometry with variables first.
4. Assign boundaries, ports, or excitations.
5. Configure setup and sweep.
6. Run solve.
7. Export S-parameters, far-field, RCS, or plots.
8. Save the project and release AEDT.

## Keep in mind

- Use absolute paths.
- Save before release.
- Prefer `non_graphical=True` for batch work.
- Prefer the templates in `templates/` for common tasks.
- For reproduction tasks, read `references/reproduction-notes.md` first.

