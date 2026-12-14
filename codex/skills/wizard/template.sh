#!/usr/bin/env bash
# Copy the file and replace only the STAGES section. Do not source a dotenv file.
set +x
set -euo pipefail
umask 077

TOTAL_STAGES=0
_STAGE_INDEX=0
ENV_FILE="${ENV_FILE:-.env}"
WIZARD_REPO="${WIZARD_REPO:-}"
WRITTEN_ENV=()
WRITTEN_SECRET=()
WRITTEN_VAR=()
SKIPPED=()
BOLD='' DIM='' RESET='' BLUE='' GREEN='' YELLOW=''
if [[ -t 1 && -z ${NO_COLOR:-} && ${TERM:-dumb} != dumb ]] && command -v tput >/dev/null; then
  colors=$(tput colors 2>/dev/null || true)
  if [[ $colors =~ ^[0-9]+$ ]] && (( 10#$colors >= 8 )); then
    BOLD=$(tput bold 2>/dev/null || true)
    DIM=$(tput dim 2>/dev/null || true)
    RESET=$(tput sgr0 2>/dev/null || true)
    BLUE=$(tput setaf 4 2>/dev/null || true)
    GREEN=$(tput setaf 2 2>/dev/null || true)
    YELLOW=$(tput setaf 3 2>/dev/null || true)
  fi
fi

say()  { printf '  %s\n' "$1"; }
step() { printf '  %s•%s %s\n' "$BLUE" "$RESET" "$1"; }
note() { printf '  %s%s%s\n' "$DIM" "$1" "$RESET"; }
warn() { printf '  %s! %s%s\n' "$YELLOW" "$1" "$RESET" >&2; }
_stop() { warn "输入已中止。已完成的操作请按实际状态核对。"; exit 2; }

pause() {
  printf '  %s ' "${1:-完成后按回车继续}"
  IFS= read -r _ || _stop
}

confirm() {
  local reply=''
  printf '  %s [y/N] ' "$1"
  IFS= read -r reply || _stop
  [[ $reply =~ ^([Yy]|[Yy][Ee][Ss])$ ]]
}

banner() {
  printf '\n%s%s%s · 共 %d 步%s\n' "$BOLD" "$BLUE" "$1" "$TOTAL_STAGES" "$RESET"
  note "可按 Ctrl-C 中止。重跑前先核对上次已完成的步骤。"
  pause "准备好后按回车开始"
}

stage() {
  _STAGE_INDEX=$((_STAGE_INDEX + 1))
  printf '\n%s%s[%d/%d] %s%s\n' "$BOLD" "$BLUE" "$_STAGE_INDEX" "$TOTAL_STAGES" "$1" "$RESET"
}

open_url() {
  local url=$1 opener
  [[ $url =~ ^https?://[^[:space:]]+$ ]] || { warn "请核对网址"; return 1; }
  say "$url"
  for opener in wslview explorer.exe xdg-open open; do
    if command -v "$opener" >/dev/null && "$opener" "$url" >/dev/null 2>&1; then return 0; fi
  done
  warn "请在浏览器手动打开上述网址。"
}

_key() {
  [[ $1 =~ ^[A-Z][A-Z0-9_]*$ ]] || return 1
  case "$1" in
    BASH*|PATH|IFS|HOME|ENV|ENV_FILE|WIZARD_*|GH_*|LD_*|DYLD_*|PROMPT_COMMAND|PS[0-9]|SHELLOPTS|CDPATH|TMPDIR|TOTAL_STAGES|WRITTEN_*|SKIPPED|BOLD|DIM|RESET|BLUE|GREEN|YELLOW) return 1 ;;
  esac
}

# The stdlib helper handles only unambiguous single-line dotenv entries.
# Values use a pipe, never a child process argument. Replace in the same directory.
_env() {
  python3 -I -B - "$1" "$ENV_FILE" "$2" 3<&0 <<'PY'
import os, re, stat, sys, tempfile
from pathlib import Path

mode, filename, key = sys.argv[1:]
path = Path(filename)
def stop(reason):
    raise SystemExit(reason)

if any(parent.is_symlink() for parent in path.parents):
    stop("配置路径经过软链接目录，请先核实实际位置。")
try:
    before = path.lstat()
except FileNotFoundError:
    before = None
if before and (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_uid != os.getuid()):
    stop("配置目标需为本人拥有的普通文件，且没有其他链接。")
data = path.read_bytes() if before else b""
if b"\0" in data:
    stop("配置包含二进制数据，请使用项目专用工具。")
try:
    lines = data.decode("utf-8").splitlines(keepends=True)
except UnicodeError:
    stop("配置文件需要 UTF-8 编码。")
found, current = None, ""
for i, row in enumerate(lines):
    line = row.rstrip("\r\n")
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    match = re.fullmatch(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)", line)
    if not match:
        stop("配置含多行或特殊格式，请用项目加载器处理。")
    name, raw = match.groups()
    if raw.startswith(("'", '"')):
        parsed = re.fullmatch(r"""(['"])(.*?)\1\s*(?:#.*)?""", raw)
        if not parsed or parsed[1] in parsed[2] or parsed[2].endswith("\\"):
            stop("无法可靠解析配置引号，请用项目加载器处理。")
        value = parsed[2]
    else:
        value = re.split(r"\s+#", raw, maxsplit=1)[0].strip()
        if value.endswith("\\"):
            stop("检测到续行，请用项目加载器处理。")
    if name != key:
        continue
    if found is not None or not line.startswith(key + "="):
        stop("目标键重复或带特殊前缀，请先核对配置。")
    found, current = i, value
    if "\\" in current or "${" in current or (not raw.startswith("'") and "$" in current):
        stop("目标值含转义或变量展开，请用项目加载器处理。")
    if raw.strip() not in (value, "'" + value + "'", '"' + value + '"'):
        stop("目标行含额外内容，请保留原行并手动核对。")
if mode == "read":
    sys.stdout.write(current)
    sys.exit()
if mode != "write":
    stop("无效操作。")
value = os.fdopen(3, encoding="utf-8").read()
if not value or any(c in value for c in "\r\n\0\\") or "${" in value:
    stop("仅支持非空、无转义和变量展开的单行值。")
quote = "'" if "'" not in value else '"'
if quote == '"' and any(c in value for c in '"$`'):
    stop("当前值需要项目专用的引号处理。")
ending = "\r\n" if b"\r\n" in data else "\n"
new = key + "=" + quote + value + quote + ending
if found is None:
    if lines and not lines[-1].endswith(("\r", "\n")):
        lines[-1] += ending
    lines.append(new)
else:
    lines[found] = new
result = "".join(lines).encode()
if result == data and before is not None and stat.S_IMODE(before.st_mode) == 0o600:
    sys.exit()
fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".wizard-")
try:
    with os.fdopen(fd, "wb") as out:
        out.write(result)
        out.flush()
        os.fsync(out.fileno())
    if before is None:
        os.link(tmp, path)
    else:
        now = path.lstat()
        if (now.st_dev, now.st_ino, now.st_ctime_ns) != (before.st_dev, before.st_ino, before.st_ctime_ns):
            stop("检测到并发修改，请重读配置。")
        os.replace(tmp, path)
finally:
    if os.path.exists(tmp):
        os.unlink(tmp)
PY
}

_ask() {
  local key=$1 prompt=$2 kind=$3 current='' input=''
  _key "$key" || { warn "请使用项目专属的大写变量名。"; return 1; }
  current=$(_env read "$key") || return 1
  printf '  %s ' "$prompt"
  if [[ -n $current ]]; then printf '[回车沿用原值] '; fi
  if [[ $kind == secret ]]; then
    IFS= read -rs input || _stop
    printf '\n'
  else
    IFS= read -r input || _stop
  fi
  if [[ -z $input ]]; then input=$current; fi
  [[ -n $input ]] || { warn "未提供必填值。"; return 1; }
  printf -v "$key" '%s' "$input"
}
ask()        { _ask "$1" "$2" plain; }
ask_secret() { _ask "$1" "$2" secret; }

write_env() {
  local key=$1 value=$2
  _key "$key" || { warn "无效的配置名。"; return 1; }
  printf '%s' "$value" | _env write "$key" || return 1
  printf -v "$key" '%s' "$value"
  WRITTEN_ENV+=("$key")
  printf '  %s✓ %s → %s%s\n' "$GREEN" "$key" "$ENV_FILE" "$RESET"
}

_github() {
  local kind=$1 name=$2 value=$3 repo=$WIZARD_REPO actual=''
  [[ $name =~ ^[a-zA-Z_][a-zA-Z0-9_]*$ && -n $value ]] || return 1
  if [[ $repo =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ && $repo != -* ]] &&
      command -v gh >/dev/null &&
      actual=$(gh repo view "$repo" --json nameWithOwner --jq .nameWithOwner 2>/dev/null) &&
      [[ $actual == "$repo" ]] && confirm "确认写入 $repo 的 $kind $name？"; then
    if [[ $kind == secret ]]; then
      if printf '%s' "$value" | gh secret set "$name" --repo "$repo" >/dev/null 2>&1; then
        WRITTEN_SECRET+=("$name")
        return 0
      fi
    elif gh variable set "$name" --repo "$repo" --body "$value" >/dev/null 2>&1; then
      WRITTEN_VAR+=("$name")
      return 0
    fi
  fi
  SKIPPED+=("$repo $kind $name")
  warn "未确认写入 $kind $name。再次操作前先检查目标状态。"
  return 1
}
set_secret() { _github secret "$1" "$2"; }
set_var()    { _github variable "$1" "$2"; }

finish() {
  printf '\n已执行 %d/%d 步\n' "$_STAGE_INDEX" "$TOTAL_STAGES"
  if (( ${#WRITTEN_ENV[@]} )); then note "本地配置 ${WRITTEN_ENV[*]}"; fi
  if (( ${#WRITTEN_SECRET[@]} )); then note "GitHub 密钥 ${WRITTEN_SECRET[*]}"; fi
  if (( ${#WRITTEN_VAR[@]} )); then note "GitHub 变量 ${WRITTEN_VAR[*]}"; fi
  if (( ${#SKIPPED[@]} )); then warn "尚未完成 ${SKIPPED[*]}"; return 1; fi
  [[ $_STAGE_INDEX == "$TOTAL_STAGES" ]]
}

# STAGES: replace only this demonstration. The template itself has no external effects.
run_wizard() {
  TOTAL_STAGES=1
  banner "本地配置示例"
  stage "核对项目代号 demo"
  say "本示例不会打开外部网页或写入文件。"
  step "检查项目代号的拼写，确认它属于演示项目。"
  pause "核对后按回车完成示例"
  finish
}

run_wizard "$@"
