# Rebuild the visual story

The pages and films are already in this release. To regenerate them locally, work in a copy because the build writes the finished HTML files at the repository root. The renderer replaces the covers and optionally the two MP4 files. Run the following from this directory with Node.js and npm installed. The browser steps also need Google Chrome. Film encoding uses ffmpeg with libx264.

```sh
npm install
node abyss/build.mjs
node abyss/test.mjs '' film
node abyss/render.mjs render
```

The strict TypeScript build embeds the measured values in the HTML. The film has 648 frames at 24 fps, rendered from the same tables and the two satellite image excerpts in the parent directory. Differences in system fonts and encoders can affect the rendered files. The numerical reproduction uses Python and does not depend on this build.

See [sources and reuse](../README.md#sources-and-reuse) for credits and licence terms.
