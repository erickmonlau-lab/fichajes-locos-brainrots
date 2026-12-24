# Instalacion propia: igual que la del autor, pero SIN nvdiffrast, nvdiffrec ni RMBG-2.0 (uso no comercial)
$ErrorActionPreference='Continue'; $R=$PSScriptRoot; Set-Location "$R\code"
$env:PYTHONNOUSERSITE='1'; $env:PIP_DISABLE_PIP_VERSION_CHECK='1'; $env:PIP_CONFIG_FILE='NUL'; $env:HF_HOME="$R\code\models"; $env:HF_HUB_DISABLE_SYMLINKS_WARNING='1'; $env:PIP_NO_CACHE_DIR='1'; $env:PYTHONPATH=''; $env:PYTHONHOME=''
function Paso($n,$b){ Write-Output "== $n $(Get-Date -Format HH:mm:ss)"; & $b; if($LASTEXITCODE -ne 0){ Write-Output "FALLO $n ($LASTEXITCODE)"; exit 1 } }
$P="$R\tools\python\python.exe"; $V="$R\code\venv\Scripts\python.exe"
if(-not (Test-Path $V)){
 Paso 'pip' { & $P "$R\tools\python\get-pip.py" 'pip==26.3' }
 Paso 'virtualenv' { & $P -m pip install virtualenv==21.15.6 distlib==0.4.4 filelock==3.25.2 platformdirs==4.14.5 python-discovery==1.9.5 packaging==26.3 }
 Paso 'venv' { & $P -m virtualenv --no-periodic-update --pip embed --setuptools embed "$R\code\venv" }
}
Paso 'torch' { & $V -m pip install torch==2.8.0+cu128 torchvision==0.23.0+cu128 --no-deps --index-url https://download.pytorch.org/whl/cu128 --retries 10 --timeout 60 }
Paso 'paquetes' { & $V -m pip install -r requirements-lock.txt --retries 10 --timeout 60 }
foreach($w in Get-ChildItem whl\*.whl | Where-Object { $_.Name -notmatch '^(nvdiff|pillow)' }){ Paso $w.Name { & $V -m pip install --force-reinstall --no-deps $w.FullName } }
Paso 'modelos' { & $V "$R\bajar_modelos.py" }
Write-Output "== FIN $(Get-Date -Format HH:mm:ss)"
