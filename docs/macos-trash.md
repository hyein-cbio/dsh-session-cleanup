# macOS ARM64 Trash 검증 — dsh-TUI 0.22.1

대상: 플러그인 0.3.1, Harness 0.4.0-rc.1, `released-026`. 실제 VM 결과는 아직 없다.
[기존 Linux 기록](../TESTING.md)의 PTY 32/32, TypeScript 77개, Python 75개는 과거 결과다.
이 검사는 선택 사항이며 기본 CI 행렬을 바꾸지 않는다. 다른 v3 조합은 체크아웃과 버전,
submodule, 빌드 도구를 해당 핀에 맞춰 별도 VM에서 검사한다.

## 1. 실행 경계

개인 계정이나 공유 Mac에서는 실행하지 않는다. 빈 로컬 계정으로 로그인한 일회용 Apple Silicon VM을 사용한다. 공유 폴더, iCloud, 사용자 세션, API 키, 개인 Git 설정이 없어야 한다. 시스템 Trash 도구는 HOME과 무관하게 로그인 계정의 휴지통을 사용할 수 있다. VM 계정의 휴지통과 임시 홈은 같은 볼륨에 두고 두 위치만 관찰한다. 기존 휴지통을 비우거나 접근 권한을 바꾸지 않는다. 읽기 제한으로 이동을 확인할 수 없으면 판정 보류다.

VM에 Git, Xcode Command Line Tools, upstream 네이티브 빌드 도구, Python 3.12, ARM64 Node 24.24.0, npm과 프로젝트별 pnpm 버전 선택 기능을 준비한다. Harness는 pnpm 11.28.5, TUI는 11.21.0을 사용한다. 플러그인의 깨끗한 일회용 복제본 루트에서 시작한다. 패치 파일은 복제본 바로 위에 둔다. 아래 블록은 같은 Bash 셸에서 순서대로 실행한다.

## 2. 고정 소스와 격리 프로필

먼저 깨끗한 셸을 연다. PATH에는 VM 도구만 둔다.

```bash
env -i PATH="$PATH" HOME="$HOME" TERM=xterm-256color LANG=en_US.UTF-8 /bin/bash --noprofile --norc
```

```bash
set -euo pipefail
umask 077
test "$(uname -sm)" = 'Darwin arm64'
test "$(node -p 'process.arch + process.version')" = arm64v24.24.0
test "$(id -u)" != 0
test -z "$(git status --porcelain)"
BASE=c4c89ee30b5839509bd1e41f3773142273f774d1
git switch --detach "$BASE"
git apply --check ../dsh-macos-trash-v2.patch
git apply ../dsh-macos-trash-v2.patch
git diff --check
shasum -a 256 ../dsh-macos-trash-v2.patch
VM_TRASH="$HOME/.Trash"
R=$(mktemp -d /private/tmp/dsh-audit.XXXXXXXX)
echo "$R"
mkdir "$R/build" "$R/tmp" "$R/log"
export HOME="$R/build" TMPDIR="$R/tmp" CI=true
export DSH_COMPAT_PAIR=released-026
export DSH_COMPAT_HOME="$R/live" DSH_COMPAT_LOG="$R/log"
export DSH_COMPAT_HARNESS_ROOT="$R/harness" DSH_COMPAT_TUI_ROOT="$R/tui"
python3.12 scripts/upstream_pairs.py | tee "$R/log/pins"
git clone --branch dsh-v0.4.0-rc.1 https://github.com/deepseek-ai/deepseek-harness.git "$R/harness"
git clone --branch v0.22.1 https://github.com/ccch1mneyyy/dsh-TUI.git "$R/tui"
git -C "$R/tui" submodule update --init --recursive
test "$(git -C "$R/tui/vendor/dsh-std" rev-parse HEAD)" = 614dfa1ac168db79fcf4577cf0ebb34e2e3b944b
test "$(cd "$R/harness" && pnpm -v)" = 11.28.5
test "$(cd "$R/tui" && pnpm -v)" = 11.21.0
{ sw_vers; uname -sm; node -v; npm -v; python3.12 -V; git rev-parse HEAD; } | tee "$R/log/platform"
python3 -c 'import sys; assert sys.version_info[:2] == (3, 12)'
npm ci
npm run check 2>&1 | tee "$R/log/check.txt"
export DSH_COMPAT_ENV_FILE="$R/driver.env"
python3.12 scripts/prepare-upstream-ci.py 2>&1 | tee "$R/log/prepare.txt"
```

준비 단계에서 기존 live 홈은 거부된다. 준비 도구가 Harness a27af8b2와 TUI e16ced93의 전체 SHA, 버전, CLI 경로를 검사한다. 실패하면 기록을 보관하고 새 VM 또는 새 복제본과 새 임시 루트에서 재시도한다. 실제 ~/.dsh를 복사하지 않는다.

