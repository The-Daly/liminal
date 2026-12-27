param(
    [switch]$Unreal,
    [switch]$WithAudio,
    [switch]$LongGuns,
    [switch]$Traces,
    [switch]$Lean,
    [ValidateSet('meg', 'bntg', 'clippers')]
    [string]$Hub,
    [switch]$Rendered,
    [string]$EngineRoot = "C:\Program Files\Epic Games\UE_5.7"
)
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

Write-Host "== Liminal Dominion V0.1 Smoke Check ==" -ForegroundColor Cyan
Write-Host "Repo: $repoRoot"

Write-Host ""
Write-Host "[1/3] Validate seed data" -ForegroundColor Yellow
py -3 scripts/validate_seed_data.py
if ($LASTEXITCODE) { throw "Seed validation failed" }

Write-Host ""
Write-Host "[2/3] Export Unreal CSVs" -ForegroundColor Yellow
py -3 scripts/export_unreal_datatables.py
if ($LASTEXITCODE) { throw "CSV export failed" }

Write-Host ""
Write-Host "[3/3] Run unit tests" -ForegroundColor Yellow
py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE) { throw "Unit tests failed" }

Write-Host ""
Write-Host "Smoke-check prerequisites passed." -ForegroundColor Green
if ($Unreal -or $LongGuns -or $Traces -or $Lean -or $Hub) {
    if (@($LongGuns, $Traces, $Lean, $Hub | Where-Object { $_ }).Count -gt 1) {
        throw "Run -Traces, -Lean, -LongGuns and -Hub as separate PIE sessions."
    }
    $editor = Join-Path $EngineRoot "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
    $project = Join-Path $repoRoot "LiminalDominion.uproject"
    $smoke = Join-Path $PSScriptRoot "unreal_expedition_smoke.py"
    $suite = if ($LongGuns) { "LongGunDrill" } else { "ExpeditionSmoke" }
    $success = if ($LongGuns) { "LD: LONG GUN DRILL PASSED" } else { "LD: EXPEDITION SMOKE PASSED" }
    if ($Traces) {
        $suite = "TraceDrill"
        $success = "LD: TRACE DRILL PASSED"
    }
    if ($Lean) {
        $suite = "LeanDrill"
        $success = "LD: LEAN DRILL PASSED"
    }
    if ($Hub) {
        $suite = "HubDrill-$Hub"
        $success = "LD: HUB PASSED $Hub"
    }
    $filename = "$suite-$PID.log"
    $log = Join-Path $repoRoot "Saved\Logs\$filename"
    $audio = if ($WithAudio) { '-AudioMixer -ini:Engine:[Audio]:UnfocusedVolumeMultiplier=0.0' } else { '-nosound' }
    $commands = if ($WithAudio) { 't.MaxFPS 30,au.MasterVolume 0.0001' } else { 't.MaxFPS 30' }
    # The material-binding checks need a real renderer, even with no visible window.
    # Keep accepting -Rendered for existing callers.
    $graphics = '-RenderOffscreen -noraytracing -NoVSync -ResX=1280 -ResY=720 -Windowed'
    $arguments = @(
        ('"' + $project + '"'), ('-ExecutePythonScript="' + $smoke + '"'),
        '-unattended', '-nop4', '-nosplash', $graphics, $audio, '-NoLoadingScreen',
        '-NoLiveCoding', '-NoCrashDialog', '-NoAnalytics', '-NoFocus', '-NoRestoreOpenAssetTabs',
        '-NoAutoReimport', '-NoSourceControl', '-NoPluginChanges', ('-ExecCmds="' + $commands + '"'), "-log=$filename"
    )
    if ($LongGuns) { $arguments += '-LDLongGuns' }
    if ($Traces) { $arguments += '-LDTraces' }
    if ($Lean) { $arguments += '-LDLean' }
    if ($Hub) { $arguments += @('-LDHubViews', '-LDStationStart', "-LDFaction=$Hub", '-immersive', '-ForceRes') }
    Write-Host "Running Play In Editor with a disposable profile. Log: $log"
    $process = Start-Process -FilePath $editor -ArgumentList $arguments -WorkingDirectory $repoRoot -WindowStyle Hidden -PassThru
    # The Python drill enforces its own 345 s timeout once the editor is ready.
    # On a cold cache shader compilation alone may take several minutes.
    if (-not $process.WaitForExit(900000)) {
        $process.Kill()
        throw "Unattended editor exceeded 900 seconds including startup. See $log"
    }
    $result = Get-Content -LiteralPath $log
    $result | Select-String -SimpleMatch "LD: PASS", "LD: EXPEDITION", "LD: GUN", "LD: LONG GUN", "LD: TRACE", "LD: LEAN", "LD: HUB"
    if ($process.ExitCode -ne 0 -or -not ($result -match $success) -or
        ($WithAudio -and -not ($result -match "LD: PASS audio mixer playing hum")) -or
        ($result -match "LogPython: Error:|LD: EXPEDITION SMOKE FAILED|Fatal error:")) {
        throw "PIE regression failed. See $log"
    }
}
Write-Host ""
Write-Host "Next Unreal manual test:"
Write-Host "1. Open Play Liminal.cmd (UE 5.7 immersive editor)"
Write-Host "2. Play LD_ServiceHalls_Expedition in Selected Viewport"
Write-Host "3. R guides from Level 0 to the station. Hold Shift to sprint. Below: face a remote ladder and hold F."
Write-Host "   F interacts and deploys. Hold Q/E to lean. N cycles, R guides to stable extraction."
Write-Host "4. T guides to training. F borrows a pistol, L loads, hold right click to aim, left click fires."
Write-Host "   1 Rifle, 2 Pipe Shotgun, 3 Sawed-Off, 4 Pistol. K cycles optics, X fits light, G powers it."
Write-Host "   I opens the pack: right-click water > Drink or drag to your portrait. F refills at the station cooler."
Write-Host "5. In Service Halls: B cycles supply wings, H cycles entity traces, G toggles the flashlight."
Write-Host ""
Write-Host "Checklist doc:"
Write-Host "docs/testing/V0_1_SMOKE_TEST.md"
