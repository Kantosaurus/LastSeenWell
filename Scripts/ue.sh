#!/usr/bin/env bash
# Headless helpers for this project. Each run gets its own systemd unit so a memory spike
# kills only Unreal, never the desktop app that launched it.
#   Scripts/ue.sh build                  compile the editor module (close the editor first)
#   Scripts/ue.sh py Scripts/foo.py      run an editor Python script headless
#   Scripts/ue.sh play [-PrologueOnly] [-Defer19]   self-play, offscreen 1920x1080; screenshots in Saved/Screenshots
#                                       LSW_MAP=/Game/Maps/Floor0814 starts at another chapter
#   [CONFIG=Development] Scripts/ue.sh package [-skipcook]   cook + package for Linux into Packages/<config>/
#   Scripts/ue.sh release v1.0.0         publish Packages/Shipping/{Linux,Windows} as a GitHub release (the site's Download button)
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
  # GitHub caps a release file at 2 GiB, so each build goes up in 1900 MiB parts. Debug symbols stay home.
  # Windows goes in too when Packages/Shipping/Windows holds it (copied from the build laptop's Packages\Windows\Shipping):
  # a zip, which plain Windows joins with copy /b and opens; 7-Zip opens the .001 part as it is.
  release) tag="${2:?usage: Scripts/ue.sh release v1.0.0}"; out="Packages/release-$tag"; rm -rf "$out"; mkdir -p "$out"
           tar -C Packages/Shipping --exclude='*.debug' --exclude='*.sym' --exclude='Manifest_DebugFiles_*' \
               --transform 's,^Linux,LastSeenWell,' -cf - Linux | zstd -T0 -q | split -b 1900M -d - "$out/LastSeenWell-Linux.tar.zst.part"
           notes=('**Linux** (x86-64, a GPU with Vulkan drivers): download every `LastSeenWell-Linux.tar.zst.part*` file into one folder, then run:' \
             '```' 'cat LastSeenWell-Linux.tar.zst.part* | tar --zstd -xf -' './LastSeenWell/LastSeenWell.sh' '```')
           if [ -d Packages/Shipping/Windows ]; then
             python3 -I - "$out/LastSeenWell-Windows.zip" <<'EOF'
import os, sys, zipfile
src = "Packages/Shipping/Windows"
with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as z:
    for d, _, fs in os.walk(src):
        for f in sorted(fs):
            if not (f.endswith(".pdb") or f.startswith("Manifest_DebugFiles")):
                z.write(os.path.join(d, f), os.path.join("LastSeenWell", os.path.relpath(os.path.join(d, f), src)))
EOF
             split -b 1900M -d -a 3 --numeric-suffixes=1 "$out/LastSeenWell-Windows.zip" "$out/LastSeenWell-Windows.zip."
             rm "$out/LastSeenWell-Windows.zip"
             notes+=('' '**Windows** 10/11 (64-bit, a DirectX 12 GPU): download every `LastSeenWell-Windows.zip.0*` file into one folder, open Command Prompt in it, then run:' \
               '```' 'copy /b LastSeenWell-Windows.zip.0* LastSeenWell.zip' 'tar -xf LastSeenWell.zip' 'LastSeenWell\LastSeenWell.exe' '```' \
               '(Or open `LastSeenWell-Windows.zip.001` with 7-Zip.) The first start may install the Visual C++ runtime. The game is unsigned, so SmartScreen may warn: More info, then Run anyway.')
           fi
           gh release create "$tag" "$out"/* --title "Last Seen Well $tag" --notes "$(printf '%s\n' "${notes[@]}" '' 'More at https://lsw.wooainsley.com')"
           rm -rf "$out" ;;
  *)     sed -n 2,8p "$0"; exit 1 ;;
esac
