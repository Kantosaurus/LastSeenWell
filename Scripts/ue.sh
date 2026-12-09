#!/usr/bin/env bash
# Headless helpers for this project. Each run gets its own systemd unit so a memory spike
# kills only Unreal, never the desktop app that launched it.
#   Scripts/ue.sh build                  compile the editor module (close the editor first)
#   Scripts/ue.sh py Scripts/foo.py      run an editor Python script headless
#   Scripts/ue.sh play [-PrologueOnly] [-Defer19]   self-play, offscreen 1920x1080; screenshots in Saved/Screenshots
#                                       LSW_MAP=/Game/Maps/Floor0814 starts at another chapter
#   [CONFIG=Development] Scripts/ue.sh package [-skipcook]   cook + package for Linux into Packages/<config>/
#   Scripts/ue.sh release v1.0.0         publish Packages/Shipping/Linux as a GitHub release (the site's Download button)
set -euo pipefail
cd "$(dirname "$0")/.."
UE="${UE_ROOT:-$HOME/UnrealEngine}"
PROJECT="$PWD/LastSeenWell.uproject"
run() { systemd-run --user --wait --collect --quiet -p MemoryMax=16G --working-directory="$PWD" "$@"; }

case "${1:-}" in
  build) "$UE/Engine/Build/BatchFiles/Linux/Build.sh" LastSeenWellEditor Linux Development -Project="$PROJECT" -WaitMutex ;;
  py)    run "$UE/Engine/Binaries/Linux/UnrealEditor-Cmd" "$PROJECT" -run=pythonscript -script="$PWD/$2" -unattended -nosplash
         grep -a -E 'LogPython: |LogPythonScriptCommandlet: (Error|Display: Python script)' Saved/Logs/LastSeenWell.log \
           | grep -v -E 'start-up script|Python enabled|Using Python|pip-enabled|registering|externally referenced' | tail -8 || true ;;
  play)  shift; systemctl --user stop lsw-play 2>/dev/null || true   # a timed-out run leaves its game running
         run --unit=lsw-play "$UE/Engine/Binaries/Linux/UnrealEditor" "$PROJECT" ${LSW_MAP:-} -game -RenderOffscreen -ResX=1920 -ResY=1080 -PrologueAutoPlay -nosplash -ExecCmds="DisableAllScreenMessages" "$@"   # no "Preparing SoundWaves" in the shots
         grep -a 'Screenshot "' Saved/Logs/LastSeenWell.log | tail -7 || true ;;
  package) shift; systemd-run --user --wait --pipe --collect --quiet -p MemoryMax=24G --unit=lsw-package --working-directory="$PWD" \
           "$UE/Engine/Build/BatchFiles/RunUAT.sh" BuildCookRun -project="$PROJECT" -platform=Linux -clientconfig="${CONFIG:-Shipping}" \
           -build -cook -stage -pak -iostore -compressed -archive -archivedirectory="$PWD/Packages/${CONFIG:-Shipping}" \
           -nocompileeditor -unattended -utf8output "$@" ;;
  # GitHub caps a release file at 2 GiB, so the archive goes up in 1900 MiB parts. Debug symbols stay home.
  release) tag="${2:?usage: Scripts/ue.sh release v1.0.0}"; out="Packages/release-$tag"; rm -rf "$out"; mkdir -p "$out"
           tar -C Packages/Shipping --exclude='*.debug' --exclude='*.sym' --exclude='Manifest_DebugFiles_*' \
               --transform 's,^Linux,LastSeenWell,' -cf - Linux | zstd -T0 -q | split -b 1900M -d - "$out/LastSeenWell-Linux.tar.zst.part"
           gh release create "$tag" "$out"/* --title "Last Seen Well $tag (Linux)" --notes "$(printf '%s\n' \
             'Download every `LastSeenWell-Linux.tar.zst.part*` file into one folder, then run:' '```' \
             'cat LastSeenWell-Linux.tar.zst.part* | tar --zstd -xf -' './LastSeenWell/LastSeenWell.sh' '```' \
             'Needs Linux x86-64 and a GPU with Vulkan drivers. More at https://lsw.wooainsley.com')"
           rm -rf "$out" ;;
  *)     sed -n 2,8p "$0"; exit 1 ;;
esac
