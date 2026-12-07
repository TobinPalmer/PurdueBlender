# Lambertus Hall second pass: full revision pipeline (build, gates, official + extra renders, sheets).
# Usage (any cwd):  powershell -NoProfile -ExecutionPolicy Bypass -File audit\lambertus_hall\second_pass\tools\run_rev.ps1 -Rev r01 [-SkipBuild] [-SkipExtra]
# Every Blender call goes through the batch wrapper run_blender.py; all output paths are absolute.
param([string]$Rev = "r01", [switch]$SkipBuild, [switch]$SkipExtra, [int]$ExtraRes = 1000, [int]$ExtraSamples = 12)
$W = "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
$C = "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lambertus_hall"
Set-Location $W
$A = "$W\modular\buildings\lambertus_hall.blend"
$R = "$W\audit\lambertus_hall\second_pass\$Rev"
$L = "$C\logs\$Rev"
$T = "audit/lambertus_hall/second_pass/tools"
$RB = "audit/second_pass_rossen_next30/tools/run_blender.py"
New-Item -ItemType Directory -Force -Path "$R\renders", "$R\extra", $L, "$C\assets" | Out-Null
function Step($n) { "=== $n $((Get-Date).ToUniversalTime().ToString('HH:mm:ss'))Z" }

if (-not $SkipBuild) {
    Step "build"
    # snapshot first and build from the snapshot, so the _rNN copy is exactly what was built even if the
    # main builder is edited while the job waits for a slot
    Copy-Item modular/buildings/build_lambertus_hall_second_pass.py "modular/buildings/build_lambertus_hall_second_pass_$Rev.py" -Force
    python $RB --building lambertus_hall --wait 36000 --log "$L\build.log" --tail 4 -- --python "modular/buildings/build_lambertus_hall_second_pass_$Rev.py"
    if ($LASTEXITCODE -ne 0) { "BUILD FAILED exit $LASTEXITCODE (log $L\build.log)"; exit 1 }
    Select-String -Path "$L\build.log" -Pattern "LMBS_BUILD|factory scene kept|orphans_purge skipped|Traceback|Error" | ForEach-Object { $_.Line }
}
$sha = (Get-FileHash $A -Algorithm SHA256).Hash.ToLower()
"ASSET sha256=$sha size=$((Get-Item $A).Length)"
Copy-Item $A "$C\assets\${Rev}_$($sha.Substring(0,12)).blend" -Force

# One Blender job (one wait in the machine-wide slot queue) for the fresh-open check, the official renders and the
# extra renders (tools/chain.py; Blender opens the asset at startup, so the first step is a genuine fresh open).
$steps = @(
    @{ name = "fresh_open"; script = "audit/second_pass_rossen_next30/tools/fresh_open_check.py"; argv = @("Asset_lambertus_hall", "Building_lambertus_hall", "AssetRoot", "$R\fresh_open_$Rev.json", "Lambertus Hall | GIS perimeter shell") },
    @{ name = "sp_render"; script = "scripts/second_pass/sp_render.py"; argv = @($A, "$R\renders", "--res", "1100", "--samples", "24", "--collection", "Asset_lambertus_hall") }
)
if (-not $SkipExtra) {
    $steps += @{ name = "render_extra"; script = "$T/render_extra.py"; argv = @("--out", "$R\extra", "--res", "$ExtraRes", "--samples", "$ExtraSamples", "--clean") }
}
$sj = "$L\chain_steps.json"
ConvertTo-Json -InputObject $steps -Depth 5 | Set-Content -Path $sj -Encoding UTF8
Step "chained Blender job (fresh-open check, official renders, extra renders)"
python $RB --building lambertus_hall --timeout 28800 --wait 36000 --log "$L\chain.log" --tail 12 -- $A --python "$T/chain.py" -- $sj
"chain exit $LASTEXITCODE"
Select-String -Path "$L\chain.log" -Pattern "^CHAIN " | ForEach-Object { $_.Line }
Step "brush / machine-path scan"
python "$C\scripts\scan_blend_strings.py" $A "Program Files" essentials_brushes-gp_draw 2>&1 | Tee-Object -FilePath "$R\brush_scan_$Rev.txt"
python "$T/contact_sheet.py" tojpg "$R\renders"
python "$T/contact_sheet.py" sheet "$R\renders" "$R\renders\contact_$Rev.jpg" --cols 4 --width 1600 --labels

if (-not $SkipExtra) {
    Step "extra render sheets"
    $dirs = @("$R\extra") + @(Get-ChildItem "$R\extra" -Directory -Recurse | ForEach-Object { $_.FullName })
    foreach ($d in $dirs) {
        if (Get-ChildItem $d -Filter *.png -File) {
            python "$T/contact_sheet.py" tojpg $d
            python "$T/contact_sheet.py" sheet $d "$d\contact_$(Split-Path $d -Leaf).jpg" --cols 3 --width 1600 --labels
        }
    }
    Step "comparisons"
    python "$T/make_comparisons.py" $R --before "$W\audit\lambertus_hall\second_pass\baseline_next30"
}
Step "done"
Get-ChildItem $R -Recurse -File | Measure-Object -Property Length -Sum | ForEach-Object { "files=$($_.Count) bytes=$($_.Sum)" }
