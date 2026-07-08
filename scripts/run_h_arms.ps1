# Quota-resilient serial H-program runner (foreman use).
# Runs the remaining arms ONE AT A TIME; on failure (quota window, transient),
# sleeps and retries the same arm — every arm resumes from its run directory.
# Max 15 attempts/arm with 20-minute sleeps rides out a ~5h quota window.

$ErrorActionPreference = "Continue"
Set-Location C:\Users\Q\code\metanovel

# v2: ALL arms rerun under identical code (Q, 2026-07-07: a mid-experiment
# machinery change splits the comparison set across code versions — never mix).
$arms = @("FULL", "H1-fixed", "H2-nograph", "H3-nostate", "H5-nodiscourse", "H6-norevision")
$maxAttempts = 15
$sleepSeconds = 1200

foreach ($arm in $arms) {
    $done = $false
    for ($i = 1; $i -le $maxAttempts -and -not $done; $i++) {
        Write-Output "[$(Get-Date -Format o)] arm=$arm attempt=$i"
        uv run python -m metanovel.supervisor `
            --config "experiments/h-program/$arm.json" `
            --brief-file experiments/novella-brief-edge-of-charted-space.md `
            --out "runs/h-program-v2/$arm"
        if ($LASTEXITCODE -eq 0) {
            Write-Output "[$(Get-Date -Format o)] arm=$arm COMPLETE"
            $done = $true
        } else {
            Write-Output "[$(Get-Date -Format o)] arm=$arm failed (exit $LASTEXITCODE); sleeping $sleepSeconds s"
            Start-Sleep -Seconds $sleepSeconds
        }
    }
    if (-not $done) {
        Write-Output "[$(Get-Date -Format o)] arm=$arm EXHAUSTED $maxAttempts attempts - continuing to next arm"
    }
}
Write-Output "[$(Get-Date -Format o)] H-PROGRAM RUNNER FINISHED"
