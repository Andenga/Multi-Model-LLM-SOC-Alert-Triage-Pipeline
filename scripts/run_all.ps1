$models = "foundation-sec:8b-instruct", "qwen3.5:4b"
$prompt = "v3_abstain"

foreach ($model in $models) {
    Write-Host "`n===== $model ($prompt) =====" -ForegroundColor Cyan

    python -m triageforge run --provider local --model $model --prompt $prompt --split dev --no-cache --tag v3
    if ($LASTEXITCODE -ne 0) { Write-Host "Run failed for $model"; continue }

    # folder names start with the date and time, so the last one is the newest
    $run = (Get-ChildItem eval\results\runs -Directory | Sort-Object Name | Select-Object -Last 1).Name
    Write-Host "RUN_ID = $run"
    python -c "from eval.score import *; d=load('$run'); print(score(d)); print(abstention(d))"

    python scripts/run_injection.py local $model $prompt
}