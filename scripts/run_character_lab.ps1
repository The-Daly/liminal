param(
    [switch]$Rebuild,
    [string]$EngineRoot = 'C:\Program Files\Epic Games\UE_5.7'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = Join-Path $root 'LiminalDominion.uproject'
if (!(Test-Path -LiteralPath $editor) -or !(Test-Path -LiteralPath $project)) {
    throw 'Missing Unreal editor or LiminalDominion.uproject'
}

function Invoke-LabEditor($script, $options, $marker) {
    $file = Join-Path $PSScriptRoot "$script.py"
    $logname = "$script-$PID.log"
    $log = Join-Path $root "Saved\Logs\$logname"
    $arguments = @(
        ('"' + $project + '"'), ('-ExecutePythonScript="' + $file + '"'), $options,
        '-unattended -nop4 -nosplash -nosound -NoLoadingScreen -NoLiveCoding -NoCrashDialog',
        '-NoAssetRegistryCache -NoAnalytics -NoFocus -NoRestoreOpenAssetTabs -NoAutoReimport',
        '-NoSourceControl -NoPluginChanges', "-log=$logname"
    )
    $process = Start-Process -FilePath $editor -ArgumentList $arguments -WorkingDirectory $root -WindowStyle Hidden -PassThru
    if (!$process.WaitForExit(240000)) {
        $process.Kill()
        throw "Lab timed out. See $log"
    }
    $result = Get-Content -LiteralPath $log
    $result | Select-String -SimpleMatch 'LD: ', 'Tracing Screenshot'
    if ($process.ExitCode -ne 0 -or !($result -match $marker) -or
        ($result -match 'LogPython: Error:|Fatal error|Critical error')) {
        throw "Lab failed. See $log"
    }
    if ($script -eq 'unreal_character_preview' -and @($result -match 'Tracing Screenshot').Count -lt 3) {
        throw "Missing preview frames. See $log"
    }
}

Push-Location $root
try {
    py -3 -m unittest discover -s tests -p 'test_character*.py'
    if ($LASTEXITCODE) { throw 'Character test failure' }
    if ($Rebuild) {
        py -3.13 scripts/character_rig.py
        if ($LASTEXITCODE) { throw 'Blender export failed' }
        Invoke-LabEditor 'unreal_character_lab' '-nullrhi -LDReimportPatrol -ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False -ExecCmds="t.MaxFPS 30,Interchange.FeatureFlags.Import.FBX 0"' 'LD: CHARACTER LAB PASS'
    }
    Invoke-LabEditor 'unreal_character_preview' '-RenderOffscreen -noraytracing -NoVSync -ResX=1280 -ResY=720 -Windowed -ExecCmds="t.MaxFPS 20"' 'LD: PATROL PREVIEW PASS'
    Write-Host "New preview frames: $root\Saved\Screenshots\WindowsEditor"
} finally {
    Pop-Location
}
