$dir = $PSScriptRoot
$root = Split-Path (Split-Path $dir)
$exe = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$base = Join-Path $root 'purdue_campus_master_bottom10_fairway_fascia_stage.blend'
$candidate = Join-Path $root 'purdue_campus_master_bottom10_fairway_planar_roof_stage.blend'
$build = Join-Path $dir 'stage_fairway_planar_roof.py'
$verify = Join-Path $dir 'verify_fairway_planar_roof.py'
$export = Join-Path $dir 'extract_fairway_planar_roof.py'
& $exe -b $base --python-exit-code 1 --python $build > (Join-Path $dir 'fairway-planar-roof-stage.log') 2>&1
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $exe -b $candidate --python-exit-code 1 --python $verify --python $export -- --graded > (Join-Path $dir 'fairway-planar-roof-reopen.log') 2>&1
exit $LASTEXITCODE
