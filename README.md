# csv-analyst-agent

CSV verisiyle doğal dilde konuşabildiğiniz, tamamen yerel çalışan ve ücretsiz bir
analiz agent'ı. Herhangi bir API key veya internet bağlantısı gerektirmez; tüm
işlem bilgisayarınızda, Ollama üzerinden çalışan `llama3.1` modeliyle yapılır.

## Ön koşullar

- [Ollama](https://ollama.com) kurulu olmalı.
- `llama3.1` modeli indirilmiş olmalı:

  ```
  ollama pull llama3.1
  ```

## Kurulum

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

## Çalıştırma

Ollama'nın arka planda çalışıyor olması gerekir (uygulama açıkken otomatik çalışır,
değilse `ollama serve` ile başlatabilirsiniz). Ardından:

```bash
python agent.py
```

Terminalde açılan sohbette CSV verisiyle ilgili sorular sorabilirsiniz. Çıkmak
için `exit` yazmanız yeterli.

## Mimari

1. Kullanıcı terminale bir soru yazar.
2. Soru, mesaj geçmişiyle birlikte `ollama.chat()` üzerinden `llama3.1` modeline
   gönderilir.
3. Model, soruyu yanıtlamak için gerekiyorsa `get_schema` (kolon isimleri/tipleri)
   veya `run_query` (pandas ifadesi çalıştırma) tool'larını çağırır.
4. İlgili Python fonksiyonu çalıştırılır, sonucu `tool` rolüyle mesaj geçmişine
   eklenir ve model tekrar çağrılır.
5. Model tool çağırmayı bırakıp düz metin cevap verdiğinde, bu cevap kullanıcıya
   ekranda gösterilir.

Veri kaynağı: `data/sample.csv` (örnek satış verisi).
