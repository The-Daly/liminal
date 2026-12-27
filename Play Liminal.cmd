@echo off
setlocal
set "root=%~dp0"
if not defined UE_ROOT set "UE_ROOT=C:\Program Files\Epic Games\UE_5.7"
set "editor=%UE_ROOT%\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%editor%" (
    echo Unreal Editor 5.7 not found. Set UE_ROOT to its installation directory.
    pause
    exit /b 1
)
if not exist "%root%Content\Maps\LD_ServiceHalls_Expedition.umap" (
    echo Run this launcher from the full Liminal Dominion checkout.
    pause
    exit /b 1
)
if not exist "%root%LiminalDominion.uproject" exit /b 1
if /i "%~1"=="--check" exit /b 0
set "faction=meg"
if /i "%~1"=="bntg" set "faction=bntg"
if /i "%~1"=="clippers" set "faction=clippers"
set "spawn="
if /i "%~2"=="station" set "spawn=-LDStationStart"
if /i "%~2"=="station" if /i "%faction%"=="meg" set "spawn=-LDStationStart -LDHeadquarters"
rem The editor-only prototype uses the installed engine target, not a local C++ target.
start "Liminal Dominion" /D "%root%." "%editor%" "%root%LiminalDominion.uproject" /Game/Maps/LD_ServiceHalls_Expedition -LDFaction=%faction% %spawn% -immersive -unattended -NoSourceControl -NoAutoReimport -NoPluginChanges -nop4 -NoRestoreOpenAssetTabs -NoLiveCoding -noraytracing -log=LDExplore.log
