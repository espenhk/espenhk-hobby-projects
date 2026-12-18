# discus-analysis

An interactive physics model of a discus throw, built to answer one question:
why do elite throwers release the discus with a *negative* angle of attack,
when a discus makes zero lift at α = 0 and negative lift below it?

`DiscusAngleOfAttack.jsx` is the source: a self-contained React component
(RK4 trajectory integration + lift/drag/moment coefficient curves fit to
published wind-tunnel behaviour, four linked SVG charts, a validation panel
checked against values from the literature, and a caveats section spelling
out what's published vs. tuned vs. left out).

## Published version

The component is published as a mobile-viewable POC at
[`docs/discus-analysis/`](../docs/discus-analysis/) — live at
`https://espenhk.github.io/espenhk-hobby-projects/discus-analysis/` once
merged to `main`. That's a single self-contained `index.html` (React, the Tailwind CSS it
uses and the compiled component are all inlined; no CDN, no in-browser
compile). It is generated from this source file, so after editing
`DiscusAngleOfAttack.jsx` rebuild and commit the result:

```bash
cd discus-analysis
npm install
npm run build   # writes ../docs/discus-analysis/index.html
```

The build (esbuild + Tailwind CLI, versions pinned in `package.json`) is a
one-off tool for this page, option A in `docs/README.md`; nothing under
`docs/` needs it at runtime.

## Sources

- Hubbard, M. & Cheng, K. B. — *Optimal discus trajectories*. Journal of
  Biomechanics, 2007.
- Seo, K., Shimoyama, K., Ohta, K., Ohgi, Y. & Kimura, Y. — *Aerodynamic
  behavior of a discus*. Procedia Engineering, 2012.
- Frohlich, C. — *Aerodynamic effects on discus flight*. American Journal of
  Physics, 1981.
- Leigh, S. & Yu, B. — Journal of Biomechanics, 2010.
