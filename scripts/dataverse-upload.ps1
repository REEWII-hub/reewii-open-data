# 用 Harvard Dataverse REST API 建档并上传数据集（绕过浏览器）
# 用法:
#   .\dataverse-upload.ps1 -Token <API_TOKEN>
#   .\dataverse-upload.ps1 -Token <API_TOKEN> -Publish     # 上传后直接发布
# 前置: Dataverse 账号已注册并激活
# Token 获取: 登录后右上角用户名 -> Account Information -> API Token -> Create Token

param(
    [Parameter(Mandatory = $true)][string]$Token,
    [switch]$Publish,
    [string]$Alias = 'reewii',
    [string]$Zip = 'C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-open-data-v2.2.0.zip'
)

$ErrorActionPreference = 'Stop'
$base = 'https://dataverse.harvard.edu'
$headers = @{ 'X-Dataverse-key' = $Token }

function Call-Dv {
    param([string]$Method, [string]$Path, $Body)
    $uri = "$base$Path"
    try {
        if ($null -eq $Body) {
            return Invoke-RestMethod -Uri $uri -Method $Method -Headers $headers -TimeoutSec 90
        }
        return Invoke-RestMethod -Uri $uri -Method $Method -Headers $headers -Body $Body -ContentType 'application/json; charset=utf-8' -TimeoutSec 120
    }
    catch {
        $detail = $_.ErrorDetails.Message
        if (-not $detail) { $detail = $_.Exception.Message }
        throw "HTTP $($Method) $Path -> $detail"
    }
}

Write-Host '== 1. 校验 token / 账号' -ForegroundColor Cyan
$me = Call-Dv 'GET' '/api/users/:me'
Write-Host ("   登录身份: {0} ({1})" -f $me.data.displayName, $me.data.email)
$isSuper = $me.data.superuser
Write-Host ("   superuser: {0}" -f $isSuper)

Write-Host '== 2. 检查目标 dataverse 是否已存在' -ForegroundColor Cyan
$dvExists = $false
try {
    $null = Call-Dv 'GET' "/api/dataverses/$Alias"
    $dvExists = $true
    Write-Host "   dataverse '$Alias' 已存在，跳过创建"
}
catch {
    Write-Host "   dataverse '$Alias' 不存在，准备创建"
}

if (-not $dvExists) {
    $dvBody = @{
        name               = 'ReeWii Open Data'
        alias              = $Alias
        affiliate          = 'ReeWii'
        description        = 'US furniture dimension and clearance datasets: 24 tables, 275 rows, inches. Closed size plus the clearance each piece needs in use. CC BY 4.0.'
        dataverseType      = 'ORGANIZATIONS_INSTITUTIONS'
        dataverseContacts  = @(@{ contactEmail = 'reewiin@gmail.com' })
    } | ConvertTo-Json -Depth 6

    try {
        $created = Call-Dv 'POST' '/api/dataverses/:root' $dvBody
        Write-Host ("   创建成功: {0}" -f $created.data.alias) -ForegroundColor Green
    }
    catch {
        Write-Host '   在 root 下创建被拒，尝试直接创建 dataset 到 root（若也失败需要管理员授权）' -ForegroundColor Yellow
        $Alias = ':root'
    }
}

Write-Host '== 3. 创建 dataset 草稿（不发布）' -ForegroundColor Cyan

$desc = @'
24 CSV tables (275 rows) of US furniture dimensions and the clearance each piece needs in use, in inches. Most furniture specs describe the closed dimension only: a 60 inch dresser is 60 inches until the drawer is pulled out and it becomes 78. These tables carry both the closed size and the in-use size, plus required clearance for circulation, opening and access. Every row records source type (ADA code, regulation, published standard, industry standard, editorial constant), the source wording, a public source URL, and the date last verified. Scope: US residential interiors, inches only.
'@

$keyword = @('furniture', 'dimensions', 'clearance', 'interior design', 'home', 'sofa', 'rug', 'mattress', 'room planning')

$kwFields = @()
foreach ($k in $keyword) {
    $kwFields += @{
        keywordValue   = @{ typeName = 'keywordValue'; multiple = $false; typeClass = 'primitive'; value = $k }
        keywordVocab   = @{ typeName = 'keywordVocabulary'; multiple = $false; typeClass = 'primitive'; value = '' }
        keywordVocabURI = @{ typeName = 'keywordVocabularyURI'; multiple = $false; typeClass = 'primitive'; value = '' }
    }
}

