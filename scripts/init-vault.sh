#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
if [[ -e secrets/lab.yml || -L secrets/lab.yml ]]; then
  echo '기존 파일을 유지합니다. 변경에는 ansible-vault edit을 사용하세요.' >&2
  exit 1
fi
chmod 700 secrets
export VAULT_LAB_CREATE=yes
export EDITOR="python3 scripts/seed.py"
ansible-vault create --vault-id lab@prompt secrets/lab.yml
chmod 600 secrets/lab.yml
head -n 1 secrets/lab.yml
