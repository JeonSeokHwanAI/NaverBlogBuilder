# 폴더의 jpg마다 윈도 OCR(한국어)로 글자 수·글자 영역 비율을 재서 JSON으로 출력 (편집 썸네일 / 그냥 사진 구분용)
# usage: powershell -NoProfile -File ocr_text.ps1 <IMG_DIR> <OUT_JSON> [-Skip <기존 JSON>]
param([string]$Dir, [string]$Out)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait() | Out-Null; $task.Result }
$null = [Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime]
$lang = New-Object Windows.Globalization.Language 'ko'
$eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)
$res = @{}
if (-not $eng) { throw 'OCR 엔진(ko) 없음' }
if (Test-Path $Out) { (Get-Content $Out -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $res[$_.Name] = $_.Value } }
Get-ChildItem $Dir -Filter *.jpg | ForEach-Object {
    $k = $_.BaseName
    if ($res.ContainsKey($k)) { return }
    try {
        $f = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($_.FullName)) ([Windows.Storage.StorageFile])
        $s = Await ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
        $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bmp = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $r = Await ($eng.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
        $chars = 0; $area = 0.0; $mh = 0.0; $big = 0
        foreach ($ln in $r.Lines) { foreach ($w in $ln.Words) {
            $chars += $w.Text.Length; $area += $w.BoundingRect.Width * $w.BoundingRect.Height
            $hh = $w.BoundingRect.Height / $bmp.PixelHeight; if ($hh -gt $mh) { $mh = $hh }
            if ($hh -ge 0.045) { $big += $w.Text.Length } } }
        # c=글자 수, a=글자 면적 비율, mh=가장 큰 글자 높이/이미지 높이, big=큰 글자(높이 4.5% 이상) 수
        $res[$k] = @{ c = $chars; a = [math]::Round($area / ($bmp.PixelWidth * $bmp.PixelHeight), 4); mh = [math]::Round($mh, 3); big = $big; t = (($r.Lines | ForEach-Object { $_.Text }) -join ' / ') }
        $s.Dispose()
    } catch { $res[$k] = @{ c = -1; a = 0; t = "ERR" } }
}
$res | ConvertTo-Json -Depth 3 | Out-File $Out -Encoding utf8
"ocr " + $res.Count
