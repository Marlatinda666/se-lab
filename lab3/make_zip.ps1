<#
.SYNOPSIS
    打包实验三提交物：实验3_学号_姓名.zip

.DESCRIPTION
    目录结构（按任务书要求）：
        实验3_241220124_王龙翔/
        ├── 实验报告.pdf
        ├── UML/            （5 套 .puml + .png）
        └── code/           （源码、测试、CMakeLists）

    要求 lab3\实验报告.pdf 已存在（由本人撰写后导出），否则直接报错，
    避免把模板或空文件打进提交包。

.EXAMPLE
    .\make_zip.ps1
#>
[CmdletBinding()]
param(
    [string]$Root = "D:\软件工程\lab1\lab3"
)

$ErrorActionPreference = 'Stop'
$report = Join-Path $Root '实验报告.pdf'
if (-not (Test-Path $report)) {
    throw "找不到 $report。请先写完报告并导出为 PDF（文件名必须是 实验报告.pdf）。"
}

$size = [math]::Round((Get-Item $report).Length / 1KB, 1)
if ($size -lt 20) {
    throw "实验报告.pdf 只有 $size KB，疑似空文件或未导出成功。"
}

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$zip = Join-Path $Root '实验3_241220124_王龙翔.zip'
Remove-Item $zip -Force -ErrorAction SilentlyContinue
$folder = '实验3_241220124_王龙翔'

$fs = [System.IO.File]::Open($zip, [System.IO.FileMode]::Create)
$arch = New-Object System.IO.Compression.ZipArchive($fs, [System.IO.Compression.ZipArchiveMode]::Create)

function Add-Entry($archive, $entryName, $path) {
    $entry = $archive.CreateEntry($entryName, [System.IO.Compression.CompressionLevel]::Optimal)
    $stream = $entry.Open()
    $bytes = [System.IO.File]::ReadAllBytes($path)
    $stream.Write($bytes, 0, $bytes.Length)
    $stream.Dispose()
}

Add-Entry $arch "$folder/实验报告.pdf" $report

Get-ChildItem (Join-Path $Root 'UML') -File | ForEach-Object {
    Add-Entry $arch "$folder/UML/$($_.Name)" $_.FullName
}

# 只打包源码与构建脚本，排除 build 产物
$codeDir = Join-Path $Root 'code'
Get-ChildItem $codeDir -File | ForEach-Object {
    Add-Entry $arch "$folder/code/$($_.Name)" $_.FullName
}
foreach ($sub in @('include', 'src', 'tests')) {
    $dir = Join-Path $codeDir $sub
    Get-ChildItem $dir -Recurse -File | ForEach-Object {
        $relative = $_.FullName.Substring($codeDir.Length + 1) -replace '\\', '/'
        Add-Entry $arch "$folder/code/$relative" $_.FullName
    }
}

$arch.Dispose()
$fs.Dispose()

$reader = [System.IO.Compression.ZipFile]::OpenRead($zip)
Write-Host "`n提交包已生成：$zip" -ForegroundColor Green
Write-Host ("大小 {0:N1} MB，共 {1} 个文件" -f ((Get-Item $zip).Length / 1MB), $reader.Entries.Count)
$reader.Entries | ForEach-Object { Write-Host ("  " + $_.FullName) }
$reader.Dispose()
