# LarpScreen

Fake coding screens for TikTok, Reels and Shorts. Type an idea ("AI TikTok clone for dogs"), pick a stack, and it plays a realistic sequence:

1. The project gets set up (install with a progress bar).
2. Code is auto-typed with syntax highlighting, human-like typos and keyboard sounds.
3. It builds and deploys ("✓ Live at https://your-idea.app").
4. Sale notifications pop up with a revenue counter.

Then hit **Record**. You get an `.mp4` file (or `.webm` in Firefox) at 1080×1920, 1920×1080 or 1080×1080, with sound.

It's one static file (`index.html`): no backend, no build step, no dependencies.

## Run it

Open `index.html` in Chrome or Edge, or serve the folder:

```bash
npx serve larpscreen      # or: python3 -m http.server -d larpscreen
```

## Deploy (free)

It's a static page, so any static host works:

- **Cloudflare Pages:** Workers & Pages → Create → Pages → upload the `larpscreen` folder.
- **Netlify Drop:** drag the folder onto app.netlify.com/drop.
- **GitHub Pages:** serve this folder from the repo.

The Pro unlock needs HTTPS. All of these hosts provide it.

## Make money

Free users get a "made with LarpScreen" watermark on their videos. Every video they post advertises the tool. Pro removes the watermark.

1. Create a payment link (for example a Stripe Payment Link, $9 one-time or $5/mo).
2. In `index.html`, find `CONFIG` and paste the link into `paymentLink`. The "Get Pro" button appears.
3. Set the payment link's success message or email to give buyers an unlock code.
4. Add the SHA-256 of each code to `proCodeHashes`:
   ```bash
   printf 'YOUR-CODE' | sha256sum
   ```
   Codes are upper-cased before hashing, so hash the upper-case form.
   Remove the demo code (`LARP-DEMO-2026`) before launch.

**Limitation:** the unlock is checked in the browser, so a technical user could bypass it. That's fine for testing demand. Once it sells, move the check to a small server function (for example a Stripe webhook that issues license keys).

## Customize

- **Scenes:** each stack is the `<script type="text/plain" data-tpl="...">` blocks plus the commands in `buildScript()`. Copy a block to add a stack.
- **Placeholders:** `{{Name}}`, `{{name}}`, `{{slug}}`, `{{snake}}`, `{{title}}`.
- **Line length:** keep code lines under about 50 characters so they fit the 9:16 layout.
- **Themes:** see `THEMES`.

## Notes

- Keep the tab in front while recording. Browsers slow down background tabs.
- Safari can't always record a canvas. Use "Fullscreen" plus the phone or OS screen recorder instead.
