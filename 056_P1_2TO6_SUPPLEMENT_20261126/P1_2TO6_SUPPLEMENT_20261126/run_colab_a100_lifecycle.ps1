$ErrorActionPreference = "Stop"
$COLAB = "C:\Users\Administrator\.local\bin\colab.exe"
$LOCAL_DIR = "E:\Z\P1_2TO6_SUPPLEMENT_20261126"
$SESSION = "savc_a100"

Write-Host "=== [1/5] Provisioning Colab A100 session: $SESSION ==="
& $COLAB new -s $SESSION --gpu A100
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to provision Colab A100 (exit=$LASTEXITCODE)"
    exit $LASTEXITCODE
}

Write-Host "=== [2/5] Uploading bundle (54.66 MB) & modular .py files ==="
& $COLAB upload -s $SESSION "$LOCAL_DIR\colab_bundle.tar.gz" "/content/colab_bundle.tar.gz"
if ($LASTEXITCODE -ne 0) { & $COLAB stop -s $SESSION; exit $LASTEXITCODE }
& $COLAB upload -s $SESSION "$LOCAL_DIR\compat_sparse.py" "/content/compat_sparse.py"
& $COLAB upload -s $SESSION "$LOCAL_DIR\p1_models_and_ablations.py" "/content/p1_models_and_ablations.py"
& $COLAB upload -s $SESSION "$LOCAL_DIR\p1_colab_tasks.py" "/content/p1_colab_tasks.py"

Write-Host "=== [3/5] Executing p1_colab_runner.ipynb on Colab A100 (timeout=0) ==="
& $COLAB exec -s $SESSION --timeout 0 -f "$LOCAL_DIR\p1_colab_runner.ipynb"
$execRc = $LASTEXITCODE

if ($execRc -eq 0) {
    Write-Host "=== [4/5] Downloading colab_a100_results.tar.gz ==="
    & $COLAB download -s $SESSION "/content/colab_a100_results.tar.gz" "$LOCAL_DIR\colab_a100_results.tar.gz"
    $dlRc = $LASTEXITCODE
    Write-Host "=== [5/5] Immediately shutting down A100 session $SESSION ==="
    & $COLAB stop -s $SESSION
    & $COLAB sessions
    & $COLAB usage
    exit $dlRc
} else {
    Write-Host "=== [WARN] Notebook execution exited with code $execRc; leaving session alive briefly for inspection/fix ==="
    exit $execRc
}
