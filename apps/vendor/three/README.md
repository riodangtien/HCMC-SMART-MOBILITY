# three.js (vendored subset)

- Package: three 0.187.0 from registry.npmjs.org, MIT licence (LICENSE in this folder).
- three-twin.js: esbuild 0.28.2 bundle of entry.js (only the classes the Digital Twin uses, plus OrbitControls).
- Rebuild: `npm i three@0.187.0 esbuild@0.28.2 && npx esbuild entry.js --bundle --format=esm --minify --legal-comments=inline --outfile=three-twin.js`
- sha256: 15dab2ed98bd8edcdc34601ca7ea7a8b7d0d9a919878a0db41eab9efdfd3a6f1

Served locally under /ui/vendor/three/ so the twin works offline. No CDN.
