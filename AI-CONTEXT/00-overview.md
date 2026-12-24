# 00 Overview: Ishrat-Portfolio

Verified 2026-12-25 by reading the source and running lint, tsc, build and browser checks.

| Item | Fact | Source |
|---|---|---|
| What it is | One-page personal portfolio plus a contact API | `src/app/page.tsx` |
| Stack | Next.js 16 App Router, React 19, TypeScript, Tailwind v4 (CSS config only), nodemailer 11 | `package.json` |
| Layout | Sections in `src/app/components/`, all content in `src/data.ts`, styles in `src/app/globals.css` | |
| API | `POST /api/contact`: validates, HTML-escapes, sends over SMTP (`EMAIL_*`, see `.env.example`) | `src/app/api/contact/route.ts` |
| Theme | Inline pre-paint script plus `ThemeToggle`; key `theme` in localStorage | `src/app/layout.tsx` |
| Run / test / build | `npm run dev`, `npm run lint`, `npm run build`; there is no test suite | `package.json` |

## Gotchas

* Custom CSS in `globals.css` is unlayered, so it beats Tailwind utilities. Do not add bare element rules such as `button { font: inherit }`.
* Tailwind v4: a font variable needs `font-[family-name:var(--x)]`; `font-[var(--x)]` compiles to `font-weight`.
* Nav links are prefixed with `/` away from the home page, because the sections exist only there.
* `next dev` (16.5) writes an `AGENTS.md` into the project root unless `agentRules: false` is set.
* GitHub account is `ishrat-swe` (the old `Ishrat2413` returns 404).
* Source files use CRLF line endings. Preserve them; a script that rewrites a file can silently switch it to LF.
