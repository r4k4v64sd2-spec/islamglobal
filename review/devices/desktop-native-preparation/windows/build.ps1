$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not $IsWindows) { throw 'Windows .NET SDK required; no EXE produced.' }
dotnet --info
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'
$env:DOTNET_SKIP_FIRST_TIME_EXPERIENCE = '1'
dotnet restore Preparation.csproj --configfile NuGet.Config -p:NuGetAudit=false
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$revision = (git rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $revision -notmatch '^(?:[a-f0-9]{40}|[a-f0-9]{64})
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$exe = Join-Path $PSScriptRoot 'build/app/ISLAMGLOBALPreparation.exe'
if (-not (Test-Path $exe)) { throw 'Missing native Windows apphost EXE' }
$bytes = [IO.File]::ReadAllBytes($exe)
if ($bytes[0] -ne 77 -or $bytes[1] -ne 90) { throw 'Expected PE executable' }
$p = Start-Process -FilePath $exe -ArgumentList '--self-test' -PassThru -Wait
if ($p.ExitCode -ne 0) { throw "Windows non-GUI locale self-test failed: $($p.ExitCode)" }
'PASS Windows executable localization self-test' | Tee-Object -FilePath build/runtime-selftest.txt
$revision | Set-Content -Encoding ascii build/app/source-revision.txt
Compress-Archive -Path build/app/* -DestinationPath build/islamglobal-windows-preparation-review.zip -Force
(Get-FileHash build/islamglobal-windows-preparation-review.zip -Algorithm SHA256).Hash.ToLower() + '  islamglobal-windows-preparation-review.zip' | Set-Content build/SHA256SUMS
) { throw 'Exact Git revision unavailable' }
dotnet publish Preparation.csproj -c Release --no-restore --no-self-contained -p:SourceRevisionId=$revision -o build/app
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$exe = Join-Path $PSScriptRoot 'build/app/ISLAMGLOBALPreparation.exe'
if (-not (Test-Path $exe)) { throw 'Missing native Windows apphost EXE' }
$bytes = [IO.File]::ReadAllBytes($exe)
if ($bytes[0] -ne 77 -or $bytes[1] -ne 90) { throw 'Expected PE executable' }
$p = Start-Process -FilePath $exe -ArgumentList '--self-test' -PassThru -Wait
if ($p.ExitCode -ne 0) { throw "Windows non-GUI locale self-test failed: $($p.ExitCode)" }
'PASS Windows executable localization self-test' | Tee-Object -FilePath build/runtime-selftest.txt
Compress-Archive -Path build/app/* -DestinationPath build/islamglobal-windows-preparation-review.zip -Force
(Get-FileHash build/islamglobal-windows-preparation-review.zip -Algorithm SHA256).Hash.ToLower() + '  islamglobal-windows-preparation-review.zip' | Set-Content build/SHA256SUMS
