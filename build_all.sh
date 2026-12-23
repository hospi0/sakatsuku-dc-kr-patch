#!/bin/bash
# 전체 빌드(차례 고정). 그림 되풀이는 work/gfxcache 가 있으면 1분 안쪽
set -eo pipefail
export PYTHONIOENCODING=utf-8 PYTHONUTF8=1
cd "$(dirname "$0")"
python tools/build_bcast.py | tail -3
python tools/build_text.py > work/bt.txt; head -1 work/bt.txt; grep -q "실패 \[\]" work/bt.txt
python tools/build_extra.py | tail -1
python tools/build_game.py | tail -2
python tools/build_nentry.py
python tools/build_songs.py
python tools/build_names.py | tail -1
python tools/build_font.py | tail -2
python tools/build_gfx.py | tail -3
python tools/build_disc.py
