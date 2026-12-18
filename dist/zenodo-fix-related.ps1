param([switch]$Publish)

$ProgressPreference = 'SilentlyContinue'
$ErrorActionPreference = 'Stop'

$token = $env:ZENODO_TOKEN
if (-not $token) { throw 'ZENODO_TOKEN is not set' }
$proxy = 'http://127.0.0.1:7890'
$headers = @{ Authorization = "Bearer $token"; 'Content-Type' = 'application/json' }
$api = 'https://zenodo.org/api/records/25243604'

$draft = Invoke-RestMethod -Uri "$api/draft" -Headers $headers -Proxy $proxy -TimeoutSec 90
$meta = $draft.metadata

# 只保留可写字段，避免把只读的 doi / relations / access_right 回写导致 400
$payload = [ordered]@{
  title               = $meta.title
  publication_date    = $meta.publication_date
  description         = $meta.description
  creators            = $meta.creators
  keywords            = $meta.keywords
  version             = $meta.version
  language            = $meta.language
  resource_type       = $meta.resource_type
  license             = $meta.license
  related_identifiers = @(
    [ordered]@{ identifier = 'https://reewii.com/pages/open-data'; scheme = 'url'; relation = 'isDocumentedBy'; resource_type = 'publication-other' },
    [ordered]@{ identifier = 'https://github.com/REEWII-hub/reewii-open-data/releases/tag/v2.0.0'; scheme = 'url'; relation = 'isVersionOf'; resource_type = 'software' },
    [ordered]@{ identifier = 'https://doi.org/10.6084/m9.figshare.35336998'; scheme = 'doi'; relation = 'isIdenticalTo'; resource_type = 'dataset' },
    [ordered]@{ identifier = 'https://www.kaggle.com/datasets/reewiishop/reewii-open-data'; scheme = 'url'; relation = 'isIdenticalTo'; resource_type = 'dataset' },
    [ordered]@{ identifier = 'https://huggingface.co/datasets/reewii/reewii-open-data'; scheme = 'url'; relation = 'isIdenticalTo'; resource_type = 'dataset' }
  )
}
if ($meta.notes) { $payload.notes = $meta.notes }

$body = @{ metadata = $payload } | ConvertTo-Json -Depth 12 -Compress

$updated = Invoke-RestMethod -Method Put -Uri "$api/draft" -Headers $headers -Body $body -Proxy $proxy -TimeoutSec 120
Write-Output "PUT status=$($updated.status)"
$updated.metadata.related_identifiers | ForEach-Object { Write-Output ("  {0} -> {1}" -f $_.relation, $_.identifier) }

if ($Publish) {
  $pub = Invoke-RestMethod -Method Post -Uri "$api/draft/actions/publish" -Headers $headers -Proxy $proxy -TimeoutSec 180
  Write-Output "PUBLISHED status=$($pub.status) doi=$($pub.doi) version=$($pub.metadata.version)"
} else {
  Write-Output 'dry run: pass -Publish to apply to the public record'
}
