param([ValidateSet('listen','speak')][string]$Mode)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Speech
if ($Mode -eq 'speak') {
    $speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
    try { $speaker.Speak($env:ADI_REPLY) } finally { $speaker.Dispose() }
    exit 0
}
$english = [System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() |
    Where-Object { $_.Culture.TwoLetterISOLanguageName -eq 'en' } | Select-Object -First 1
if (!$english) { throw 'English speech recognition is unavailable.' }
$engine = [System.Speech.Recognition.SpeechRecognitionEngine]::new($english)
try {
    $engine.LoadGrammar([System.Speech.Recognition.DictationGrammar]::new())
    $engine.SetInputToDefaultAudioDevice()
    $result = $engine.Recognize([TimeSpan]::FromSeconds(6))
    if ($result) { [Console]::WriteLine($result.Text) }
} finally { $engine.Dispose() }
