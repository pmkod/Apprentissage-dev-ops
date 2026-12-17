#!/usr/bin/env bash
# ==============================================================================
# check_devops_env.sh — Diagnostic en lecture seule d'un poste DevOps local
# Point 3.7 — Organisation d'un laboratoire DevOps local reproductible
#
# Compatibilité : macOS (Darwin) et Linux (Ubuntu/Debian/RHEL/WSL2)
# Sécurité      : Lecture seule stricte. Ne modifie aucun fichier, n'installe
#                 aucun paquet et n'affiche aucun secret ni donnée personnelle.
# ==============================================================================

set -euo pipefail

# --- Fonctions utilitaires ----------------------------------------------------

print_header() {
    printf '\n=== %s ===\n' "$1"
}

check_tool() {
    local label="$1"
    local cmd="$2"
    local required="$3"
    shift 3

    if command -v "$cmd" >/dev/null 2>&1; then
        local ver
        ver="$("$cmd" "$@" 2>&1 | awk 'NF {print; exit}' | tr -d '\r' || true)"
        if [[ -z "$ver" ]]; then
            ver="installé (version non détectée)"
        fi
        printf '  [OK]       %-14s : %s\n' "$label" "$ver"
        return 0
    else
        if [[ "$required" == "required" ]]; then
            printf '  [MANQUANT] %-14s : non trouvé dans PATH (requis)\n' "$label"
            MISSING_REQUIRED=$((MISSING_REQUIRED + 1))
        else
            printf '  [ABSENT]   %-14s : non installé (optionnel)\n' "$label"
        fi
        return 0
    fi
}

get_host_resources() {
    local os_name arch cpu_count ram_info disk_free distro_info
    os_name="$(uname -s)"
    arch="$(uname -m)"
    cpu_count="inconnu"
    ram_info="inconnu"
    distro_info="$os_name"

    if [[ "$os_name" == "Darwin" ]]; then
        local mac_ver
        mac_ver="$(sw_vers -productVersion 2>/dev/null || echo 'inconnu')"
        distro_info="macOS ${mac_ver}"
        cpu_count="$(sysctl -n hw.ncpu 2>/dev/null || echo 'inconnu')"
        local mem_bytes
        mem_bytes="$(sysctl -n hw.memsize 2>/dev/null || echo '0')"
        if [[ "$mem_bytes" -gt 0 ]]; then
            ram_info="$((mem_bytes / 1024 / 1024 / 1024)) Go"
        fi
    elif [[ "$os_name" == "Linux" ]]; then
        if [[ -r /etc/os-release ]]; then
            # Extraction sûre sans exécuter (source) le fichier arbitrairement
            distro_info="$(awk -F= '/^PRETTY_NAME=/{gsub(/^"|"$/, "", $2); print $2; exit}' /etc/os-release)"
        fi
        if command -v nproc >/dev/null 2>&1; then
            cpu_count="$(nproc)"
        fi
        if [[ -r /proc/meminfo ]]; then
            local mem_kb
            mem_kb="$(awk '/^MemTotal:/{print $2; exit}' /proc/meminfo)"
            if [[ -n "$mem_kb" ]]; then
                ram_info="$((mem_kb / 1024 / 1024)) Go ($((mem_kb / 1024)) Mo)"
            fi
        fi
    fi

    disk_free="$(df -h "$HOME" 2>/dev/null | awk 'NR==2 {print $4 " disponibles sur " $2 " (" $5 " utilisés)"}' || echo 'inconnu')"

    printf '  Système       : %s\n' "$distro_info"
    printf '  Noyau         : %s\n' "$(uname -r)"
    printf '  Architecture  : %s\n' "$arch"
    printf '  CPU logiques  : %s\n' "$cpu_count"
    printf '  RAM totale    : %s\n' "$ram_info"
    printf '  Disque ($HOME): %s\n' "$disk_free"
    printf '  Shell courant : %s\n' "${SHELL:-inconnu}"
}

check_hygiene() {
    local os_name
    os_name="$(uname -s)"

    # Vérification de la présence d'identité Git (sans afficher les valeurs personnelles)
    if command -v git >/dev/null 2>&1; then
        local git_name git_email
        git_name="$(git config --get user.name 2>/dev/null || true)"
        git_email="$(git config --get user.email 2>/dev/null || true)"
        if [[ -n "$git_name" && -n "$git_email" ]]; then
            printf '  [OK]      Git identity   : user.name et user.email configurés\n'
        else
            printf '  [À FAIRE] Git identity   : user.name ou user.email non configuré\n'
        fi
    fi

    # Vérification des permissions de ~/.ssh (sans lister ni lire aucune clé)
    if [[ -d "${HOME}/.ssh" ]]; then
        local perms
        if [[ "$os_name" == "Darwin" ]]; then
            perms="$(stat -f '%Lp' "${HOME}/.ssh" 2>/dev/null || echo 'inconnu')"
        else
            perms="$(stat -c '%a' "${HOME}/.ssh" 2>/dev/null || echo 'inconnu')"
        fi
        if [[ "$perms" == "700" ]]; then
            printf '  [OK]      ~/.ssh perms   : %s (conforme)\n' "$perms"
        else
            printf '  [ALERTE]  ~/.ssh perms   : %s (attendu : 700)\n' "$perms"
        fi
    else
        printf '  [INFO]    ~/.ssh         : répertoire absent (sera créé lors de ssh-keygen)\n'
    fi
}

# --- Exécution principale -----------------------------------------------------

main() {
    MISSING_REQUIRED=0

    printf 'Diagnostic environnement DevOps local (lecture seule)\n'
    printf 'Date : %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"

    print_header "1. Système et ressources hôtes"
    get_host_resources

    print_header "2. Outils CLI fondamentaux"
    check_tool "git"     "git"     "required" --version
    check_tool "ssh"     "ssh"     "required" -V
    check_tool "curl"    "curl"    "required" --version
    check_tool "python3" "python3" "required" --version
    check_tool "tmux"    "tmux"    "optional" -V
    check_tool "jq"      "jq"      "optional" --version

    print_header "3. Virtualisation Linux et conteneurs"
    check_tool "docker"     "docker"     "optional" --version
    check_tool "podman"     "podman"     "optional" --version
    check_tool "lima"       "limactl"    "optional" --version
    check_tool "multipass"  "multipass"  "optional" --version
    check_tool "colima"     "colima"     "optional" version
    check_tool "orbstack"   "orbctl"     "optional" version
    check_tool "virtualbox" "VBoxManage" "optional" --version

    print_header "4. Édition et qualité de scripts"
    check_tool "vscode"     "code"       "optional" --version
    check_tool "shellcheck" "shellcheck" "optional" --version

    print_header "5. Hygiène de configuration (sans lecture de secrets)"
    check_hygiene

    print_header "Résumé"
    if [[ "$MISSING_REQUIRED" -eq 0 ]]; then
        printf '  Statut : Tous les outils fondamentaux requis sont disponibles.\n'
    else
        printf '  Statut : %d outil(s) fondamental(aux) manquant(s) à installer.\n' "$MISSING_REQUIRED"
    fi
}

main "$@"
