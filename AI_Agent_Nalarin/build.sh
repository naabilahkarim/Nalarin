#!/bin/sh
set -eu
./node_modules/.bin/esbuild src/motion.js --bundle --minify --outfile=frontend/move.js --legal-comments=inline
