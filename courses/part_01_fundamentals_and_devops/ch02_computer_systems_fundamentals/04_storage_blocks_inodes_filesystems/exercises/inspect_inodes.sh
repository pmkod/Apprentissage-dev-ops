#!/usr/bin/env bash
# Démonstration des inodes, liens durs (hard links) et liens symboliques (symlinks)
# dans un répertoire temporaire isolé et nettoyé automatiquement.
# Systèmes cibles : Linux (GNU coreutils) et macOS (BSD stat).

set -euo pipefail

TMP_DIR="$(mktemp -d)"
cleanup() {
    rm -rf "$TMP_DIR"
}
trap cleanup EXIT

# Fonction portable Linux/macOS affichant : nom, numéro d'inode, compteur de liens, taille (octets), type
inspect_entry() {
    local target="$1"
    local inode links size ftype
    if [[ "$(uname -s)" == "Darwin" ]]; then
        # macOS (BSD stat) : sans -L, stat décrit le lien lui-même sans suivre les symlinks
        inode="$(stat -f '%i' "$target")"
        links="$(stat -f '%l' "$target")"
        size="$(stat -f '%z' "$target")"
        ftype="$(stat -f '%HT' "$target")"
    else
        # Linux (GNU stat) : sans -L, stat décrit le lien lui-même sans suivre les symlinks
        inode="$(stat -c '%i' "$target")"
        links="$(stat -c '%h' "$target")"
        size="$(stat -c '%s' "$target")"
        ftype="$(stat -c '%F' "$target")"
    fi
    printf "  %-16s | inode=%-12s | links=%-2s | size=%-4s octets | type=%s\n" \
        "$target" "$inode" "$links" "$size" "$ftype"
}

cd "$TMP_DIR"

echo "=== 1. Création d'un fichier source dans $TMP_DIR ==="
printf "configuration=production\nport=8080\n" > source.conf
inspect_entry "source.conf"

echo ""
echo "=== 2. Création d'un lien dur (hard_link.conf) et d'un lien symbolique (sym_link.conf) ==="
ln source.conf hard_link.conf
ln -s source.conf sym_link.conf

inspect_entry "source.conf"
inspect_entry "hard_link.conf"
inspect_entry "sym_link.conf"

echo ""
echo "Observation :"
echo "- source.conf et hard_link.conf partagent exactement le même numéro d'inode (links=2)."
echo "- sym_link.conf possède son propre inode (links=1) dont le contenu est le chemin cible."

echo ""
echo "=== 3. Suppression du fichier source (rm source.conf) ==="
rm source.conf

inspect_entry "hard_link.conf"
inspect_entry "sym_link.conf"

echo ""
echo "=== 4. Vérification de la lecture après suppression de source.conf ==="
echo "Contenu via hard_link.conf (toujours valide car links=1 > 0) :"
cat hard_link.conf

echo ""
echo "Tentative de lecture via sym_link.conf (lien cassé / dangling symlink) :"
if cat sym_link.conf 2>/dev/null; then
    echo "Inattendu : sym_link.conf est encore lisible."
else
    echo "Échec attendu : sym_link.conf pointe vers 'source.conf' qui n'existe plus."
fi

echo ""
echo "=== 5. Suppression du dernier lien dur (rm hard_link.conf) ==="
rm hard_link.conf
echo "Le compteur de liens de l'inode atteint 0 et aucun descripteur de fichier n'est ouvert :"
echo "le système de fichiers peut désormais libérer l'inode et ses blocs de données."
