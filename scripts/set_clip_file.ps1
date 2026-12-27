param([Parameter(Mandatory=$true)][string]$Path)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
$txt = [IO.File]::ReadAllText($Path, [Text.Encoding]::UTF8)
$txt = $txt -replace "`r`n", "`n"
$non = [regex]::Matches($txt, '[^\x00-\x7F]')
"file=$([IO.Path]::GetFileName($Path)) len=$($txt.Length) non_ascii=$($non.Count) urls=$(([regex]::Matches($txt,'https://')).Count)"
[System.Windows.Forms.Clipboard]::SetText($txt)
"clip_len=$(([System.Windows.Forms.Clipboard]::GetText()).Length)"
