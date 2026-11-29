#!/bin/bash
# Fetch recent (2026) GitHub issue/PR comment bodies as a conversational-English sample.
# usage: fetch_comments.sh outdir  (needs gh auth)
out=${1:-/tmp/corpus/chat}; mkdir -p $out
for r in elixir-lang/elixir phoenixframework/phoenix elixir-ecto/ecto dotnet/aspnetcore dotnet/runtime jellyfin/jellyfin microsoft/vscode microsoft/TypeScript facebook/react react/react nodejs/node vercel/next.js sveltejs/svelte vitejs/vite angular/angular elixir-lang/expert livebook-dev/livebook ppy/osu; do
  for p in 1 2 3; do
    gh api "repos/$r/issues/comments?since=2026-01-01T00:00:00Z&sort=created&direction=desc&per_page=100&page=$p" --jq '.[] | select(.user.type=="User") | .body' > $out/${r/\//__}.$p.txt 2>/dev/null
  done
done
