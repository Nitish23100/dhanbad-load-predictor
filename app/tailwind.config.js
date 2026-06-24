/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./static/**/*.{html,js}", "./templates/**/*.{html,js}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
          "tertiary-container": "#001c18",
          "surface-container-highest": "#323538",
          "surface-bright": "#363a3c",
          "on-tertiary": "#003731",
          "outline-variant": "#44474a",
          "on-secondary-container": "#3d2500",
          "background": "#101416",
          "outline": "#8f9194",
          "surface-dim": "#101416",
          "error-container": "#93000a",
          "on-surface-variant": "#c5c6ca",
          "secondary-fixed": "#ffddb5",
          "inverse-surface": "#e0e3e6",
          "surface-container": "#1d2022",
          "tertiary": "#7cd6c8",
          "surface-container-lowest": "#0b0f11",
          "primary-container": "#14181c",
          "surface-variant": "#323538",
          "on-primary": "#2d3135",
          "on-tertiary-fixed-variant": "#005048",
          "primary-fixed-dim": "#c3c7cc",
          "inverse-on-surface": "#2d3133",
          "on-secondary-fixed-variant": "#643f00",
          "on-primary-container": "#7e8186",
          "primary-fixed": "#e0e3e8",
          "on-primary-fixed-variant": "#43474c",
          "inverse-primary": "#5b5f63",
          "surface-tint": "#c3c7cc",
          "on-surface": "#e0e3e6",
          "on-error": "#690005",
          "on-primary-fixed": "#181c20",
          "tertiary-fixed": "#98f3e4",
          "on-background": "#e0e3e6",
          "secondary-container": "#c3841e",
          "surface": "#101416",
          "primary": "#c3c7cc",
          "surface-container-low": "#191c1e",
          "error": "#ffb4ab",
          "secondary-fixed-dim": "#ffb956",
          "on-tertiary-container": "#2e8f82",
          "on-secondary": "#462b00",
          "on-error-container": "#ffdad6",
          "tertiary-fixed-dim": "#7cd6c8",
          "on-secondary-fixed": "#2a1800",
          "on-tertiary-fixed": "#00201c",
          "secondary": "#ffb956",
          "surface-container-high": "#272a2d"
      },
      spacing: {
          "unit": "4px",
          "margin-sm": "12px",
          "panel-padding": "16px",
          "margin-md": "20px",
          "gutter": "1px"
      },
      fontFamily: {
          "headline-md": ["IBM Plex Sans"],
          "display-lg": ["IBM Plex Sans"],
          "body-md": ["IBM Plex Sans"],
          "data-lg": ["IBM Plex Mono"],
          "data-md": ["IBM Plex Mono"],
          "label-caps": ["IBM Plex Sans"]
      }
    }
  }
}
