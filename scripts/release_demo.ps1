# Rebuild a portable x64 Windows package, keeping build paths out of its binaries.
$ErrorActionPreference = 'Stop'
$root = (Get-Item -LiteralPath (Join-Path $PSScriptRoot '..')).FullName
$prior = @{}
$names = 'CARGO_ENCODED_RUSTFLAGS','DEMO_WASM','DEMO_EXE'
foreach ($name in $names) { $prior[$name] = [Environment]::GetEnvironmentVariable($name) }
function Confirm-ReleaseStep([string]$what) {
    if ($LASTEXITCODE -ne 0) { throw "$what failed" }
}
Push-Location -LiteralPath $root
try {
    $target = if ($env:CARGO_TARGET_DIR) { [IO.Path]::GetFullPath($env:CARGO_TARGET_DIR) } else { Join-Path $root 'target' }
    $opts = @("--remap-path-prefix=$env:USERPROFILE=/profile","--remap-path-prefix=$root=/project","--remap-path-prefix=$target=/build")
    if ($env:CARGO_HOME) { $opts += "--remap-path-prefix=$env:CARGO_HOME=/cargo" }
    $env:CARGO_ENCODED_RUSTFLAGS = $opts -join [char]31
    cargo build --locked --release --lib --target wasm32-unknown-unknown
    Confirm-ReleaseStep 'Rust WebAssembly'
    $env:DEMO_WASM = Join-Path $target 'wasm32-unknown-unknown/release/chengdu_model.wasm'
    $env:CARGO_ENCODED_RUSTFLAGS = ($opts + @('-C','link-arg=/PDBALTPATH:%_PDB%')) -join [char]31
    cargo build --locked --release --features desktop
    Confirm-ReleaseStep 'Rust desktop'
    $env:DEMO_EXE = Join-Path $target 'release/chengdu.exe'
    node demo/build.mjs --desktop
    Confirm-ReleaseStep 'Street assets'
    python scripts/package_demo.py
    Confirm-ReleaseStep 'Packaging'
} finally {
    foreach ($name in $names) { [Environment]::SetEnvironmentVariable($name, $prior[$name]) }
    Pop-Location
}