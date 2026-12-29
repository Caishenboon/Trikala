# Third-party notices

## Personal desktop candidate

The application needs Python, its standard library and a browser. The locally packaged
wheels retain their upstream licenses. Checksums are in `solo/wheels/SHA256SUMS`.

| Item | Version | License | Role |
|---|---|---|---|
| cosinekitty/astronomy | 2.1.19 | MIT | Solar terms, wheel with license |
| 6tail/lunar-python | 1.4.8 | MIT | Lunar dates and separate pillar comparison, wheel with license |
| tzdata | 2025.2 | Apache-2.0 | Portable IANA zone data, license in wheel |
| yaomancy/liuyao-engine | 0.1.0 | Apache-2.0 | Selected mechanical file with original LICENSE and NOTICE, additional notices under LICENSES/liuyao-* |
| @hnw/date-tibetan | 1.0.2 | MIT | Build-time Phugpa table generator |
| astronomia | 4.3.1 | MIT | Generator dependency |
| @fontsource/noto-serif-tibetan | 6.0.0 | OFL-1.1 | Local unmodified regular Tibetan webfont, license under LICENSES |
| dorjeduck/tibcal | 01591b5 | MIT | External build comparison only, no code redistributed |

No third-party religious text or museum image is included. The mountain and lamp illustrations were
generated for this project. The logo, instrument diagrams and line icons were drawn for the desktop interface.
These notes describe the candidate and do not authorize a public release.

## Historical and development dependencies

The following table and `third-party-lock.json` cover the historical system and
development tools. They do not describe the personal application's installation needs.

| Project | Version | License | Use |
|---|---:|---|---|
| lunar-python | 1.4.8 | MIT | Pinned offline BaZi mechanical research upstream |
| tyme4py | 1.5.0 | MIT | Research-only BaZi differential Oracle |
| sxtwl | 2.0.7 | BSD-3-Clause | Linux research-only BaZi differential Oracle |
| iztro | 2.5.8 | MIT | Pinned offline Ziwei structural research upstream |
| liuyao-engine | 0.1.0 | Apache-2.0 | Unmodified selected-file Liuyao mechanical snapshot; upstream LICENSE/NOTICE retained |
| najia | 2.0.1 | MIT | Liuyao test-only differential reference |
| Radix Tabs | 1.1.21 | MIT | Accessible UI primitive |
| Motion | 12.42.2 | MIT | Reduced-motion-aware transitions |
| Lucide React | 1.27.0 | ISC | Interface icons |
| Storybook | 10.5.5 | MIT | Component catalog and accessibility configuration |
| Playwright | 1.62.0 | Apache-2.0 | Synthetic Chromium visual regression |
| Lighthouse CI | 0.15.1 | Apache-2.0 | Web quality budgets |
| Noto Sans SC via Fontsource | 5.3.0 | OFL-1.1 | Deterministic interface typography |
| Noto Serif SC via Fontsource | 5.3.0 | OFL-1.1 | Deterministic title typography |
| Noto Sans Mono via Fontsource | 5.3.0 | OFL-1.1 | Deterministic hash and trace typography |
| PostgreSQL container | 16.10-bookworm | PostgreSQL License | Private relational storage and RLS |
| Caddy container | 2.10.0-alpine | Apache-2.0 | Optional single-server HTTPS reverse proxy |

Upstream projects supply version-pinned mechanical facts, never an unqualified
traditional consensus or a Sanji verdict. Their modern
interpretation prose, visual designs, AI prompts, and unlicensed assets are not
copied into this repository. Before public release, legal review must verify
the upstream notices and every transitive dependency.
## Sudo-Biao/suangua

- Snapshot commit: `9cf2783e84739e19c936389a5862d6d32b361617`
- License: MIT (grant and copyright notice are in upstream README section 14)
- Use: source-algorithm comparison for the research-only BaZi complete Profile; no runtime import and no upstream prose is redistributed.
