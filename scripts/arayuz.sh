#!/usr/bin/env bash
# Arayüzü açar ve kapatır.
#
#   scripts/arayuz.sh ac
#   scripts/arayuz.sh kapat

set -euo pipefail

KOK="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PID_DOSYA="$KOK/artifacts/arayuz.pid"
KAYIT="$KOK/artifacts/arayuz.log"
ADRES="http://localhost:8767"

mkdir -p "$KOK/artifacts"

calisiyor_mu() {
    [[ -f "$PID_DOSYA" ]] && kill -0 "$(cat "$PID_DOSYA")" 2>/dev/null
}

case "${1:-}" in
    ac)
        if calisiyor_mu; then
            echo "Zaten açık: $ADRES"
            exit 0
        fi
        echo "Model yükleniyor..."
        "$KOK/.venv/bin/python" "$KOK/scripts/arayuz.py" >"$KAYIT" 2>&1 &
        echo $! > "$PID_DOSYA"
        for _ in $(seq 1 60); do
            if curl -s -o /dev/null --max-time 1 "$ADRES"; then
                echo "Hazır: $ADRES"
                open "$ADRES" 2>/dev/null || true
                exit 0
            fi
            calisiyor_mu || { tail -n 20 "$KAYIT" >&2; rm -f "$PID_DOSYA"; exit 1; }
            sleep 1
        done
        echo "Açılamadı. Günlük: $KAYIT" >&2
        exit 1
        ;;
    kapat)
        if ! calisiyor_mu; then
            rm -f "$PID_DOSYA"
            echo "Zaten kapalı."
            exit 0
        fi
        pid="$(cat "$PID_DOSYA")"
        kill "$pid" 2>/dev/null || true
        for _ in $(seq 1 10); do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done
        kill -9 "$pid" 2>/dev/null || true
        rm -f "$PID_DOSYA"
        echo "Kapatıldı."
        ;;
    *)
        echo "Kullanım: $(basename "$0") [ac|kapat]" >&2
        exit 1
        ;;
esac
