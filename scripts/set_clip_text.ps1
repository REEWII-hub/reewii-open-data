$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms

$src = 'C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\substack_post.html'
$h = [IO.File]::ReadAllText($src, [Text.Encoding]::UTF8)

# anchors -> "Anchor - URL"
$h = [regex]::Replace($h, '<a href="([^"]+)">([^<]+)</a>', { param($m) $m.Groups[2].Value + ' - ' + $m.Groups[1].Value })
$h = [regex]::Replace($h, '<h2>([^<]+)</h2>', { param($m) "`n`n" + $m.Groups[1].Value.ToUpper() + "`n" })
$h = [regex]::Replace($h, '<li>([\s\S]*?)</li>', { param($m) "`n- " + $m.Groups[1].Value })
$h = $h -replace '</?p>', "`n`n"
$h = $h -replace '</?ul>', "`n"
$h = $h -replace '</?blockquote>', "`n"
$h = $h -replace '</?strong>', ''
$h = $h -replace '&amp;', '&'
$h = $h -replace '&nbsp;', ' '
$h = [regex]::Replace($h, "`n{3,}", "`n`n")
$h = $h.Trim() + "`n"

$nonAscii = [regex]::Matches($h, '[^\x00-\x7F]')
"non_ascii=$($nonAscii.Count) len=$($h.Length)"
[IO.File]::WriteAllText('C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\substack_post.txt', $h, (New-Object Text.UTF8Encoding($false)))

[System.Windows.Forms.Clipboard]::SetText($h)
$back = [System.Windows.Forms.Clipboard]::GetText()
"clip_len=$($back.Length) urls=$(([regex]::Matches($back, 'https://reewii\.com')).Count)"
$back.Substring(0, 320)
