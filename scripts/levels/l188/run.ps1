param([ValidateSet('build','check','play')]$Action='check')
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..\..").Path
$project=(Resolve-Path "$root\LiminalDominion.uproject").Path
$branch=git -C $root branch --show-current
Write-Host $root $project $branch
if ($branch -ne 'codex/level-188' -or (Resolve-Path .).Path -ne $root) { throw 'Run from the L188 worktree root' }
$bin='C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64'
$log="Court-$Action-$PID.log"
$argsUE=@("`"$project`"",'-NoLiveCoding','-NoPluginChanges','-NoAutoReimport','-NoSourceControl','-NoRestoreOpenAssetTabs','-nosplash','-nop4','-NoAnalytics',"-log=$log",'-noraytracing')
$exe='UnrealEditor'
if (Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe' OR Name='UnrealEditor-Cmd.exe'" |
        Where-Object { $_.CommandLine -like "*$project*" }) {
    throw 'L188 already open. Finish that run before loading or saving this map.'
}
if ($Action -eq 'build') {
    $exe+='-Cmd'
    $argsUE+=@('-run=pythonscript',"-script=`"$PSScriptRoot\build.py`"",'-nullrhi','-unattended','-NoCrashDialog')
} else {
    if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) { throw 'Another editor is active' }
    $argsUE=@($argsUE[0],'/Game/Expedition/Levels/L188/L188_Courtyard') + $argsUE[1..($argsUE.Length-1)] + @("-ExecutePythonScript=`"$PSScriptRoot\walk.py`"",'-Windowed','-ResX=1280','-ResY=720','-ExecCmds="t.MaxFPS 60"')
    if ($Action -eq 'play') { $argsUE+='-CourtManual' }
    else { $argsUE+=@('-RenderOffscreen','-unattended','-NoCrashDialog','-NoFocus') }
}
Write-Host $log
$process=Start-Process "$bin\$exe.exe" -ArgumentList $argsUE -PassThru -WindowStyle $(if ($Action -eq 'play') {'Normal'} else {'Hidden'})
$process.WaitForExit()
$path="$root\Saved\Logs\$log"
$events=Select-String -Path $path -Pattern 'L188 |LogPython: Error|MapCheck: Map check complete' | ForEach-Object Line
$events
if ($Action -eq 'check') {
    if (@($events -match 'L188 LOOP [01] complete').Count -ne 2 -or
        @($events -match 'L188 WALK .*MOVE_WALKING').Count -ne 52 -or
        @($events -match 'L188 VIEW ').Count -ne 10 -or
        ($events -match 'LogPython: Error')) { throw "Incomplete traversal. Inspect $path" }
}
$marker=if ($Action -eq 'build') {'L188 BUILT'} else {'L188 PASS'}
if ($Action -ne 'play' -and ($process.ExitCode -ne 0 -or !(Select-String -Path $path -SimpleMatch $marker -Quiet))) {throw "Inspect $path"}
