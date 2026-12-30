# Helping with PlanReader

Thank you. You don't need to write code to help.

## Without code
- **Report a plan, sketch or photo that came out wrong.** Say what you expected. Attach the picture only if it's yours to share, and cover names, phone numbers and addresses first. Issues are public.
- **Tell me what confused you.** If you had to stop and think, that's a problem worth fixing.
- **Send real prices** for your city, with where they came from.
- **Point to open plan collections** from your country, with their licence.

## With code
1. `npm install`, then `npm run build` makes `index.html`.
2. `npm test` must pass.
3. Open a pull request that says what changed for the person using the app.

A few rules keep the app useful:
- It stays one file that works offline. Nothing the person opens may leave their device.
- It must run on an old laptop and an ordinary phone, so small beats clever.
- Words on screen are plain and short.
- New training data needs a licence that allows it, and a line in `CREDITS.md`.
- New accuracy numbers come from drawings the reader never saw, and the bad ones are reported too.
