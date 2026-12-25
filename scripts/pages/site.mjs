// Addresses shared by every generated file.
export const SITE = 'https://technoetic.github.io/reference-atlas/';
export const SITE_NAME = 'Reference Atlas';
export const BASE_PATH = new URL(SITE).pathname;

export const THEME_COLOR = '#10130f';

const mark = [
  "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>",
  `<rect width='64' height='64' rx='16' fill='${THEME_COLOR}'/>`,
  "<circle cx='32' cy='32' r='22' fill='none' stroke='#d3fc70' stroke-width='3'/>",
  "<text x='20' y='44' font-family='Arial,sans-serif' font-size='34' font-weight='800' fill='#f4f5ed'>r</text>",
  "<text x='36' y='26' font-family='Arial,sans-serif' font-size='18' font-weight='800' fill='#d3fc70'>↗</text>",
  '</svg>',
].join('');
export const FAVICON = `data:image/svg+xml,${encodeURIComponent(mark).replaceAll("'", '%27')}`;
