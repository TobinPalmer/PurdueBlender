# Knoy Hall second pass: finalize one revision from an iteration build (copy, cache, reopen, render, sheets).
# Usage: powershell -ExecutionPolicy Bypass -File finalize_rev.ps1 -Rev r01 -Src <iter blend> -BuildLog <iter build_log.json> -ExpectSha <sha>
param(
    [Parameter(Mandatory = $true)][string]$Rev,
    [Parameter(Mandatory = $true)][string]$Src,
    [Parameter(Mandatory = $true)][string]$BuildLog,
    [string]$ExpectSha = "",
    [string]$Prev = "baseline_next30",
    [string]$PrevTag = "r00",
    [int]$ExtraRes = 900,
    [int]$ExtraSamples = 16,
    [switch]$SkipSp,
    [switch]$SkipExtra,
    [switch]$SkipFresh,
    [switch]$ForceBuilderCopy,
    [string]$SpViews = "",
    [string]$ExtraViews = "",
    [int]$ExtraTimeout = 9000,
    [string]$Note = ""
)
$wc = "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
$c = "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall"
Set-Location $wc
$s = "$wc\audit\knoy_hall\second_pass"
$t = "$s\tools"
$asset = "$wc\modular\buildings\knoy_hall.blend"
$rd = "$s\$Rev"
$ci = "$c\iter\$Rev"
$rb = "audit/second_pass_rossen_next30/tools/run_blender.py"
New-Item -ItemType Directory -Force $rd | Out-Null
New-Item -ItemType Directory -Force $ci | Out-Null
New-Item -ItemType Directory -Force "$c\assets" | Out-Null

$srcSha = (Get-FileHash $Src -Algorithm SHA256).Hash.ToLower()
if ($ExpectSha -and ($srcSha -ne $ExpectSha.ToLower())) { "SOURCE SHA MISMATCH $srcSha"; exit 1 }
Copy-Item $Src $asset -Force
Copy-Item $BuildLog "$rd\build_log.json" -Force
$sha = (Get-FileHash $asset -Algorithm SHA256).Hash.ToLower()
if ($sha -ne $srcSha) { "COPY SHA MISMATCH $sha"; exit 1 }
"asset sha $sha size $((Get-Item $asset).Length)"
foreach ($b in @("build_knoy_hall_second_pass", "build_knoy_hall_geometry")) {
    $dst = "$wc\modular\buildings\$($b)_$Rev.py"
    if ($ForceBuilderCopy -or -not (Test-Path $dst)) { Copy-Item "$wc\modular\buildings\$b.py" $dst -Force; "builder copy -> $dst" }
    else { "builder copy kept (exists): $dst" }
}
$cacheCopy = "$c\assets\$($Rev)_$($sha.Substring(0,12)).blend"
Copy-Item $asset $cacheCopy -Force
"cache copy $cacheCopy sha $((Get-FileHash $cacheCopy -Algorithm SHA256).Hash.ToLower())"

if (-not $SkipFresh) {
    python $rb --building knoy_hall --tail 4 -- "$asset" --python "$wc\audit\second_pass_rossen_next30\tools\fresh_open_check.py" -- Asset_knoy_hall Building_knoy_hall AssetRoot_knoy_hall "$rd\fresh_open.json" KNOY_Footprint_Reference_Wire
    if ($LASTEXITCODE -ne 0) { "fresh_open FAILED"; exit 1 }
    python "$t\summarize_json.py" "$rd\fresh_open.json"
}

if (-not $SkipSp) {
    $spArgs = @("$asset", "$rd", "--res", "1100", "--samples", "24", "--collection", "Asset_knoy_hall")
    if ($SpViews) { $spArgs += @("--views", $SpViews) }
    python $rb --building knoy_hall --timeout 5400 --tail 4 -- --python "$wc\scripts\second_pass\sp_render.py" -- @spArgs
    if ($LASTEXITCODE -ne 0) { "sp_render FAILED"; exit 1 }
    python "$t\contact.py" "$ci\sp_contact.jpg" --cols 4 "$rd"
}
if (-not $SkipExtra) {
    $exArgs = @("$asset", "$rd\extra", "--viewfile", "$t\knoy_views.json", "--res", "$ExtraRes", "--samples", "$ExtraSamples", "--format", "JPEG")
    if ($ExtraViews) { $exArgs += @("--views", $ExtraViews) }
    python $rb --building knoy_hall --timeout $ExtraTimeout --tail 4 -- --python "$t\render_knoy_extra.py" -- @exArgs
    if ($LASTEXITCODE -ne 0) { "extra renders FAILED"; exit 1 }
    python "$t\make_sheets.py" match "$t\knoy_views.json" "$s\sources" "$rd\extra" "$rd\comparisons" --tag $Rev
    foreach ($g in @("int", "close", "glaze", "plan", "section", "cut3d")) {
        $f = @(Get-ChildItem "$rd\extra\$($g)_*.jpg" | ForEach-Object { $_.FullName })
        if ($f.Count -gt 0) { python "$t\contact.py" "$ci\sheet_$g.jpg" --cols 3 $f }
    }
}
if (Test-Path "$s\$Prev") {
    python "$t\make_sheets.py" beforeafter "$s\$Prev" "$rd" "$rd\comparisons" --before $PrevTag --after $Rev
}
$meta = [ordered]@{
    revision = $Rev; asset_sha256 = $sha
    sp_render = [ordered]@{ script = "scripts/second_pass/sp_render.py"; res = 1100; samples = 24; collection = "Asset_knoy_hall"; engine = "CYCLES CPU"; out = "audit/knoy_hall/second_pass/$Rev/" }
    extra = [ordered]@{ script = "audit/knoy_hall/second_pass/tools/render_knoy_extra.py"; viewfile = "audit/knoy_hall/second_pass/tools/knoy_views.json"; res = $ExtraRes; samples = $ExtraSamples; format = "JPEG"; meta = "audit/knoy_hall/second_pass/$Rev/extra/render_meta.json" }
    comparisons = "audit/knoy_hall/second_pass/$Rev/comparisons/"
    note = $Note
}
$meta | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 "$rd\render_meta.json"
"FINALIZE DONE $Rev $sha"
