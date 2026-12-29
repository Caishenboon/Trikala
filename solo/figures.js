// Decorative engravings only. Report values come from the stored engine output.
const repeat = (n, draw) => Array.from({ length: n }, (_, i) => draw(i)).join("");
const ring = (r, opacity, dash = "") =>
  `<circle r="${r}" opacity="${opacity}"${dash ? ` stroke-dasharray="${dash}"` : ""}/>`;
const spark = (x, y, size = 1) =>
  `<path transform="translate(${x} ${y}) scale(${size})" fill="currentColor" stroke="none" d="M0-6Q.6-.6 5 0 .6.6 0 6-.6.6-5 0-.6-.6 0-6"/>`;
const ticks = (count, r) =>
  `<g stroke-width=".65" opacity=".72">${repeat(count, (i) =>
    `<path transform="rotate(${i * 360 / count})" d="M0 -${r}v${i % 6 ? 2 : 5}"/>`,
  )}</g>`;

function tablets() {
  return `${ring(45, .42)}${ring(39, .6, "1 3")}
    <path d="M-50 0 0-50 50 0 0 50Z" opacity=".42"/>
    ${repeat(4, (i) => `<g transform="translate(${(i-1.5)*17} 0)">
      <rect x="-6.5" y="-25" width="13" height="50" rx="1" fill="#171a22"/>
      <path d="M-6-21H6M-6 21H6M0-17v7M0 10v7" opacity=".62"/>
      <text y="4" fill="currentColor" stroke="none" text-anchor="middle" font-size="11">${"年月日时"[i]}</text>
    </g>`)}
    ${spark(0,-45,.85)}${spark(0,45,.85)}${spark(-45,0,.5)}${spark(45,0,.5)}`;
}

function constellation() {
  const stars = [[-32,-15],[-17,-13],[-9,-4],[2,1],[9,15],[28,12],[29,-6]];
  return `${ring(45,.48)}${ring(39,.54,"1 3")}${ring(26,.32)}
    <ellipse rx="54" ry="19" transform="rotate(-35)" opacity=".5"/>
    <ellipse rx="48" ry="20" transform="rotate(65)" opacity=".35"/>
    <path d="M-32-15-17-13-9-4 2 1 9 15 28 12 29-6 2 1" stroke-width="1.3"/>
    ${stars.map(([x,y],i) => `<circle cx="${x}" cy="${y}" r="2.4" fill="currentColor" stroke="none"/>${spark(x,y,i===3||i===6?1.35:.86)}`).join("")}
    ${spark(-18,24,.75)}${spark(6,-32,.67)}${spark(-39,8,.36)}${spark(33,-28,.5)}`;
}

function coins() {
  const coin = (x,y,angle) => `<g transform="translate(${x} ${y}) rotate(${angle})">
    <circle r="21.5" fill="#102322" stroke-width="1.25"/>${ring(18.6,.83)}${ring(15.8,.6,".9 2.1")}
    <rect x="-6" y="-6" width="12" height="12" fill="#08131b"/>
    ${repeat(4, (i)=>`<path d="M-4 -11Q0-14 4-11M-2-10H2" transform="rotate(${90*i})"/>`)}
  </g>`;
  return `${ring(46,.52,"2 3")}${ring(40,.37)}${coin(-18,-12,-25)}${coin(16,-11,14)}${coin(-2,17,-9)}
    ${spark(-38,18,.8)}${spark(31,24,.65)}${spark(7,-41,.6)}`;
}

const motifs = { 八字: tablets, 紫微: constellation, 易经: coins };
export function engraving(mode) {
  return `<svg class="engraving" viewBox="-56 -56 112 112" fill="none" stroke="currentColor" stroke-width=".9" aria-hidden="true" focusable="false">${motifs[mode]()}</svg>`;
}

// Shared scale around the four pillars, centre of the twelve palaces and hexagrams.
export function dial() {
  return `<svg class="dial" viewBox="-112 -112 224 224" fill="none" stroke="currentColor" stroke-width=".55" aria-hidden="true" focusable="false">
    ${ring(104,.75)}${ring(98,.55)}${ring(86,.55,"1 3")}${ring(78,.38)}
    ${ticks(120,98)}
    <path d="M-112 0 0-112 112 0 0 112Z" opacity=".55"/>
    ${repeat(4, i => `<g transform="rotate(${i*90})">${spark(0,-104,.8)}</g>`)}
  </svg>`;
}
