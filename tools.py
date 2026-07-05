"""CSV verisi üzerinde çalışan araçlar (tools).

Bu modül, agent.py tarafından Ollama modeline "tool" olarak sunulan
iki fonksiyonu içerir: get_schema ve run_query.
"""

import pandas as pd

CSV_PATH = "data/sample.csv"


def get_schema() -> str:
    """CSV dosyasının kolon isimlerini ve veri tiplerini metin olarak döndürür."""
    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        return f"Hata: CSV okunamadı ({e})"

    satirlar = [f"- {kolon}: {dtype}" for kolon, dtype in df.dtypes.items()]
    return "Kolonlar ve veri tipleri:\n" + "\n".join(satirlar)


def run_query(pandas_expression: str) -> str:
    """Verilen pandas ifadesini 'df' değişkeni üzerinden çalıştırıp sonucu döndürür.

    Örnek: "df['toplam_tutar'].sum()" veya "df.groupby('kategori')['adet'].sum()"
    """
    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        return f"Hata: CSV okunamadı ({e})"

    try:
        # Sadece df ve pd erişilebilir; builtins kısıtlanarak güvenlik artırılır.
        sonuc = eval(
            pandas_expression,
            {"__builtins__": {}},
            {"df": df, "pd": pd},
        )
        return str(sonuc)
    except Exception as e:
        return f"Hata: İfade çalıştırılamadı -> {e}"
