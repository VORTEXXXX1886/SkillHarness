# Easy install & run for Windows (PowerShell)

Write-Host "Installing SkillHarness..."
py -m pip install -e .

Write-Host ""
Write-Host "Done. Try these commands:"
Write-Host "  py -m skillharness.cli list"
Write-Host "  py -m skillharness.cli ui"
Write-Host "  py -m skillharness.cli test-model --base-url http://localhost:11434/v1 --model llama3.2"
