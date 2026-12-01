$ErrorActionPreference = 'Stop'

$root = 'C:\cours\A4\ville int\smart-screen'
$build = Join-Path $root 'docs\build'
$docs = Join-Path $root 'docs'

$jobs = @(
    @{
        Raw = Join-Path $build 'manual-zh-clean.docx'
        Docx = Join-Path $docs '智慧企业信息展示系统_操作手册_V2.0.docx'
        Pdf = Join-Path $docs '智慧企业信息展示系统_操作手册_V2.0.pdf'
    },
    @{
        Raw = Join-Path $build 'manual-en-clean.docx'
        Docx = Join-Path $docs 'Smart-Screen_Operator-Manual_V2.0_en.docx'
        Pdf = Join-Path $docs 'Smart-Screen_Operator-Manual_V2.0_en.pdf'
    }
)

foreach ($job in $jobs) {
    Write-Output ('OPEN ' + $job.Raw)
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    try {
        $doc = $word.Documents.Open($job.Raw)
        $doc.Fields.Update() | Out-Null
        foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
        foreach ($section in $doc.Sections) {
            foreach ($header in $section.Headers) {
                try { $header.Range.Fields.Update() | Out-Null } catch {}
            }
            foreach ($footer in $section.Footers) {
                try { $footer.Range.Fields.Update() | Out-Null } catch {}
            }
        }
        $doc.Repaginate()
        Write-Output ('PAGES ' + $doc.ComputeStatistics(2))
        $doc.SaveAs([ref]$job.Docx, [ref]16)
        $doc.ExportAsFixedFormat($job.Pdf, 17)
        Write-Output ('PDF ' + $job.Pdf + ' ' + (Get-Item $job.Pdf).Length)
        $doc.Close(0)
    } finally {
        try { $word.Quit() } catch {}
        Start-Sleep -Milliseconds 800
    }
}
