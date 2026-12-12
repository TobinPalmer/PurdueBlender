$file = Join-Path $PSScriptRoot 'fairway-planar-roof-run.ps1'
Start-Process powershell.exe -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$file`"" -WindowStyle Hidden -PassThru | Select-Object -ExpandProperty Id
