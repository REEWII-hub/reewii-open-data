$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms

$path = 'C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\substack_post.html'
$frag = [IO.File]::ReadAllText($path, [Text.Encoding]::UTF8)
$frag = $frag -replace "`r`n", "`n"

$nonAscii = [regex]::Matches($frag, '[^\x00-\x7F]')
if ($nonAscii.Count -gt 0) {
    "WARN non-ascii count=$($nonAscii.Count) sample=" + (($nonAscii | Select-Object -First 5 | ForEach-Object { $_.Value }) -join ',')
}

$headerTemplate = "Version:0.9`r`nStartHTML:{0:D10}`r`nEndHTML:{1:D10}`r`nStartFragment:{2:D10}`r`nEndFragment:{3:D10}`r`n"
$preLen = ($headerTemplate -f 0, 0, 0, 0).Length
$before = "<html><body><!--StartFragment-->"
$after = "<!--EndFragment--></body></html>"

$startHtml = $preLen
$startFrag = $preLen + $before.Length
$endFrag = $startFrag + $frag.Length
$endHtml = $endFrag + $after.Length

$cf = ($headerTemplate -f $startHtml, $endHtml, $startFrag, $endFrag) + $before + $frag + $after

$do = New-Object System.Windows.Forms.DataObject
$do.SetData([System.Windows.Forms.DataFormats]::Html, $cf)
$do.SetData([System.Windows.Forms.DataFormats]::UnicodeText, $frag)
[System.Windows.Forms.Clipboard]::SetDataObject($do, $true)

"frag_len=$($frag.Length) cf_len=$($cf.Length) links=$(([regex]::Matches($frag,'<a ')).Count) header=$($cf.Substring(0, $preLen).Replace("`r`n", ' | '))"
$back = [System.Windows.Forms.Clipboard]::GetData([System.Windows.Forms.DataFormats]::Html)
"clip_html_len=$($back.Length) clip_has_link=$($back.Contains('<a href='))"
