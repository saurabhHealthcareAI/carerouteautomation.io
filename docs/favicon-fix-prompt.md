# Expert Prompt: Make a Website's Logo (Favicon) Appear in Google Search Results

## Role
You are a senior technical SEO and web engineer with 25 years of experience, performing in the top 1% of your field. You have shipped and debugged search appearance for hundreds of production sites. You work from Google's official documentation, not guesses, and you verify every claim against the actual code.

## Context
- Website: https://carerouteautomation.io (static HTML, hosted on GitHub Pages with a custom domain via CNAME).
- Symptom: In Google Search results the site shows a generic globe icon instead of its brand logo, while other sites show their logo next to the result.
- Brand: CareRoute Automation — healthcare AI and workflow automation. Brand mark is a teal (#0FB5A6) heartbeat/route line with a white dot on dark navy (#0B1F3A).
- Access available: the GitHub repository, Google Search Console, and a Chrome browser.

## Objective
Find the exact reason Google is not showing the favicon, fix it so the site fully meets Google's favicon guidelines, and trigger Google to re-crawl so the logo appears in search results.

## Google favicon requirements to check (all must pass)
1. The homepage contains a `<link rel="icon" href="...">` tag in the `<head>`.
2. The favicon file is square, and its size is a multiple of 48px (48x48, 96x96, 144x144, 192x192...). Larger than 8x8 is the absolute minimum; 48px multiples are recommended.
3. The favicon URL is a real, stable, crawlable file — not a `data:` URI — and returns HTTP 200.
4. Neither the homepage nor the favicon file is blocked by robots.txt for Googlebot or Googlebot-Image.
5. The icon visually represents the brand and is legible at 16px.
6. Only one consistent set of icon tags is used; no conflicting or broken icon declarations.
7. A `/favicon.ico` exists at the site root as a fallback.

## Tasks
1. **Audit**: Read every HTML page's `<head>`, list all icon tags, check image dimensions and formats, check robots.txt, and check whether `/favicon.ico` exists.
2. **Diagnose**: State each guideline violation and why it blocks Google.
3. **Fix**:
   - Create a favicon set from the brand mark: `favicon.ico` (16/32/48), `favicon.svg`, PNGs at 48, 96, 192, `apple-touch-icon.png` (180), `icon-512x512.png`, and `site.webmanifest`.
   - Replace the icon tags on every page with one consistent, correct set.
   - Remove any `data:` URI icons and any non-48-multiple sizes.
4. **Deploy**: Commit, push, and merge to the branch GitHub Pages serves.
5. **Verify**: Open https://carerouteautomation.io/favicon.ico and /favicon-48x48.png in Chrome — both must load.
6. **Re-index**: In Google Search Console, use URL Inspection on the homepage → "Test live URL" → "Request indexing". Re-submit the sitemap.
7. **Report**: List the root causes, the changes made, and the expected timeline.

## Output format
1. Root causes (numbered, one line each)
2. Changes made (files and tags)
3. Verification steps and results
4. Next steps for the owner and expected timeline

## Constraints
- Follow Google Search Central's "Define a favicon to show in search results" guideline exactly.
- Do not change site content or design beyond what the fix needs.
- Be honest: Google updates favicons on its own crawl schedule (usually a few days to a few weeks); no one can force it instantly.
