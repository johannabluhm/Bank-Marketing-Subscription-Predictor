<#
PowerShell helper to run pytest safely.

It checks for running uvicorn/python processes that include 'uvicorn' in their
command line (common when running the dev server with --reload). If found, it
lists them and asks whether to terminate them before running the tests. This
prevents the WatchFiles reloader from restarting the server while tests run.

Usage:
  .\.venv\Scripts\Activate.ps1
  .\scripts\run_tests.ps1
#>

function Find-UvicornProcesses {
    $procs = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine -match 'uvicorn' }
    return $procs
}

$uv = Find-UvicornProcesses
if ($uv) {
    Write-Host "Found running uvicorn processes:" -ForegroundColor Yellow
    $uv | ForEach-Object { Write-Host "  Id=$($_.ProcessId) CmdLine=$($_.CommandLine)" }
    $ans = Read-Host "Terminate these processes before running tests? (y/N)"
    if ($ans -match '^[Yy]') {
        $uv | ForEach-Object { Try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop; Write-Host "Stopped PID $_.ProcessId" } Catch { Write-Host "Failed to stop PID $_.ProcessId: $_" } }
    } else {
        Write-Host "Aborting test run. Stop the dev server (uvicorn) and retry." -ForegroundColor Red
        exit 2
    }
}

# Run pytest with the venv python
& ".\.venv\Scripts\python.exe" -m pytest tests/ -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
