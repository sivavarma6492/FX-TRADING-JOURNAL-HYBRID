# FX Trading Journal Hybrid 7.1.4 — Premium Liquid Panels

## The actual panel now moves
Move the pointer horizontally or vertically across a visible journal card. It stretches and subtly moves in that direction, its corners change curvature, and a full-surface light field flows with a damped spring wake. When the pointer stops, the card settles and its original inline styling is restored. It is no longer only a bottom-edge wave.

## Appearance
Open **Appearance > Liquid Glass effects > Water effect style**.
- **Premium liquid panels (recommended):** full-panel elastic geometry and reflection motion.
- **Calm water waves (edge only):** previous 7.1.3 effect.
- **Soft shimmer** and **Classic ripples:** other previous styles.

Suggested start: intensity **65%**, speed **50%**, reflection **48%**. Increase intensity for stronger movement or enable performance mode for less motion. Quiet charts & tables is enabled by default. Touch taps also animate; system reduced-motion settings and the global Off switch are supported.

An upgrade from 7.1.3 automatically selects the new effect if the previous style was edge waves. Existing default numbers change to the new defaults; custom slider values, theme, explicit shimmer/ripple alternatives and Off state are retained. Once upgraded, all four styles stay selectable.

The deformation is deliberately bounded: numbers have no artificial change, pointer targets remain ordinary browser elements, and no broker iframe, entire scrollable workspace or quiet chart/table is distorted. No physics-based scene refraction is used.

## Upgrade
Back up the existing journal, close it, run the 7.1.4 Windows installer without uninstalling; use the same signed APK update on Android. Confirm saved records and configurations. See INSTALLATION.md and TEST-REPORT.md.
