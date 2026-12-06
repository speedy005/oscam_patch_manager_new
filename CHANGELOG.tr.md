# OSCam Patch-Manager 2.3.7

## OSCam r12033 – Kaynak kodu entegrasyonu ve GitHub'a yükleme

- Otomatik üç yönlü birleştirme, ana kaynak kodundaki değişiklikleri ve EMU özelleştirmelerini korur. Doğrulanmış referanslar, test edilen bağımsız Git geçmişleri durumunu destekler; birleştirme çakışmaları entegrasyonu güvenli biçimde durdurur.
- Yama uygulama ve yükleme işlemleri kaynak ağacını ve temel commit'i doğrular. GitHub yüklemeleri OSCam geçmişini, README dosyasını, banner'ı ve iş akışlarını korur; aynı ağaçlarda gereksiz yüklemeler önlenir veya eksik geçmiş bağlantısı tamamlanır.
- Git satır sonları, WebIF TLS el sıkışması ve istek işleme sınırlı bekleme süreleriyle düzeltildi. EMU istek sınırı: 204800 bayt.
- Windows GUI, standart ve CacheEX-AIO derlemeleri, beş yükleme güvenlik testi ve bağımsız doğrulamalı üretim yüklemesi başarıyla test edildi. Revizyon `2.26.12-12033-802`; yama boyutu yaklaşık 456 KB'den 364,76 KB'ye düşürüldü.

## Güncelleme penceresi

- Kaydırılabilir pencere, sürüm notlarını GitHub'dan seçili program dilinde yükler. Çeviri yoksa İngilizce notları gösterir. Sürüm notları olmadan da güncelleme yapılabilir.

## Yama oluşturma, içe aktarma ve uygulama

- OSCam kaynak yamaları, 160000 modundaki Gitlink bloklarını dosya yolundan bağımsız olarak işler. `wiki` ve diğer mevcut alt modüllerin revizyonları korunur.
- Kaynak kodu, dosya modu ve ikili dosya değişiklikleri korunur. Yalnızca Gitlink içeren yamalar ve algılanan dosya türü değişiklikleri reddedilir.
- Yama uygulanmış depoya geçiş başarısız olursa önceki çalışma kopyası geri yüklenir.

## SpeedyNitro 0.1.3

- Windows düğmesi 0.1.1 ve 0.1.2 sürümlerinden imzalı güncellemeleri destekler. İlerlemeyi ve hataları gösterir, HTTP denetimi başarılı olduğunda tarayıcıyı açar.
- Hedef doğrulaması imzayı, commit'i, arşivi, manifesti ve başlatma sürecini birbirine bağlar. Güncelleme programı ve verileri yedekler, kurtarmayı ve geri almayı destekler.
- İmzalı 0.1.3 sürümü panelin kaynak yollarını, gezinmeyi ve dil değiştirmeyi düzeltir. SHA256 ile doğrulanan Vu+ ARM araç zincirleri OpenSSL ve libatomic bağımlılıklarını otomatik olarak alır.

## Güncelleme uyumluluğu

- ZIP, `oscam_patch_manager_new-master/` kök dizinini korur. GitHub güncelleme denetimi sürüm dosyasından `2.3.7` değerini okur.
- Masaüstü güncelleyicisi mevcut Speedy dizinlerini ve ayarlarını korur. Yeni düğme PYZ dosyasını `oscam_build_station/release_bootstrap/` dizininden yükler ve SHA256 ile doğrular.
