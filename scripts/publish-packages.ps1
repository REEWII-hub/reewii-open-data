# 一键发布 ReeWii Open Data 到 npm 与 PyPI
# 用法:
#   .\publish-packages.ps1 -NpmToken npm_xxx -PypiToken pypi-xxx
#   .\publish-packages.ps1 -NpmToken npm_xxx            # 只发 npm
#   .\publish-packages.ps1 -PypiToken pypi-xxx          # 只发 PyPI

param(
    [string]$NpmToken,
    [string]$PypiToken
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$npm = Join-Path $root 'packages\npm'
$pypi = Join-Path $root 'packages\pypi'

if (-not $NpmToken -and -not $PypiToken) {
    Write-Host '没有提供任何 token，退出。' -ForegroundColor Yellow
    exit 1
}

if ($NpmToken) {
    Write-Host '==> npm publish' -ForegroundColor Cyan
    Push-Location $npm
    try {
        # 只在本目录写临时 .npmrc，不污染全局
        $npmrc = Join-Path $npm '.npmrc'
        "//registry.npmjs.org/:_authToken=$NpmToken" | Set-Content -Path $npmrc -Encoding ASCII
        node test.js | Select-Object -Last 1
        npm publish --access public
        if ($LASTEXITCODE -ne 0) { throw "npm publish 失败 (exit $LASTEXITCODE)" }
        Write-Host 'npm 发布成功: https://www.npmjs.com/package/reewii-open-data' -ForegroundColor Green
    }
    finally {
        Remove-Item (Join-Path $npm '.npmrc') -ErrorAction SilentlyContinue
        Pop-Location
    }
}

if ($PypiToken) {
    Write-Host '==> twine upload' -ForegroundColor Cyan
    Push-Location $pypi
    try {
        if (-not (Test-Path 'dist')) {
            python -m build
        }
        python -m twine check dist/*
        if ($LASTEXITCODE -ne 0) { throw 'twine check 失败' }
        $env:TWINE_USERNAME = '__token__'
        $env:TWINE_PASSWORD = $PypiToken
        python -m twine upload dist/* --non-interactive
        if ($LASTEXITCODE -ne 0) { throw "twine upload 失败 (exit $LASTEXITCODE)" }
        Write-Host 'PyPI 发布成功: https://pypi.org/project/reewii-open-data/' -ForegroundColor Green
    }
    finally {
        Remove-Item Env:TWINE_PASSWORD -ErrorAction SilentlyContinue
        Remove-Item Env:TWINE_USERNAME -ErrorAction SilentlyContinue
        Pop-Location
    }
}

Write-Host ''
Write-Host '下一步（发布成功后）：' -ForegroundColor Yellow
Write-Host '  1. 等 5-10 分钟让 CDN 生效'
Write-Host '  2. 访问 npmjs.com / pypi.org 的包页面，截图存档'
Write-Host '  3. 把两个包页面链接回填到官网 Organization.sameAs 与 open-data 页的 Where it has been shared'
Write-Host '  4. libraries.io 通常在 24-48 小时内自动建立项目页，届时检查是否已收录'
