#!/usr/bin/env bash
# Launch with an approved dependency setup even when Python is not installed yet.
set -u
cd -- "$(dirname -- "${BASH_SOURCE[0]}")" || exit 1

case "${LC_ALL:-${LC_MESSAGES:-${LANG:-en}}}" in
    de*) ask='Fehlende Systempakete installieren?'; cancel='Einrichtung abgebrochen.'; failed='Systempakete konnten nicht eingerichtet werden.' ;;
    it*) ask='Installare i pacchetti di sistema mancanti?'; cancel='Configurazione annullata.'; failed='Impossibile installare i pacchetti di sistema.' ;;
    pl*) ask='Zainstalować brakujące pakiety systemowe?'; cancel='Konfiguracja anulowana.'; failed='Nie udało się zainstalować pakietów systemowych.' ;;
    tr*) ask='Eksik sistem paketleri kurulsun mu?'; cancel='Kurulum iptal edildi.'; failed='Sistem paketleri kurulamadı.' ;;
    el*) ask='Εγκατάσταση των πακέτων συστήματος που λείπουν;'; cancel='Η εγκατάσταση ακυρώθηκε.'; failed='Η εγκατάσταση των πακέτων συστήματος απέτυχε.' ;;
    *) ask='Install the missing system packages?'; cancel='Setup cancelled.'; failed='Could not install the system packages.' ;;
esac

find_python() {
    local candidate
    for candidate in "$@" python3 python; do
        if command -v "$candidate" >/dev/null 2>&1 &&
            "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
            python_cmd=$candidate
            return
        fi
    done
    python_cmd=
}

preferred=()
if [[ -n ${WSL_DISTRO_NAME:-} ]] || grep -qi microsoft /proc/sys/kernel/osrelease 2>/dev/null; then
    preferred+=(.venv-wsl/bin/python)
fi
preferred+=(.venv/bin/python)
find_python "${preferred[@]}"
# Once Python is available, the shared resolver handles all Git candidates
# and prompts only when none supports both merge commands.
cli_mode=false
[[ ${1:-} == --cli || ${1:-} == cli ]] && cli_mode=true
if [[ -z $python_cmd ]]; then
    missing=(Python)
    if [[ $cli_mode == false ]]; then
        command -v git >/dev/null 2>&1 || missing+=(Git)
    fi
    printf '%s\n' "${missing[@]}"
    for arg in "$@"; do [[ $arg != --check-only ]] || exit 1; done
    printf '%s [yes/no] ' "$ask"
    read -r answer || exit 3
    case "${answer,,}" in
        yes|y|ja|j|si|sì|tak|evet|e|ναι|ν) ;;
        *) printf '%s\n' "$cancel"; exit 3 ;;
    esac
    prefix=()
    if (( EUID != 0 )); then prefix=(sudo); fi
    packages=()
    if command -v apt-get >/dev/null 2>&1; then
        [[ -n $python_cmd ]] || packages+=(python3 python3-venv)
        if [[ $cli_mode == false ]] && ! command -v git >/dev/null 2>&1; then packages+=(git); fi
        if ! "${prefix[@]}" apt-get install -y "${packages[@]}"; then
            "${prefix[@]}" apt-get update &&
                "${prefix[@]}" apt-get install -y "${packages[@]}" || exit 1
        fi
    elif command -v dnf >/dev/null 2>&1; then
        [[ -n $python_cmd ]] || packages+=(python3 python3-pip)
        if [[ $cli_mode == false ]] && ! command -v git >/dev/null 2>&1; then packages+=(git); fi
        "${prefix[@]}" dnf install -y "${packages[@]}" || exit 1
    else
        printf '%s\n' "$failed" >&2
        exit 1
    fi
    find_python "${preferred[@]}"
fi

if [[ -z $python_cmd ]]; then
    printf '%s\n' "$failed" >&2
    exit 1
fi
exec "$python_cmd" first_start.py "$@"
