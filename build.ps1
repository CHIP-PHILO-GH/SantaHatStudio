$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$python = if ($env:VIRTUAL_ENV) { Join-Path $env:VIRTUAL_ENV "Scripts\python.exe" } else { ".\.venv\Scripts\python.exe" }
$tag = [guid]::NewGuid().ToString("N")
$dist = "dist\$tag"
& $python -m PyInstaller --windowed --onedir --noupx --name "来顶帽子吧" --distpath $dist --icon hat.ico main.pyw
if ($LASTEXITCODE -ne 0) { throw "Build failed" }
$out = "$dist\来顶帽子吧"
New-Item -ItemType Directory "$out\成品","$out\来顶帽子吧" | Out-Null
Copy-Item -LiteralPath "来顶帽子吧\内置" -Destination "$out\来顶帽子吧" -Recurse
Copy-Item -LiteralPath "README.md","LICENSE","licenses","preview.png" -Destination $out -Recurse
& $python -m zipfile -c "$dist\SantaHatStudio-Windows-x64.zip" $out
if ($LASTEXITCODE -ne 0) { throw "Archive failed" }
Write-Output "$dist\SantaHatStudio-Windows-x64.zip"
