#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
case "${1-}" in
  vlstudent01|vlstudent02|vlstudent03|vlapp|vlreader) ;;
  *) echo '사용법: bash scripts/rotate.sh vlstudent01|vlstudent02|vlstudent03|vlapp|vlreader' >&2; exit 2 ;;
esac
test -f secrets/lab.yml && test ! -L secrets/lab.yml || exit 3
test "$(stat -c '%a' secrets/lab.yml)" = 600
head -n 1 secrets/lab.yml | grep -Fxq '$ANSIBLE_VAULT;1.2;AES256;lab'
backup_dir="$HOME/.local/state/vault-accounts"
install -d -m 700 "$backup_dir"
backup="$(mktemp "$backup_dir/before-$1-XXXXXXXX.vault")"
cp secrets/lab.yml "$backup"
echo "암호화된 이전 버전: $backup"
export VAULT_LAB_ROTATE="$1"
export EDITOR="python3 scripts/rotate.py"
ansible-vault edit --vault-id lab@prompt secrets/lab.yml
chmod 600 secrets/lab.yml
echo "Vault에서 $1 값만 변경했습니다. 해당 플레이북을 다시 적용하세요."
