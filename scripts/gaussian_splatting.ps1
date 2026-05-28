param(
    [Parameter(Mandatory = $true)]
    [string]$SparseModelPath,

    [Parameter(Mandatory = $true)]
    [string]$ImagesPath,

    [Parameter(Mandatory = $true)]
    [string]$OutputDir,

    [Parameter(Mandatory = $false)]
    [string]$ExportDir = ".\exports\splat",

    [Parameter(Mandatory = $false)]
    [int]$MaxNumIterations = 15000
)

$ErrorActionPreference = "Stop"
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONLEGACYWINDOWSSTDIO = "utf-8"
$env:TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD = "1"
$env:TORCH_CUDA_ARCH_LIST = "12.0"

[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
[Console]::InputEncoding = [System.Text.UTF8Encoding]::new()
$OutputEncoding = [System.Text.UTF8Encoding]::new()

function Invoke-Checked {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Label,

        [Parameter(Mandatory = $true)]
        [scriptblock]$Command
    )

    $startedAt = Get-Date
    Write-Host ""
    Write-Host "[Gaussian][START] $Label"
    Write-Host "[Gaussian][TIME]  $($startedAt.ToString('yyyy-MM-dd HH:mm:ss'))"

    & $Command

    if ($LASTEXITCODE -ne 0) {
        throw "$Label fehlgeschlagen. Exit Code: $LASTEXITCODE"
    }

    $duration = (Get-Date) - $startedAt
    Write-Host "[Gaussian][OK]    $Label ($([math]::Round($duration.TotalSeconds, 1))s)"
}

Write-Host "========== Gaussian Splatting gestartet =========="
$VsVars = "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"

if (!(Test-Path $VsVars)) {
    throw "vcvars64.bat nicht gefunden: $VsVars"
}

Write-Host "[Gaussian] Lade MSVC-Umgebung: $VsVars"

cmd /c "`"$VsVars`" && set" | ForEach-Object {
    if ($_ -match "^(.*?)=(.*)$") {
        Set-Item -Path "Env:$($matches[1])" -Value $matches[2]
    }
}

Write-Host "[Gaussian] Aktiviere Python venv..."

& ".\.venv\Scripts\Activate.ps1"

Write-Host "[Gaussian] Pruefe Compiler und CUDA..."

Invoke-Checked "Pruefe MSVC Compiler" {
    where.exe cl
}

Invoke-Checked "Pruefe PyTorch CUDA" {
    python -c "import torch; print('torch:', torch.__version__); print('torch cuda:', torch.version.cuda); print('cuda available:', torch.cuda.is_available()); assert torch.cuda.is_available(), 'Torch ist ohne CUDA installiert oder CUDA ist nicht verfuegbar.'; print('gpu:', torch.cuda.get_device_name(0))"
}

if (!(Test-Path $SparseModelPath)) {
    throw "Sparse-Modell nicht gefunden: $SparseModelPath"
}

if (!(Test-Path $ImagesPath)) {
    throw "Image-Ordner nicht gefunden: $ImagesPath"
}

if (!(Test-Path (Join-Path $OutputDir "transforms.json"))) {
    Invoke-Checked "Erstelle Nerfstudio-Daten" {
        ns-process-data images `
            --data $ImagesPath `
            --output-dir $OutputDir `
            --skip-colmap `
            --colmap-model-path $SparseModelPath
    }
} else {
    Write-Host "[Gaussian] Nerfstudio-Daten existieren bereits."
}

$ExperimentName = Split-Path -Leaf $OutputDir

Invoke-Checked "Starte splatfacto Training" {
    ns-train splatfacto `
        --data $OutputDir `
        --output-dir ".\outputs" `
        --experiment-name $ExperimentName `
        --max-num-iterations $MaxNumIterations `
        --pipeline.model.cull-scale-thresh 0.5 `
        --viewer.quit-on-train-completion True
}

$ConfigRoot = Join-Path ".\outputs" $ExperimentName

$LatestConfig = Get-ChildItem -Path $ConfigRoot -Filter "config.yml" -Recurse |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

if (!$LatestConfig) {
    throw "Keine Nerfstudio config.yml gefunden unter: $ConfigRoot"
}

Write-Host "[Gaussian] Neueste config.yml: $($LatestConfig.FullName)"

if (Test-Path $ExportDir) {
    Remove-Item -LiteralPath $ExportDir -Recurse -Force
}

Invoke-Checked "Exportiere Gaussian Splat" {
    ns-export gaussian-splat `
        --load-config $LatestConfig.FullName `
        --output-dir $ExportDir
}

Write-Host ""
Write-Host "========== Gaussian Splatting abgeschlossen =========="