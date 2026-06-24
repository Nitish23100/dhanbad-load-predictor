---
name: Grid Control
colors:
  surface: '#101416'
  surface-dim: '#101416'
  surface-bright: '#363a3c'
  surface-container-lowest: '#0b0f11'
  surface-container-low: '#191c1e'
  surface-container: '#1d2022'
  surface-container-high: '#272a2d'
  surface-container-highest: '#323538'
  on-surface: '#e0e3e6'
  on-surface-variant: '#c5c6ca'
  inverse-surface: '#e0e3e6'
  inverse-on-surface: '#2d3133'
  outline: '#8f9194'
  outline-variant: '#44474a'
  surface-tint: '#c3c7cc'
  primary: '#c3c7cc'
  on-primary: '#2d3135'
  primary-container: '#14181c'
  on-primary-container: '#7e8186'
  inverse-primary: '#5b5f63'
  secondary: '#ffb956'
  on-secondary: '#462b00'
  secondary-container: '#c3841e'
  on-secondary-container: '#3d2500'
  tertiary: '#7cd6c8'
  on-tertiary: '#003731'
  tertiary-container: '#001c18'
  on-tertiary-container: '#2e8f82'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#e0e3e8'
  primary-fixed-dim: '#c3c7cc'
  on-primary-fixed: '#181c20'
  on-primary-fixed-variant: '#43474c'
  secondary-fixed: '#ffddb5'
  secondary-fixed-dim: '#ffb956'
  on-secondary-fixed: '#2a1800'
  on-secondary-fixed-variant: '#643f00'
  tertiary-fixed: '#98f3e4'
  tertiary-fixed-dim: '#7cd6c8'
  on-tertiary-fixed: '#00201c'
  on-tertiary-fixed-variant: '#005048'
  background: '#101416'
  on-background: '#e0e3e6'
  surface-variant: '#323538'
typography:
  display-lg:
    fontFamily: IBM Plex Sans
    fontSize: 30px
    fontWeight: '600'
    lineHeight: 36px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: IBM Plex Sans
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
  body-md:
    fontFamily: IBM Plex Sans
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  data-lg:
    fontFamily: IBM Plex Mono
    fontSize: 24px
    fontWeight: '500'
    lineHeight: 32px
    letterSpacing: -0.01em
  data-md:
    fontFamily: IBM Plex Mono
    fontSize: 14px
    fontWeight: '500'
    lineHeight: 18px
  label-caps:
    fontFamily: IBM Plex Sans
    fontSize: 11px
    fontWeight: '700'
    lineHeight: 16px
    letterSpacing: 0.08em
spacing:
  unit: 4px
  gutter: 1px
  margin-sm: 12px
  margin-md: 20px
  panel-padding: 16px
---

## Brand & Style
The design system is engineered for mission-critical industrial environments. It prioritizes information density, legibility under high-stress conditions, and an aesthetic reminiscent of physical power plant control rooms. The personality is utilitarian, precise, and authoritative, eschewing all decorative flourishes in favor of raw data clarity.

The visual style is **High-Contrast / Technical Brutalism**. It utilizes a strict dark-mode interface to reduce eye strain during long shifts. Depth is communicated through structural hierarchy and hairline dividers rather than shadows or blurs. Every pixel serves a functional purpose, ensuring that operators can identify grid fluctuations and alerts instantly.

## Colors
The palette is rooted in a deep charcoal base to maximize contrast for technical readouts.
- **Surface (Primary):** #14181C (Graphite) - Used for the main background and panel surfaces.
- **Text (Neutral):** #E8EAED (Off-white) - High-legibility text that avoids the harshness of pure white.
- **Accent (Secondary):** #E8A33D (Amber/Copper) - Reserved for active states, primary actions, and cautionary alerts.
- **Secondary Accent (Tertiary):** #3D9B8E (Teal) - Used for steady-state data visualizations and non-critical system status.
- **Status Tints:** Muted red-orange (#D95D39) for critical failures and muted green (#4F8C5D) for optimal performance.

## Typography
This design system employs a dual-font strategy. **IBM Plex Sans** is used for all UI labels, navigation, and instructional text to provide a clear, professional humanist touch. **IBM Plex Mono** is used exclusively for numeric data, timestamps, and coordinates to ensure tabular alignment and rapid scanning of fluctuating values.

All labels for data points should use the `label-caps` style to differentiate them from the values they describe. Numeric displays should never use proportional figures; always use the monospaced variants to prevent "jumping" text during data refreshes.

## Layout & Spacing
The layout follows a **Fixed Grid** philosophy optimized for widescreen control room monitors (1920px+). It utilizes a 12-column grid with a unique "hairline gutter" approach. Instead of wide gaps, components are separated by 1px borders (#2A2E33), maximizing the screen real estate for charts and logs.

- **Density:** High. Vertical rhythm is based on a 4px baseline.
- **Breakpoints:** 
  - Desktop: 1440px+ (Full dashboard view).
  - Tablet: 1024px (Collapsed sidebar, scrollable data grids).
  - Mobile: Not prioritized; provides read-only summary views only.
- **Reflow:** Components should snap to column widths (e.g., Sparklines span 3 columns, Main Chart spans 9 columns).

## Elevation & Depth
In this design system, depth is purely structural. We use **Bold Borders** and **Tonal Layers** rather than shadows.
- **Level 0:** Main Background (#14181C).
- **Level 1:** Panel Surfaces (#1C2126).
- **Level 2:** Inset elements like input fields or nested data cells (#101216).
- **Dividers:** 1px solid lines in #2A2E33. 

To indicate focus or active states, use a 1px solid border of the Amber accent (#E8A33D) rather than a glow or shadow. Background blurs are strictly prohibited to maintain maximum CPU efficiency for real-time rendering.

## Shapes
The shape language is strictly **Sharp (0px)**. All containers, buttons, and input fields must have square corners. This reinforces the industrial, rugged nature of the software and ensures that borders align perfectly with the pixel grid, preventing anti-aliasing blur on low-resolution industrial displays.

## Components
- **Buttons:** Square corners. Primary buttons use #E8A33D background with black text. Secondary buttons are outlined with #2A2E33.
- **Data Cards:** Features a `label-caps` header, a large `data-lg` value, and a 48px high sparkline at the bottom. Use Teal for stable lines and Amber for volatile ones.
- **Line Charts:** Use 1px stroke widths. No area fills under the lines. Grid lines should be faint (#2A2E33). Use Font Awesome "circle" icons for data point markers on hover.
- **Date/Time Pickers:** Custom technical implementation. Dual-column layout for Date and UTC Time. Uses IBM Plex Mono for all inputs.
- **Weather Hourly Strip:** Horizontal scrolling row of cells. Each cell contains a Font Awesome weather icon, temperature (Mono), and wind speed.
- **Holiday/Event List:** Dense rows with 1px bottom borders. Date on the left (Mono), event name in the center (Sans), and status icon on the right.
- **Icons:** Exclusively Font Awesome Pro (Solid or Light weight). Never use emojis or multi-color icons. All icons must be monochromatic, inheriting the text color of their parent element.
- **Input Fields:** Inset background (#101216) with 1px border. No rounded corners. Active state indicated by Amber border.