**빌드 차이** — 기존 prepare 도구는 12월 28일 Linux에서 수행한 두 번째 frozen install과 TUI의 동일 버전 패키지 재연결을 자동 재현하지 않는다. 빌드가 막히면 준비 실패로 기록한다. 동일한 모듈 구성을 주장하려면 Harness 설치 직후 CI=true로 frozen install을 반복하고 TUI 설치 후 compile 전에 이름과 버전이 모두 같은 @deepseek-ai 패키지만 해당 checkout에 다시 연결한다. 버전이 다른 패키지는 유지한다. 실제 호스트의 모듈 해석 기록으로 Harness 패키지 경로와 프로필의 TUI·플러그인 경로를 대조한다. 이 증거가 없으면 결과 범위는 해당 macOS 빌드의 Trash 동작으로 한정한다.

## 3. 자동 검증

```bash
while IFS='=' read -r key value; do
  case "$key" in
    DSH_COMPAT_NODE|DSH_COMPAT_BIN|DSH_COMPAT_CWD) export "$key=$value" ;;
    *) exit 1 ;;
  esac
done < "$DSH_COMPAT_ENV_FILE"
test "$DSH_COMPAT_CWD" = "$R/live/.dsh/profiles/dsh-tui"
export HOME="$DSH_COMPAT_HOME" DSH_HOME="$DSH_COMPAT_HOME/.dsh"
export DSH_SESSION_TRASH_DIR="$HOME/.Trash"
export DSH_COMPAT_DISPOSABLE_VM=YES DSH_COMPAT_MAC_AUDIT=1
export DSH_COMPAT_VM_TRASH="$VM_TRASH"
python3.12 scripts/live-upstream-tui.py 2>&1 | tee "$R/log/pty.txt"
cat "$R/log/live-full.json" "$R/log/deny.jsonl" "$R/log/switch-deletions.jsonl"
```

두 번째 단계의 `npm run check`는 실제 휴지통을 사용하지 않는다. VM 동의와 감사 모드는
마지막 PTY 실행에만 필요하다. 동의 변수는 가상 머신을 감지하지 않는다. 반드시 VM 안에서만 설정한다.
빌드 또는 준비가 실패하면 검증을 시작하지 않는다. `set -e`로 중단되면 출력한 R 경로에서 기록을 확인한다.

## 4. 판정

- 호스트 CLI·system.node 경로와 소스 핀을 확인한다. 프로필 CWD에 일치하는 workspace 행은
  하나여야 하며 기존 path 대신 defaultEnvironmentId → environments → resources[0].path를 사용한다.
- 저장된 세션에서 취소하면 이동 시도가 없고 원본 ID, 디렉터리, 영속 로그 해시가 유지돼야 한다.
- 같은 세션에서 다음 승인은 테스트 preload가 지정한 경로의 provider 호출과 renameSync를
  EACCES로 거부한다. 새 ID 등록 이후의 시도, 경고, 정상 종료, 원본 디렉터리·로그·projection·pin·archive,
  거부 훅 없는 재개를 검사한다. rmSync 시도는 실패다. 실제 OS 권한 오류나 다중 경로 원자성 검사는 아니다.
- 정상 /nix에서는 모든 before-delete에 원본이 있고 새 ID가 등록돼 있어야 한다.
  /nix quit은 같은 프로세스에서 새 세션을 rename으로 영속화한 뒤 별도로 관찰한다.
  양쪽 모두 마지막 after-delete에서 원본이 없고 rmSync 시도가 없어야 한다.
  원본과 같은 device·inode를 가진 실제 디렉터리가 두 Trash 중 한 곳에서 확인돼야 한다.
  switch-providers와 quit-providers에서 실제 이동 수단을 구분한다.
  renameSync는 파일시스템 대체 경로이며 Finder 또는 시스템 provider 성공이 아니다.
- 재시작 후 삭제된 두 ID와 디렉터리·projection·pin·archive가 없어야 하고 대조 세션 ID·로그·pin은 남아야 한다.
- 성공은 LIVE_OK, 종료 0, live-full.json의 failed=skipped=0 모두 필요하다. Trash 접근이
  제한되어 증거를 얻지 못하면 BLOCKED(종료 2, skipped 증가)이며 통과가 아니다.
  원본이 남거나 읽을 수 있는 Trash에서 일치하는 항목이 없으면 FAIL(종료 1)이다.
  그 외 중단·보고서 누락도 통과로 기록하지 않는다. TCC 권한을 변경하거나 휴지통을 비우지 않는다.

## 5. 기록

macOS 빌드, CPU, 도구 버전, 각 SHA, 패치 해시, 두 이동 수단과 검사 수, 차단 사유를 기록한다.
prepared.json, live-full.json, deny.jsonl, switch-deletions.jsonl(전환과 종료 모두 포함),
pty.txt를 검토해 민감 정보를 제외하고 보관한다. VM을 폐기하고 기존 Linux 기록은 유지한다.
