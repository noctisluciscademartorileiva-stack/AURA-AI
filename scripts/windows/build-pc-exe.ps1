$ErrorActionPreference = 'Stop'
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $ProjectRoot
Write-Host 'AURA AI 0.5.7 - compilacion de escritorio para Windows' -ForegroundColor Cyan
$node = Get-Command node -ErrorAction SilentlyContinue
$npm = Get-Command npm -ErrorAction SilentlyContinue
if (-not $node) { throw 'Node.js no esta instalado. Instala Node.js 20 LTS o superior.' }
if (-not $npm) { throw 'npm no esta disponible. Reinstala Node.js.' }
$nodeMajor = [int]((& node -p "process.versions.node.split('.')[0]").Trim())
if ($nodeMajor -lt 20) { throw "Se requiere Node.js 20 o superior. Version detectada: $nodeMajor" }
node --check .\desktop-main.cjs
if ($LASTEXITCODE -ne 0) { throw 'Error de sintaxis en desktop-main.cjs' }
node --check .\03_WINDOWS_DESKTOP\app.js
if ($LASTEXITCODE -ne 0) { throw 'Error de sintaxis en app.js' }
if (-not (Test-Path '.\node_modules\electron-builder\out\cli\cli.js')) {
  Write-Host 'Instalando Electron y electron-builder desde npm...' -ForegroundColor Yellow
  npm install --no-audit --no-fund
  if ($LASTEXITCODE -ne 0) { throw 'Fallo npm install. Comprueba Internet y vuelve a ejecutar el instalador.' }
}
Write-Host 'Generando instalador NSIS y version portable...' -ForegroundColor Yellow
npm run build:win
if ($LASTEXITCODE -ne 0) { throw 'Fallo electron-builder. Consulta el error anterior.' }
$artifacts = Get-ChildItem '.\dist-pc' -File -ErrorAction SilentlyContinue | Where-Object { $_.Extension -eq '.exe' }
if (-not $artifacts) { throw 'La compilacion termino sin generar archivos EXE.' }
Write-Host 'EXE generados:' -ForegroundColor Green
$artifacts | ForEach-Object { Write-Host (" - " + $_.FullName) }
