# Fast pre-push gate (~minutes, not test-cov). Full coverage and migrate-check run on GitHub Actions only.
# Usage: .\scripts\ci-fast.ps1
#        .\scripts\ci-fast.ps1 -FeatureIntegration vestibular
param(
    [string]$FeatureIntegration = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Api = Join-Path $Root "apps\api"
$Web = Join-Path $Root "apps\web"
$Py = Join-Path $Api ".venv\Scripts\python.exe"
$LintImports = Join-Path $Api ".venv\Scripts\lint-imports.exe"

if (-not (Test-Path $Py)) {
    Write-Error "API venv not found at $Py"
}

Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue

Push-Location $Api
try {
    & $Py -m ruff check src tests
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Py -m ruff format --check src tests
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Py -m black --check src tests
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Py -m mypy --strict src
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $LintImports
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Py scripts/check_router_imports.py
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Py -m pytest -m "not integration and not clinical" -q
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $Py -m ent.cli.verify_engines
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    if ($FeatureIntegration) {
        $pattern = "tests/integration/test_${FeatureIntegration}*.py"
        $files = Get-ChildItem -Path (Join-Path $Api "tests\integration") -Filter "test_${FeatureIntegration}*.py" -ErrorAction SilentlyContinue
        if ($files) {
            & $Py -m pytest @($files.FullName) -q
            if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        }
    }
}
finally {
    Pop-Location
}

Push-Location $Web
try {
    npm run lint
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    npm run format:check
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    npm run typecheck
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    npm run test -- --run
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
finally {
    Pop-Location
}

Push-Location $Root
try {
    node packages/contracts/scripts/check.mjs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    node packages/i18n-messages/scripts/check.mjs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
finally {
    Pop-Location
}

Write-Host "ci-fast ok (push, then gh run watch for full test-cov + migrate-check on GitHub)."