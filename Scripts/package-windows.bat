@echo off
rem Packages Last Seen Well for Windows into Packages\Windows\<config>\ (run LastSeenWell.exe there).
rem   Scripts\package-windows.bat                     Shipping build
rem   set CONFIG=Development, then run it: a build that writes logs, for testing
rem Needs on this PC (once):
rem   - Unreal Engine 5.8 from the Epic Games Launcher (default folder, or set UE_ROOT to where it is)
rem   - Visual Studio 2022 17.14+ or 2026, workload "Game development with C++" (MSVC, Windows 11 SDK 10.0.22621),
rem     plus the individual component ".NET Framework 4.8 SDK" (Build Tools leaves it out; the build stops without it)
rem   - about 32 GB RAM and 60 GB free disk; the first run compiles every D3D12 shader and takes 1-3 hours.
rem Same cook settings as the Linux build (Scripts/ue.sh package): never-cook folders and maps come from Config/DefaultGame.ini.
setlocal
for %%I in ("%~dp0..") do set "ROOT=%%~fI"
if "%UE_ROOT%"=="" set "UE_ROOT=C:\Program Files\Epic Games\UE_5.8"
if "%CONFIG%"=="" set "CONFIG=Shipping"
if not exist "%UE_ROOT%\Engine\Build\BatchFiles\RunUAT.bat" (
  echo Unreal Engine 5.8 not found in "%UE_ROOT%". Set UE_ROOT to its folder, e.g. set UE_ROOT=D:\Epic Games\UE_5.8
  exit /b 1
)
rem -prereqs ships Unreal's installer for the Visual C++ runtime, so the game also starts on PCs without Visual Studio.
call "%UE_ROOT%\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="%ROOT%\LastSeenWell.uproject" -platform=Win64 ^
  -clientconfig=%CONFIG% -build -cook -stage -pak -iostore -compressed -prereqs -archive ^
  -archivedirectory="%ROOT%\Packages\Windows\%CONFIG%" -unattended -utf8output ^
  -AdditionalCookerOptions="-asynctexturecompilationmaxconcurrency=3" %*
exit /b %ERRORLEVEL%
