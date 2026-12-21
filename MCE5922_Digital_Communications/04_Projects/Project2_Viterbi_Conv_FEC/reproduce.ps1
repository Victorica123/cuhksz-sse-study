$ErrorActionPreference = 'Stop'

$projectDir = (Resolve-Path $PSScriptRoot).Path
$linuxDir = (& wsl.exe -d Ubuntu-24.04 -- wslpath -a "$projectDir").Trim()
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($linuxDir)) {
    throw 'Could not resolve the project folder inside Ubuntu-24.04 WSL.'
}

$linuxCommand = "cd '$linuxDir' && RUSTUP_TOOLCHAIN=stable ~/.cargo/bin/cargo test --locked && RUSTUP_TOOLCHAIN=stable ~/.cargo/bin/cargo run --locked --release -- project2 --out results"
& wsl.exe -d Ubuntu-24.04 -- bash -lc $linuxCommand
if ($LASTEXITCODE -ne 0) { throw 'Rust tests or the experiment run failed.' }

$python = 'C:\Users\Victorica123\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw "Bundled Python runtime was not found: $python" }
& $python -X utf8 (Join-Path $projectDir 'scripts\build_report.py')
if ($LASTEXITCODE -ne 0) { throw 'Report PDF generation failed.' }

Write-Host 'Tests, sim_radio experiment tables/figures, and report PDF were regenerated.'
