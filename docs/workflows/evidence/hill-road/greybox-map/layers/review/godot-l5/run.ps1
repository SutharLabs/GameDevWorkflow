param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('^run-[a-z0-9-]+$')]
    [string]$RunName
)

$ErrorActionPreference = 'Stop'
$repo = git -C $PSScriptRoot rev-parse --show-toplevel
if ($LASTEXITCODE -ne 0) { throw 'Run from the benchmark directory in the game checkout.' }

$editor = Join-Path $repo '.toolchain\godot-4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe'
$asset = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\out\ranwar-L5.glb')).Path
$output = Join-Path $PSScriptRoot $RunName
$runProject = Join-Path $output 'project'
New-Item -ItemType Directory -Path $output | Out-Null
New-Item -ItemType Directory -Path $runProject | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'project.godot'), (Join-Path $PSScriptRoot 'benchmark.gd') -Destination $runProject
Copy-Item -LiteralPath (Join-Path $repo 'prototype\world\district_daylight.gd') -Destination $runProject
$env:AMG_GODOT_L5_REPORT_DIR = $output
$env:AMG_GODOT_L5_GLB = $asset

# Measure the GUI process itself. The non-console executable avoids a launcher forwarding the logs.
$editor = $editor.Replace('_console.exe', '.exe')
$arguments = @('--path', ('"{0}"' -f $runProject), '--script', 'res://benchmark.gd',
    '--log-file', ('"{0}"' -f (Join-Path $output 'godot.log')), '--resolution', '1280x720',
    '--rendering-method', 'gl_compatibility', '--rendering-driver', 'opengl3')
$gpu = Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion
$assetSha256 = (Get-FileHash -LiteralPath $asset -Algorithm SHA256).Hash
$daylightSha256 = (Get-FileHash -LiteralPath (Join-Path $runProject 'district_daylight.gd') -Algorithm SHA256).Hash
$stopwatch = [Diagnostics.Stopwatch]::StartNew()
$process = Start-Process -FilePath $editor -ArgumentList $arguments -WindowStyle Hidden -PassThru
$samples = New-Object 'System.Collections.Generic.List[object]'
$end = [TimeSpan]::FromMinutes(4)
while (-not $process.HasExited -and $stopwatch.Elapsed -lt $end) {
    $process.Refresh()
    if ($process.HasExited) { break }
    $samples.Add([pscustomobject]@{
        seconds = $stopwatch.Elapsed.TotalSeconds
        working_set_bytes = $process.WorkingSet64
        peak_working_set_bytes = $process.PeakWorkingSet64
        private_bytes = $process.PrivateMemorySize64
    })
    Start-Sleep -Milliseconds 200
}

$timedOut = -not $process.HasExited
if ($timedOut) {
    Stop-Process -Id $process.Id
}
$process.WaitForExit()
$stopwatch.Stop()
$summary = [pscustomobject]@{
    gpu = @($gpu)
    asset_sha256 = $assetSha256
    district_daylight_sha256 = $daylightSha256
    sample_count = $samples.Count
    peak_working_set_bytes = ($samples | Measure-Object -Property peak_working_set_bytes -Maximum).Maximum
    peak_private_bytes = ($samples | Measure-Object -Property private_bytes -Maximum).Maximum
    runtime_seconds = $stopwatch.Elapsed.TotalSeconds
    timed_out = $timedOut
    exit_code = $process.ExitCode
}
$summary | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $output 'process.json') -Encoding ASCII
$samples | Export-Csv -LiteralPath (Join-Path $output 'process-samples.csv') -NoTypeInformation -Encoding ASCII
$summary
if ($timedOut -or $process.ExitCode -ne 0) { exit 1 }
