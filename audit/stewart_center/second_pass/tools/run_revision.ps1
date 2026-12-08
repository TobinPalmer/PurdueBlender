# Stewart Center second pass: one revision pipeline in ONE Blender slot (chain.py), then post-processing.
# Usage:
#   powershell -File audit/stewart_center/second_pass/tools/run_revision.ps1 -Rev r01 [-Steps build,fresh,sp,int,matched]
#     [-NoChain] [-Samples 24] [-Scale 0.75] [-MScale 0.6] [-Prev baseline_next30] [-IntViews a,b]
#     [-Stage] [-Install] [-Wait 50400] [-Timeout 21600]
# -Stage: build, check and render a STAGED asset (<cache>\<rev>\stewart_center.blend) so the official asset stays
#   byte-identical while an earlier revision is still under review (brief section 10 rule 11).
# -Install -NoChain: copy the staged asset byte-for-byte to the official path (SHA checked against the staged
#   fresh_open_check.json); then run fresh_open_check on the official path (express lane).
# All output paths are ABSOLUTE (sp_render / Blender resolve relative paths against the drive root).
param(
  [string]$Rev = 'r01',
  [string]$Steps = 'build,fresh,sp,int,matched',
  [switch]$NoChain,
  [switch]$Stage,
  [switch]$Install,
  [int]$Samples = 24,
  [double]$Scale = 0.75,
  [double]$MScale = 0.6,
  [string]$Prev = 'baseline_next30',
  [string]$IntViews = '',
  [int]$Wait = 50400,
  [int]$Timeout = 21600,
  [string]$Tag = ''
)
$WC = 'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30'
$C = 'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\stewart_center'
Set-Location $WC
$RB = 'audit/second_pass_rossen_next30/tools/run_blender.py'
$T = 'audit/stewart_center/second_pass/tools'
$SP = "$WC\audit\stewart_center\second_pass"
$OUT = "$SP\$Rev"
$CR = "$C\$Rev"
$OFFICIAL = "$WC\modular\buildings\stewart_center.blend"
$ASSET = $OFFICIAL
if ($Stage -or $Install) { $ASSET = "$CR\stewart_center.blend" }
New-Item -ItemType Directory -Force $OUT, "$OUT\comparisons", "$C\logs", $CR | Out-Null

if ($Install) {
  if (-not (Test-Path $ASSET)) { Write-Output "NO STAGED ASSET $ASSET"; exit 1 }
  $s1 = (Get-FileHash $ASSET -Algorithm SHA256).Hash.ToLower()
  $fo = "$OUT\fresh_open_check.json"
  if (Test-Path $fo) {
    $exp = (Get-Content $fo -Raw | ConvertFrom-Json).asset_sha256
    if ($exp -and ($exp -ne $s1)) { Write-Output "STAGED SHA MISMATCH staged=$s1 fresh=$exp"; exit 1 }
  }
  Copy-Item $ASSET $OFFICIAL -Force
  $s2 = (Get-FileHash $OFFICIAL -Algorithm SHA256).Hash.ToLower()
  Write-Output "INSTALL staged=$s1 official=$s2 bytes=$((Get-Item $OFFICIAL).Length)"
  if ($s1 -ne $s2) { Write-Output 'INSTALL SHA MISMATCH'; exit 1 }
  exit 0
}

