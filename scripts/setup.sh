#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
ansible-galaxy collection install -r requirements.yml -p ./collections
ansible-playbook --version
ansible-galaxy collection list ansible.mariadb
ansible-inventory --graph
echo '설치 완료. 현재 셸에서 source .venv/bin/activate 를 실행하세요.'
