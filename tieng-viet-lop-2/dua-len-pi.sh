#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
npm run build && rsync -a --delete dist/ "${PI:-wanbi@pi-hoc-vui}:hoc/tieng-viet-lop-2/dist/"
