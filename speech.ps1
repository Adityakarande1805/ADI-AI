param([ValidateSet('listen','speak','wake')][string]$Mode)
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
    $engine.SetInputToDefaultAudioDevice()
    if ($Mode -eq 'wake') {
        $phrase = [System.Speech.Recognition.GrammarBuilder]::new()
        $phrase.Culture = $english.Culture
        $phrase.Append('Hey Adi')
        $engine.LoadGrammar([System.Speech.Recognition.Grammar]::new($phrase))
        $clock = [Diagnostics.Stopwatch]::StartNew()
        do {
            $remaining = 60 - $clock.Elapsed.TotalSeconds
            if ($remaining -le 0) { return }
            $heard = $engine.Recognize([TimeSpan]::FromSeconds($remaining))
        } until ($heard -and $heard.Confidence -ge 0.65)
        $engine.UnloadAllGrammars()
    }
    $engine.LoadGrammar([System.Speech.Recognition.DictationGrammar]::new())
    if ($Mode -eq 'wake') { [System.Media.SystemSounds]::Asterisk.Play() }
    $result = $engine.Recognize([TimeSpan]::FromSeconds(6))
    if ($result) { [Console]::WriteLine($result.Text) }
} finally { $engine.Dispose() }
