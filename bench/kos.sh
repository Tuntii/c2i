#!/bin/bash
# Dört uygulamayı dönüşümlü ölçer: bash kos.sh [SANİYE] [TUR]
# İstek/sn dolu bir makinede yanıltır; karşılaştırılacak sayı µs/istek:
# sunucunun kendi harcadığı işlemci süresi.
cd "$(dirname "$0")"; s=${1:-3}; tur=${2:-3}
cpu() { awk '{print $14+$15}' /proc/$1/stat; }
declare -A pid
declare -A port=([kemal-app]=4001 [iyi-app]=4002 [uyum-app]=4003 [kemal-iyi-app]=4004)
apps="${APPS:-kemal-app iyi-app uyum-app kemal-iyi-app}"
for a in $apps; do ./$a >/dev/null 2>&1 & pid[$a]=$!; pids="$pids $!"; done
trap 'kill $pids 2>/dev/null' EXIT
sleep 1
for a in $apps; do for y in / /users/7 /json; do echo "$a $y -> $(curl -s -m 3 localhost:${port[$a]}$y)"; done; done
for t in $(seq $tur); do for y in / /users/7 /json; do for a in $apps; do
  once=$(cpu ${pid[$a]})
  r=$(wrk -t2 -c64 -d${s}s --latency http://127.0.0.1:${port[$a]}$y)
  sonra=$(cpu ${pid[$a]})
  echo "$y $a $(echo "$r" | awk -v c=$((sonra-once)) '/requests in/{n=$1} /Requests\/sec/{q=$2} /Non-2xx/{e=$NF} END{printf "%.1f µs/istek  %s istek/sn  hata=%d", c*10000/n, q, e}')"
done; done; done
for p in $pids; do echo "$(cat /proc/$p/comm) RSS $(awk '/VmRSS/{print $2}' /proc/$p/status) kB"; done
