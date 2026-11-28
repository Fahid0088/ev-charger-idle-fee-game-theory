# Export docs/proposal/proposal.docx to proposal.pdf with Microsoft Word and print its page count (must be 1).
# Run from docs/proposal:  powershell -ExecutionPolicy Bypass -File export/to_pdf.ps1
$dir = Split-Path -Parent $PSScriptRoot
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open("$dir\proposal.docx", $false, $true)
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    $doc.SaveAs2("$dir\proposal.pdf", 17)
    $doc.Close($false)
    "Proposal pages: $pages"
} finally {
    $word.Quit()
}
