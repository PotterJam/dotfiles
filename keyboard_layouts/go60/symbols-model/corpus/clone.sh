#!/bin/bash
# usage: clone.sh lang owner/repo  -> /tmp/corpus/repos/owner__repo
lang=$1; r=$2; d=/tmp/corpus/repos/${r/\//__}
[ -d $d ] && exit 0
git clone -q --shallow-since=2026-01-01 --no-tags --single-branch https://github.com/$r.git $d 2>&1 | tail -1
echo "$lang $r $(git -C $d log --format=%h | wc -l) $(du -sm $d/.git | cut -f1)MB $(git -C $d log -1 --format=%cs)"