$datasetBody = @{
    datasetVersion = @{
        license = @{ name = 'CC BY 4.0'; uri = 'http://creativecommons.org/licenses/by/4.0' }
        metadataBlocks = @{
            citation = @{
                fields = @(
                    @{ typeName = 'title'; multiple = $false; typeClass = 'primitive'; value = 'ReeWii Open Data: US furniture dimension and clearance datasets, v2.2.0' },
                    @{ typeName = 'author'; multiple = $true; typeClass = 'compound'; value = @(
                        @{
                            authorName       = @{ typeName = 'authorName'; multiple = $false; typeClass = 'primitive'; value = 'ReeWii Open Data' }
                            authorAffiliation = @{ typeName = 'authorAffiliation'; multiple = $false; typeClass = 'primitive'; value = 'ReeWii' }
                        }
                    )},
                    @{ typeName = 'datasetContact'; multiple = $true; typeClass = 'compound'; value = @(
                        @{
                            datasetContactName  = @{ typeName = 'datasetContactName'; multiple = $false; typeClass = 'primitive'; value = 'ReeWii Open Data' }
                            datasetContactEmail = @{ typeName = 'datasetContactEmail'; multiple = $false; typeClass = 'primitive'; value = 'reewiin@gmail.com' }
                        }
                    )},
                    @{ typeName = 'dsDescription'; multiple = $true; typeClass = 'compound'; value = @(
                        @{ dsDescriptionValue = @{ typeName = 'dsDescriptionValue'; multiple = $false; typeClass = 'primitive'; value = $desc } }
                    )},
                    @{ typeName = 'subject'; multiple = $true; typeClass = 'controlledVocabulary'; value = @('Engineering', 'Other') },
                    @{ typeName = 'keyword'; multiple = $true; typeClass = 'compound'; value = $kwFields },
                    @{ typeName = 'depositor'; multiple = $false; typeClass = 'primitive'; value = 'ReeWii Open Data' },
                    @{ typeName = 'dateOfDeposit'; multiple = $false; typeClass = 'primitive'; value = (Get-Date -Format 'yyyy-MM-dd') },
                    @{ typeName = 'notesText'; multiple = $false; typeClass = 'primitive'; value = 'Dataset hub: https://reewii.com/pages/open-data | Website: https://reewii.com | Source: https://github.com/REEWII-hub/reewii-open-data | Also mirrored on Zenodo (DOI 10.5281/zenodo.25290889), Hugging Face and Kaggle.' }
                )
            }
        }
    }
} | ConvertTo-Json -Depth 12 -Compress

$dsUri = "/api/dataverses/$Alias/datasets"
$res = Invoke-RestMethod -Uri "$base$dsUri" -Method POST -Headers $headers -Body ([System.Text.Encoding]::UTF8.GetBytes($datasetBody)) -ContentType 'application/json; charset=utf-8' -TimeoutSec 120
$datasetId = $res.data.id
$persistentUrl = $res.data.persistentUrl
Write-Host ("   dataset 已建: id={0} {1}" -f $datasetId, $persistentUrl) -ForegroundColor Green

Write-Host '== 4. 上传文件' -ForegroundColor Cyan
if (-not (Test-Path $Zip)) { throw "找不到 zip: $Zip" }
Add-Type -AssemblyName System.Net.Http
$client = New-Object System.Net.Http.HttpClient
$client.Timeout = [TimeSpan]::FromMinutes(5)
$content = New-Object System.Net.Http.MultipartFormDataContent
$bytes = [System.IO.File]::ReadAllBytes($Zip)
$fileContent = New-Object System.Net.Http.ByteArrayContent($bytes)
$fileContent.Headers.ContentType = [System.Net.Http.Headers.MediaTypeHeaderValue]::Parse('application/zip')
$content.Add($fileContent, 'file', [System.IO.Path]::GetFileName($Zip))
$req = New-Object System.Net.Http.HttpRequestMessage('POST', "$base/api/datasets/$datasetId/add")
$req.Headers.Add('X-Dataverse-key', $Token)
$req.Content = $content
$resp = $client.SendAsync($req).Result
$respBody = $resp.Content.ReadAsStringAsync().Result
if (-not $resp.IsSuccessStatusCode) { throw "上传失败: $($resp.StatusCode) $respBody" }
Write-Host '   上传完成' -ForegroundColor Green

Write-Host '== 5. 结果' -ForegroundColor Cyan
$final = Invoke-RestMethod -Uri "$base/api/datasets/$datasetId" -Headers $headers -TimeoutSec 60
Write-Host ("   标题: {0}" -f $final.data.latestVersion.metadataBlocks.citation.fields[0].value)
Write-Host ("   文件数: {0}" -f $final.data.latestVersion.files.Count)
Write-Host ("   状态: {0}" -f $(if ($final.data.latestVersion.versionState) { $final.data.latestVersion.versionState } else { 'DRAFT' }))
Write-Host ("   页面: {0}" -f $persistentUrl)

if ($Publish) {
    Write-Host '== 6. 发布' -ForegroundColor Cyan
    $pub = Call-Dv 'POST' "/api/datasets/$datasetId/actions/:publish?type=major" $null
    Write-Host ("   已发布: {0}" -f $pub.data.persistentUrl) -ForegroundColor Green
}
else {
    Write-Host ''
    Write-Host '当前是草稿，页面上需要你自己看一眼再发布。' -ForegroundColor Yellow
    Write-Host ("   预览地址: https://dataverse.harvard.edu/privateurl.xhtml 或直接看 {0}" -f $persistentUrl)
    Write-Host '   确认无误后重跑并加 -Publish，或在网页上点 Publish。'
}

Write-Host ''
Write-Host '发布后要做的三件事：' -ForegroundColor Yellow
Write-Host '  1. 把 dataset 页面链接回填到官网 Organization.sameAs'
Write-Host '  2. 加到 open-data 页 Where it has been shared 区块'
Write-Host '  3. 记录到外链台账'