if (-not $NoChain) {
  $log = "$C\logs\${Rev}${Tag}_chain.log"
  $open = $ASSET; if ($Steps.Split(',') -contains 'build') { $open = "$C\assets\base_firstpass_a10c5e28e0e9.blend" }
  $ia = @(); if ($IntViews) { $ia = @('--int-views', $IntViews) }
  python $RB --building stewart_center --wait $Wait --timeout $Timeout --tail 5 --log $log -- $open --python "$T/chain.py" -- --steps $Steps --asset $ASSET --rev-dir $OUT --cache-dir $CR --samples $Samples --scale $Scale --mscale $MScale @ia *> "$C\logs\${Rev}${Tag}_chain_wrapper.log"
  Write-Output "CHAIN exit=$LASTEXITCODE"
  Select-String -Path $log -Pattern 'BUILD_OK|CHAIN_STEP|CHAIN_DONE|Traceback|Error:' | Select-Object -Last 20 | ForEach-Object { $_.Line }
  if ($Steps.Split(',') -contains 'build') {
    if (-not (Select-String -Path $log -Pattern 'BUILD_OK' -Quiet)) { Write-Output 'BUILD FAILED'; exit 1 }
    # chain.py executed a snapshot of the builder taken when the job got its slot; keep exactly that code
    if (-not (Test-Path "$CR\builder_snapshot.py")) { Write-Output 'NO BUILDER SNAPSHOT'; exit 1 }
    Copy-Item "$CR\builder_snapshot.py" "modular/buildings/build_stewart_center_second_pass_$Rev.py" -Force
  }
}
$sha = (Get-FileHash $ASSET -Algorithm SHA256).Hash.ToLower()
Write-Output "ASSET sha256=$sha bytes=$((Get-Item $ASSET).Length)"
$copy = "$C\assets\${Rev}_$($sha.Substring(0,12)).blend"
if (-not (Test-Path $copy)) { Copy-Item $ASSET $copy }
if (Test-Path "$OUT\fresh_open_check.json") { python -c "import json;d=json.load(open(r'$OUT\fresh_open_check.json'));[print(k,d[k]) for k in ('asset_sha256','object_count','mesh_count','root_is_identity','linked_libraries','external_images','objects_without_material','world_bounds') if k in d]" }
if (Test-Path "$CR\interiors") { python "$T/png_to_jpg.py" "$CR\interiors" "$OUT\interiors" }
if (Test-Path "$CR\matched") { python "$T/png_to_jpg.py" "$CR\matched" "$OUT\matched" }
# photo-matched exterior pairs (match_<photo id>) and interior photo pairs
python "$T/compose_matched.py" --renders "$CR\matched" --out "$OUT\comparisons" --overview matched_exterior_overview.jpg
python "$T/compose_matched.py" --renders "$CR\interiors" --out "$OUT\comparisons" --overview matched_interior_overview.jpg --pairs "conv_loeb_house=int_loeb_stage,ea_1359=int_loeb_house,pced_loeb_IMG_9719=int_loeb_house,pced_fowler_IMG_0953=int_fowler,ea_1350=int_foyer,ea_1340=int_hsse,ea_1344=int_corridor,ea_1346=int_lounge,wa_theater=int_theatre,wa_theater_preevent=int_preevent,wa_admissions_lounge=int_admissions,pt_welcome_5114=int_welcome,ea_1355=int_foyer_north"
# before/after against the previous revision (or the baseline), and the official contact sheet
$views = 'south','north','east','west','southeast','southwest','northeast','northwest','roof','eye_south','eye_north','eye_east','eye_west'
$a = @(); $b = @()
foreach ($v in $views[0..6]) { $a += "$SP\$Prev\$v.png"; $a += "$OUT\$v.png" }
foreach ($v in $views[7..12]) { $b += "$SP\$Prev\$v.png"; $b += "$OUT\$v.png" }
python "$T/contact_sheet.py" --out "$OUT\before_after_1.jpg" --cols 2 --width 1600 @a
python "$T/contact_sheet.py" --out "$OUT\before_after_2.jpg" --cols 2 --width 1600 @b
$ofc = $views | ForEach-Object { "$OUT\$_.png" }
python "$T/contact_sheet.py" --out "$OUT\contact_sheet_$Rev.jpg" --cols 4 --width 1600 @ofc
python -c "import json,os;o=r'$OUT';src={'official_sp_render':'render_settings.json','official_inspection':'inspection.json','interiors':'interiors/render_meta_interiors.json','matched':'matched/render_meta_interiors.json'};m={'revision':'$Rev','asset_sha256':'$sha'};[m.__setitem__(k,json.load(open(os.path.join(o,p)))) for k,p in src.items() if os.path.exists(os.path.join(o,p))];json.dump(m,open(os.path.join(o,'render_meta.json'),'w'),indent=1);print('render_meta keys',list(m))"
Get-ChildItem $OUT -Recurse -Include *.jpg,*.png | Measure-Object -Property Length -Sum | ForEach-Object { "OUT files=$($_.Count) bytes=$($_.Sum)" }
