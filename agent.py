"""CSV Analiz Agent'ı - Ollama (yerel LLM) ile doğal dilde CSV analizi.

Kullanıcı sorusu -> modele gönderilir -> model gerekirse get_schema/run_query
tool'larını çağırır -> sonuç modele geri verilir -> model final cevabı üretir.

Çalıştırmak için: python agent.py
(Ollama'nın arka planda çalışıyor ve llama3.1 modelinin indirilmiş olması gerekir.)
"""

import ollama

from tools import get_schema, run_query

MODEL = "llama3.1"

# Model, hangi Python fonksiyonunu ne zaman çağıracağını bu isimden bulur.
MEVCUT_ARACLAR = {
    "get_schema": get_schema,
    "run_query": run_query,
}

# Ollama'nın beklediği JSON schema formatında tool tanımları.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_schema",
            "description": "CSV dosyasındaki kolon isimlerini ve veri tiplerini döndürür. "
            "Veri hakkında soru sormadan önce yapıyı öğrenmek için kullanılır.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_query",
            "description": "Verilen pandas ifadesini CSV verisi (df) üzerinde çalıştırıp "
            "sonucu döndürür. Örnek: \"df['toplam_tutar'].sum()\" veya "
            "\"df.groupby('kategori')['adet'].sum()\".",
            "parameters": {
                "type": "object",
                "properties": {
                    "pandas_expression": {
                        "type": "string",
                        "description": "Çalıştırılacak pandas ifadesi (df değişkeni üzerinden).",
                    },
                },
                "required": ["pandas_expression"],
            },
        },
    },
]

SISTEM_MESAJI = {
    "role": "system",
    "content": (
        "Sen bir CSV veri analiz asistanısın. Kullanıcının sorularını yanıtlamak için "
        "gerektiğinde get_schema ve run_query araçlarını kullan. Önce veri yapısını "
        "bilmiyorsan get_schema ile öğren, sonra run_query ile hesaplama yap. "
        "Sonuçları Türkçe ve anlaşılır şekilde özetle."
    ),
}


def tool_cagrisini_calistir(tool_call) -> str:
    """Modelin istediği tool'u ismine göre bulup çalıştırır ve sonucu string olarak döndürür."""
    fonksiyon_adi = tool_call["function"]["name"]
    argumanlar = tool_call["function"].get("arguments", {}) or {}

    fonksiyon = MEVCUT_ARACLAR.get(fonksiyon_adi)
    if fonksiyon is None:
        return f"Hata: Bilinmeyen araç '{fonksiyon_adi}'"

    try:
        return fonksiyon(**argumanlar)
    except Exception as e:
        return f"Hata: Araç çalıştırılırken sorun oluştu -> {e}"


def main():
    print("CSV Analiz Agent'ı (Ollama - llama3.1). Çıkmak için 'exit' yazın.\n")

    mesaj_gecmisi = [SISTEM_MESAJI]

    while True:
        kullanici_girdisi = input("Sen: ").strip()
        if kullanici_girdisi.lower() == "exit":
            print("Görüşmek üzere!")
            break
        if not kullanici_girdisi:
            continue

        mesaj_gecmisi.append({"role": "user", "content": kullanici_girdisi})

        # Model tool çağırmayı bırakıp düz metin cevap verene kadar döngü devam eder.
        while True:
            yanit = ollama.chat(
                model=MODEL,
                messages=mesaj_gecmisi,
                tools=TOOLS,
            )

            mesaj = yanit["message"]
            tool_calls = mesaj.get("tool_calls")

            if not tool_calls:
                # Model düz metin cevap verdi; geçmişe ekle ve ekrana yazdır.
                mesaj_gecmisi.append(mesaj)
                print(f"\nAgent: {mesaj['content']}\n")
                break

            # Modelin yaptığı tool çağrısı isteğini geçmişe ekle.
            mesaj_gecmisi.append(mesaj)

            # Her bir tool çağrısını çalıştırıp sonucu "tool" rolüyle geçmişe ekle.
            for tool_call in tool_calls:
                sonuc = tool_cagrisini_calistir(tool_call)
                mesaj_gecmisi.append({"role": "tool", "content": sonuc})

            # Tool sonuçlarıyla birlikte modeli tekrar çağırmak için döngü devam eder.


if __name__ == "__main__":
    main()
