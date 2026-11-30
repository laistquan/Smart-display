# Finalise the manual: populate the TOC, apply its typography, export DOCX + PDF.
# Run from the repository root with:
#   Invoke-Expression (Get-Content -Raw 'docs/src/finalize.ps1')
$ErrorActionPreference = 'Stop'

$root = 'C:\cours\A4\ville int\smart-screen'
$In = Join-Path $root 'docs\build\manual-raw.docx'
$OutDocx = Join-Path $root 'docs\build\manual-final.docx'
$OutPdf = Join-Path $root 'docs\build\manual-final.pdf'

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.Open($In, $false, $false)

    # 1) materialise the TOC field
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }

    # 2) typography for Word's built-in TOC styles (Chinese UI names)
    $specs = @(
        @{N = '目录 1'; S = [single]10.5; B = -1; SB = 3; SA = 0; RULE = 4; LINE = [single]13.5; LI = [single]0; C = 0x3C2216 },
        @{N = '目录 2'; S = [single]9.5; B = 0; SB = 0; SA = 0; RULE = 4; LINE = [single]11.5; LI = [single]21.3; C = 0x6B5044 }
    )
    foreach ($sp in $specs) {
        try {
            $st = $doc.Styles.Item($sp.N)
            $st.Font.Size = $sp.S
            $st.Font.Bold = $sp.B
            $st.Font.Name = '微软雅黑'
            $st.Font.NameFarEast = '微软雅黑'
            $st.Font.Color = $sp.C
            $st.ParagraphFormat.SpaceBefore = $sp.SB
            $st.ParagraphFormat.SpaceAfter = $sp.SA
            $st.ParagraphFormat.LineSpacingRule = $sp.RULE
            $st.ParagraphFormat.LineSpacing = $sp.LINE
            $st.ParagraphFormat.LeftIndent = $sp.LI
            $st.ParagraphFormat.RightIndent = 0
            Write-Output ("style-set:" + $sp.N)
        } catch {
            Write-Output ("style-fail:" + $sp.N + " | " + $_.Exception.Message)
        }
    }

    # 3) rebuild with new styles, then remove Word's direct 5pt spacing
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    foreach ($toc in $doc.TablesOfContents) {
        foreach ($p in $toc.Range.Paragraphs) {
            $p.Range.ParagraphFormat.SpaceAfter = 0
            if ($p.Style.NameLocal -eq '目录 1') {
                $p.Range.ParagraphFormat.SpaceBefore = 3
            }
        }
    }
    foreach ($sec in $doc.Sections) {
        foreach ($hf in $sec.Headers) { try { $hf.Range.Fields.Update() | Out-Null } catch {} }
        foreach ($hf in $sec.Footers) { try { $hf.Range.Fields.Update() | Out-Null } catch {} }
    }

    $doc.Repaginate()
    Write-Output ("PAGES=" + $doc.ComputeStatistics(2))

    $doc.SaveAs($OutDocx, 16)
    $doc.ExportAsFixedFormat($OutPdf, 17)
    Write-Output ("PDF_BYTES=" + (Get-Item $OutPdf).Length)
    $doc.Close(0)
} finally {
    try { $word.Quit() } catch {}
}
