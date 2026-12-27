param(
    [switch]$DryRun,
    [string]$EngineRoot = "C:\Program Files\Epic Games\UE_5.7",
    [ValidateRange(1, 3600)][int]$DrillTimeoutSeconds = 420,
    [ValidateRange(1, 3600)][int]$CaptureTimeoutSeconds = 330
)
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$editor = Join-Path $EngineRoot "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$project = Join-Path $repoRoot "LiminalDominion.uproject"
$runId = [guid]::NewGuid().ToString("N")

function Invoke-RenderedCheck {
    param(
        [string]$Label,
        [string]$ScriptName,
        [int]$TimeoutSeconds,
        [string[]]$Markers,
        [string[]]$ExtraFlags = @()
    )
    $scriptPath = Join-Path $PSScriptRoot $ScriptName
    $filename = "$Label-$runId.log"
    $log = Join-Path $repoRoot "Saved\Logs\$filename"
    $arguments = @(
        ('"' + $project + '"'), ('-ExecutePythonScript="' + $scriptPath + '"'),
        '-unattended', '-nop4', '-nosplash', '-RenderOffscreen', '-noraytracing',
        '-NoVSync', '-ResX=1600', '-ResY=900', '-Windowed', '-nosound',
        '-NoLoadingScreen', '-NoLiveCoding', '-NoCrashDialog', '-NoAssetRegistryCache',
        '-NoAnalytics', "-log=$filename", '-NoFocus', '-NoRestoreOpenAssetTabs',
        '-NoAutoReimport', '-NoSourceControl', '-NoPluginChanges', '-ExecCmds="t.MaxFPS 30"'
    ) + $ExtraFlags

    Write-Host "Log: $log"
    if ($DryRun) {
        Write-Host ('[dry run] "{0}" {1}' -f $editor, ($arguments -join ' '))
        Write-Host "Timeout: $TimeoutSeconds s. Required: $($Markers -join ' | ')"
        return
    }

    $process = Start-Process -FilePath $editor -ArgumentList $arguments -WorkingDirectory $repoRoot -WindowStyle Hidden -PassThru
    try {
        if (-not $process.WaitForExit($TimeoutSeconds * 1000)) {
            if (-not $process.HasExited) {
                $process.Kill()
                [void]$process.WaitForExit(10000)
            }
            throw "$Label timed out after $TimeoutSeconds seconds. See $log"
        }
        $exitCode = $process.ExitCode
    } finally {
        $process.Dispose()
    }
    if ($exitCode -ne 0) {
        throw "$Label exited with code $exitCode. See $log"
    }
    if (-not (Test-Path -LiteralPath $log -PathType Leaf)) {
        throw "$Label did not produce $log"
    }
    $lines = Get-Content -LiteralPath $log
    $errorsFound = $lines -match 'Log\w+:\s*(?:Error|Fatal)\b|Fatal error:|Unhandled Exception:|Assertion failed:|LD: .*\bFAILED\b'
    if ($errorsFound) {
        $errorsFound | Select-Object -First 8 | ForEach-Object { Write-Host $_ -ForegroundColor Red }
        throw "$Label reported errors. See $log"
    }
    foreach ($marker in $Markers) {
        $matchesFound = $lines | Select-String -SimpleMatch $marker
        if (-not $matchesFound) {
            throw "$Label missing '$marker'. See $log"
        }
        $matchesFound | ForEach-Object { Write-Host $_.Line -ForegroundColor Green }
    }
}

Write-Host "== Liminal Dominion Convergence Check ==" -ForegroundColor Cyan
Write-Host "Repo: $repoRoot"
$drill = "unreal_convergence_drill.py"
$capture = "unreal_threshold_capture.py"
foreach ($path in @($project, (Join-Path $PSScriptRoot $drill), (Join-Path $PSScriptRoot $capture))) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing file: $path" }
}
if (-not $DryRun -and -not (Test-Path -LiteralPath $editor -PathType Leaf)) {
    throw "UnrealEditor-Cmd not found: $editor"
}

# The drill owns its PIE lifecycle. Only the capture pass enters immersive mode.
Write-Host "[1/2] Convergence drill" -ForegroundColor Yellow
Invoke-RenderedCheck -Label "ConvergenceDrill" -ScriptName $drill -TimeoutSeconds $DrillTimeoutSeconds -Markers "LD: CONVERGENCE DRILL PASSED"

Write-Host "[2/2] Reader, armory and Turnstile captures" -ForegroundColor Yellow
Invoke-RenderedCheck -Label "ConvergenceTools" -ScriptName $capture -TimeoutSeconds $CaptureTimeoutSeconds -ExtraFlags @('-LDToolViews', '-immersive') -Markers @(
    "LD: READER ARMORY TURNSTILE DRILL PASSED", "LD: FIELD MENU AND SPATIAL INVENTORY PASSED",
    "LD: THREE RIFLES, PACK UPGRADE AND ENCUMBRANCE PASSED", "LD: LIGHTING REVIEW READY"
)
if ($DryRun) {
    Write-Host "Dry run only. Unreal was not started." -ForegroundColor Cyan
} else {
    Write-Host "Both rendered checks passed." -ForegroundColor Green
}
