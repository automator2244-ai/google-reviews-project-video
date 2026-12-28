#!/usr/bin/env bash
# Furniture variant of the online stores video (Bnaya, 28.12): "רהיטים" replaces "ציוד חורף",
# and the search ends on it. Builds from index.html in a temp copy, so index.html stays the one source.
# Output: out/final-shop-furniture.mp4. Usage: ./variant-furniture.sh [snapshot]
set -euo pipefail
cd "$(dirname "$0")"
SRC=$PWD
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
cp -r CLAUDE.md CREDITS.md assets cards hyperframes.json index.html join.sh meta.json package.json "$TMP/"
mkdir "$TMP/out" && cp out/outro.mp4 "$TMP/out/"
cd "$TMP"
python3 - <<'PY'
p = "index.html"
s = open(p, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:60], s.count(a))
    s = s.replace(a, b)
def tile(n, icon, label):
    return f'<div class="cat" id="cat{n}"><div class="cat-ic"><i class="ic" data-icon="{icon}"></i></div><span>{label}</span></div>'
old = [("snowflake", "ציוד חורף"), ("tent", "ציוד קמפינג"), ("backpack", "ציוד לחיילים"), ("flower", "משלוחי פרחים")]
new = [("tent", "ציוד קמפינג"), ("backpack", "ציוד לחיילים"), ("flower", "משלוחי פרחים"), ("sofa", "רהיטים")]
for n, (i, l) in enumerate(old):
    rep(tile(n, i, l), "@@TILE%d@@" % n)
for n, (i, l) in enumerate(new):
    rep("@@TILE%d@@" % n, tile(n, i, l))
rep('const W = ["ציוד חורף", "ציוד קמפינג", "ציוד לחיילים", "משלוחי פרחים"];',
    'const W = ["ציוד קמפינג", "ציוד לחיילים", "משלוחי פרחים", "רהיטים"];')
rep('<div id="s6-search" class="card"><i class="ic" data-icon="search"></i><span>משלוחי פרחים</span></div>',
    '<div id="s6-search" class="card"><i class="ic" data-icon="search"></i><span>רהיטים</span></div>')
sofa = ('<path d="M20 9V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v3"/>'
        '<path d="M2 16a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-5a2 2 0 0 0-4 0v1.5a.5.5 0 0 1-.5.5h-11a.5.5 0 0 1-.5-.5V11a2 2 0 0 0-4 0z"/>'
        '<path d="M4 18v2"/><path d="M20 18v2"/><path d="M12 4v9"/>')
rep("          snowflake: '", "          sofa: '" + sofa + "',\n          snowflake: '")
open(p, "w", encoding="utf-8").write(s)
PY
npx --yes hyperframes@0.8.140 check
if [ "${1:-}" = snapshot ]; then
  npx --yes hyperframes@0.8.140 snapshot --at 1.6,4.6,39.5 --no-end --describe false -o "$SRC/out/snap-furniture"
  exit 0
fi
npx --yes hyperframes@0.8.140 render -q delivery --fps 250/9 -o out/google-reviews-shop-full.mp4
./join.sh
cp out/final-shop.mp4 "$SRC/out/final-shop-furniture.mp4"
echo "out/final-shop-furniture.mp4 ready"
