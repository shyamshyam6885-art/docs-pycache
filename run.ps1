param(
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]
    $Args
)

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

if ($Args.Count -eq 0) {
    python -m src
} else {
    python -m src @Args
}
