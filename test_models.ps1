
$models = @("qwen3.5:4b", "qwen3.5:9b")

$questions = @(
    "İstanbul hangi yılda fethedildi?",
    "Python nedir? Ne işe yarar?",
    "800 TL olan bir ürüne yüzde 25 indirim yapılırsa fiyatı kaç TL olur?",
    "Bütün kuşlar uçar mı? Açıkla.",
    "Ay neden Dünya'nın etrafında dolanır?",
    "Günde 2 saat çalışan bir öğrenci 7 günde kaç saat çalışır?"
)

foreach ($model in $models) {
    Write-Host "`n===== MODEL: $model =====" -ForegroundColor Cyan

    foreach ($question in $questions) {
        Write-Host "`nSORU: $question" -ForegroundColor Green

        $body = @{
            model = $model
            messages = @(
                @{ role = "user"; content = $question }
            )
            stream = $false
            think = $false
            keep_alive = "30m"
            options = @{
                num_predict = 180
                num_ctx = 4096
                temperature = 0.2
            }
        } | ConvertTo-Json -Depth 8

        $timer = [System.Diagnostics.Stopwatch]::StartNew()

        try {
            $result = Invoke-RestMethod `
                -Uri "http://localhost:11434/api/chat" `
                -Method Post `
                -Body $body `
                -ContentType "application/json" `
                -TimeoutSec 300

            $timer.Stop()

            Write-Host "CEVAP: $($result.message.content)"
            Write-Host "SURE: $([math]::Round($timer.Elapsed.TotalSeconds, 2)) saniye" -ForegroundColor Magenta
        }
        catch {
            $timer.Stop()
            Write-Host "HATA: $_" -ForegroundColor Red
        }
    }
}
