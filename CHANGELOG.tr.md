# OSCam Patch-Manager 2.3.6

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

- ZIP, `oscam_patch_manager_new-master/` kök dizinini korur. GitHub güncelleme denetimi sürüm dosyasından `2.3.6` değerini okur.
- Masaüstü güncelleyicisi mevcut Speedy dizinlerini ve ayarlarını korur. Yeni düğme PYZ dosyasını `oscam_build_station/release_bootstrap/` dizininden yükler ve SHA256 ile doğrular.
