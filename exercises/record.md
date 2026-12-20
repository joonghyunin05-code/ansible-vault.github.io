# Vault 실습 기록지

조 번호 / 가명 _____________

암호, salt, 해시, Vault 원본·백업, 인증 정보, 긴 콘솔 로그, 실제 개인정보를 제출하지 마세요.
각 칸에 비밀값을 제외한 판정과 근거만 기입합니다.

|검사항목|확인한 값 또는 판정|근거와 조치|
|---|---|---|
|Python, ansible-core, ansible.mariadb 버전| | |
|대상 별칭, ping, SELinux, firewalld| | |
|파일 형식, Vault ID, 파일 모드| | |
|잘못된 Vault 암호로 00-check 실행 시 결과| | |
|리눅스 계정 수, 기본 그룹, PS 또는 P| | |
|Linux 1·2차 실행의 changed와 failed| | |
|DB 설치 분기 / 관리자 인증 방식| | |
|두 DB 계정의 사용자명과 권한| | |
|UPDATE 거부 코드 또는 자동 검증 PASS| | |
|DB 재실행의 changed와 failed| | |
|vlapp 단독 변경 전후의 검증 결과| | |
|rekey 전후 서버 변경 필요 여부| | |
|도전 과제 두 개의 성공 여부| | |

## 해석

1. -K로 입력하는 값과 --vault-id lab@prompt로 입력하는 값은 각각 어디에 쓰이는가?
2. Linux user.password에 Vault에서 읽은 암호를 그대로 넣으면 어떤 문제가 생기는가?
3. DB 계정의 login_password와 password를 구분하라.
4. vlreader로 UPDATE가 거부되었음을 1045 오류로 증명할 수 있는가?
5. Vault 파일을 복원하고도 접속이 안 될 때 남은 절차는 무엇인가?
6. 웹 서버가 DB에 직접 접속하려면 무엇을 추가로 설계해야 하는가?
