# Görev Takip

Görevleri son tarih ve önceliğe göre listeleyen bir PyQt5 masaüstü uygulaması. Görev ekleme, düzenleme, durum değiştirme ve tamamlanan görevleri görüntüleme işlemleri sunar. Veriler yerel SQLite dosyasında saklanır.

## Kurulum ve çalıştırma

Python 3 ve grafik masaüstü gerekir. Depo kökünden çalıştırın.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python gorev-takip/main.py
```

Windows’ta `.venv/bin/python` yerine `.venv\Scripts\python.exe` kullanın.

## Yerel veri

[`gorev-takip/main.py`](gorev-takip/main.py), komutu çalıştırdığınız dizinde `tasks.db` dosyasını açar veya oluşturur. Yukarıdaki komut depo kökünde yeni bir yerel dosya kullanır. Demo hesabı için tek kullanımlık bir parola seçin ve veritabanını paylaşmayın. Depodaki mevcut veritabanı ile yerel çalışma dosyanız farklı konumlardadır.
