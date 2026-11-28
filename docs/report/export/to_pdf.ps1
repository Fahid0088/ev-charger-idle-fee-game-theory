# Update the Contents (TOC) and page numbers in docs/report/report.docx with Microsoft Word, save it,
# export report.pdf and print the page counts.
# Run from docs/report:  powershell -ExecutionPolicy Bypass -File export/to_pdf.ps1
$dir = Split-Path -Parent $PSScriptRoot
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open("$dir\report.docx")
    $doc.Repaginate()
    $doc.TablesOfContents.Item(1).Update()
    $doc.Fields.Update() | Out-Null
    $doc.Repaginate()
    $total = $doc.ComputeStatistics(2)
    $toc = $doc.TablesOfContents.Item(1).Range
    $range = $doc.Range($toc.End, $doc.Content.End)
    $range.Find.Execute("References") | Out-Null
    $refPage = $range.Information(1)                   # page number as printed (the body restarts at 1)
    $doc.Save()
    $doc.SaveAs2("$dir\report.pdf", 17)
    $doc.Close($false)
    "Total pages: $total (cover + contents + body + appendices). References start on printed page $refPage, so the main text is $($refPage - 1) pages."
} finally {
    $word.Quit()
}
