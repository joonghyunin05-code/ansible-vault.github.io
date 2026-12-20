[README.md](https://github.com/user-attachments/files/36615285/README.md)
# Ansible Vault 실습 | Linux 계정에서 MariaDB 암호 교체까지

RHEL 9.9 실습 VM 3대, SSH 키 인증, nova의 sudo 사용을 기준으로 합니다.
제어 노드는 192.168.201.50, www는 .10, db01은 .20입니다.
기존 성적 시스템 배포 프로젝트와 디렉터리, DB, 계정 이름을 분리했습니다.
먼저 동봉한 HTML을 열고 인벤토리와 FQDN, 실습 VM 스냅샷을 확인하세요.
기존 DB를 초기화하거나 root 암호를 변경하는 단계는 없습니다.

## 제어 노드에서 시작

```bash
sudo dnf install -y python3.12 python3.12-pip openssl vim-enhanced
umask 077
bash scripts/setup.sh
source .venv/bin/activate
python tests/test_secrets.py
cat inventory/hosts.yml
ansible-inventory --graph
# 사전에 각 VM의 SSH 호스트 키 지문을 콘솔과 대조해 등록합니다.
ansible all -m ansible.builtin.ping
bash scripts/init-vault.sh
bash scripts/inspect.sh
ansible-playbook playbooks/00-check.yml --vault-id lab@prompt
```

init-vault.sh는 첫 1회만 실행하세요. 터미널에서 Vault 잠금 암호만 두 번 입력하면 됩니다.
별도 비밀번호 관리자로 보관합니다. 새 셸에서는 프로젝트 루트에서 가상환경을 다시 활성화합니다.

## 단계별 실행

1. Linux 세 계정을 www에 만듭니다.

```bash
ansible-playbook playbooks/01-linux.yml --vault-id lab@prompt -K
```

2. MariaDB가 동작 중인 **전용 실습 DB**에서는 root 소켓 접속을 확인하고 부족한 패키지만 설치합니다.
   DB 호스트에서 `sudo dnf install -y mariadb python3-PyMySQL` 및
   `sudo mariadb --no-defaults --protocol=socket --socket=/var/lib/mysql/mysql.sock -uroot -e 'SELECT CURRENT_USER()'`로 확인합니다.
   새 빈 VM이면 이 단계 대신 제어 노드에서 아래 신규 전용 명령을 1회 실행합니다.
   해당 명령은 새 서버의 MariaDB TCP 수신을 끄므로 기존 DB에서는 실행하지 마세요.

```bash
ansible-playbook playbooks/prepare-new-db.yml -K -e install_lab_db=true
```

3. DB 생성 및 검증을 실행합니다.

```bash
ansible-playbook playbooks/02-db.yml --vault-id lab@prompt -K
ansible-playbook playbooks/03-verify.yml --vault-id lab@prompt -K
ansible-playbook playbooks/site.yml --vault-id lab@prompt -K
```

설정이 안정적이면 마지막 재실행에서 모든 호스트가 changed=0, failed=0입니다.
site.yml은 01, 02, 03을 순서대로 실행하며 신규 DB 설치를 포함하지 않습니다.
단일 호스트 제한 시 로컬 검증도 포함합니다. 예를 들어 02-db.yml에는 --limit localhost,db01 을 사용합니다.
DB 쿼리는 일반 실행으로 검증합니다. --check 옵션은 01-linux.yml의 변경 예측에만 사용하세요.

## 암호 수명 주기

```bash
# 다음 세 줄은 vlapp 암호 회전 한 세트입니다.
bash scripts/rotate.sh vlapp
ansible-playbook playbooks/02-db.yml --vault-id lab@prompt -K
ansible-playbook playbooks/03-verify.yml --vault-id lab@prompt -K

# 파일을 여는 암호만 교체합니다.
ansible-vault rekey --vault-id lab@prompt --new-vault-id lab@prompt secrets/lab.yml
ansible-playbook playbooks/00-check.yml --vault-id lab@prompt
```

rotate.sh는 변경 전 암호문을 ~/.local/state/vault-accounts/에 보관합니다.
이전 백업은 생성 당시 Vault 암호가 필요합니다. 실제 노출 사고에서는 유출된 암호로 복구하지 말고 새 값으로 교체하세요.
실습 종료 시 전용 VM 스냅샷 복구와 백업 정리를 권장합니다. 운영 중인 DB나 다른 계정은 삭제하지 않습니다.

## 연습

exercises/01-hash.yml과 02-reader.yml은 직접 완성하는 별도 과제입니다.
두 파일의 TODO를 채운 후 01은 제어 노드, 02는 DB에서 검증합니다. 기본 playbooks/는 수정 없이 실행 가능합니다.
exercises/record.md에 민감한 내용 없이 기록합니다. 실제 Vault, 해시, 백업은 제출하지 마세요.
