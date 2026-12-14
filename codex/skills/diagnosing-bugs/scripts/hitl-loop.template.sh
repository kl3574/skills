#!/usr/bin/env bash
# Copy this file and replace the example. Collect only non-sensitive observations.
set +x
set -euo pipefail

stop_input() {
  printf '\n输入已中止，未完成本次复现。\n' >&2
  exit 2
}

step() {
  printf '\n%s\n完成后按回车继续 ' "$1"
  IFS= read -r _ || stop_input
}

capture() {
  local name=$1 answer=''
  printf '\n%s\n> ' "$2"
  IFS= read -r answer || stop_input
  printf -v "$name" '%s' "$answer"
}

# Replace with the actual reproduction steps. Never request credentials or raw logs.
step "在测试环境打开要验证的页面，必要时自行登录。请勿在终端输入登录信息。"
capture ERRORED "点击导出后是否出现错误？请输入 y、n 或 unknown。"
case "$ERRORED" in
  y|Y) ERRORED=y ;;
  n|N) ERRORED=n ;;
  unknown) ;;
  *) printf '无法判断，输入未被记录。\n' >&2; exit 2 ;;
esac
printf '\nERRORED=%s\n' "$ERRORED"
