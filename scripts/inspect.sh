#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
test -f secrets/lab.yml
test ! -L secrets/lab.yml
test "$(stat -c '%a' secrets/lab.yml)" = 600
grep -qF -x '$ANSIBLE_VAULT;1.2;AES256;lab' <(head -n 1 secrets/lab.yml)
echo 'Vault 형식과 권한 확인 완료. 복호화와 변수 검사는 00-check.yml에서 수행합니다.'
for p in playbooks/*.yml; do
  ansible-playbook --syntax-check "$p"
done
