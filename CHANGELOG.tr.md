# OSCam Patch-Manager 3.4.5

- Ana menü düğmeleri her ölçek düzeyinde tek satırlı etiketler, eşit yükseklik ve aynı yazı boyutunu kullanır. Müzik yalnızca etkinleştirildiğinde otomatik başlar. Eski oturumlar kapanırken tercihi artık değiştirmez. Bildirim için Kurtaran’a teşekkürler.
- GitHub genel modu OSCam revizyonunu ve yayımlanmış EMU 802 ve 803 yamalarını ayrı gösterir. Başarısız iş akışları ile bekleyen güvenlik onaylarını ayırt eder.
- Kurtaran’ın önerisiyle oynatıcı parçayı, konumu, ses düzeyini ve açık veya kapalı durumunu kaydeder. Açıksa yeniden başlatma veya güncelleme sonrasında kayıtlı konumdan devam eder. Programın ses efektleri müzikten bağımsız olarak kapatılabilir.
- Çevrimiçi yama listesine MOHAMED19OS/oscam-emu-patch harici kaynağı eklendi. Kaynak, revizyon, EMU ve SHA-256 gösterilir. Yalnızca elle kaydedilir, otomatik uygulanmaz ve speedy005 onayı taşımaz.

---

# OSCam Patch-Manager 3.4.4

- Derleyici araçlarını tek tek seçin ve doğrulanan dosyaları yeniden kullanın. İşlem renkleri düğme yüksekliğini değiştirmez. speedy OSCam Git geride kaldığında durum turuncu yanıp söner ve iki revizyonu gösterir. Eşitleme tamamlandığında soruyla birlikte yeşil yanıp söner. Streamboard ve GitHub ayrı gösterilir. Önerisi için Kurtaran’a teşekkürler.
- GitHub Control Center özel revizyon denetimlerini ve onaylı iş akışlarını birleştirir. Konsol adımları, bağlantıları ve mevcut günlükleri gösterir. Ayrı yama otomasyonu düğmesi kaldırıldı.

---

# OSCam Patch-Manager 3.4.3

- OSCam yapılandırmasını ve okuyucuları satır numaralarıyla denetleyin. CAM tanısı salt okunurdur. Multi-Box Sync her alıcı ve etkin yuva için onay ister. Auto-Diff yeni bir yama kaydetmeden önce Git değişikliklerini gösterir. 1.8 sürümündeki fikirler için Del Piero’ya teşekkürler.

---

# OSCam Patch-Manager 3.4.2

- Ana menü düğmeleri yama oluşturma düğmesiyle aynı yüksekliktedir. Yazılar, simgeler ve aralıklar %50 ile %200 arasında ölçeklenir. Konsol başlığı biraz yukarı taşındı.

---

# OSCam Patch-Manager 3.4.1

- İptal düğmesi açılış ekranını kapatır, sesi hemen durdurur ve güncelleme sonrasında da ana pencereyi yalnızca bir kez açar.
- Yama ve araç düğmeleri satırı doldurur. Aralıklar ve yükseklikler ölçeğe, simgelere ve çevrilmiş etiketlere göre ayarlanır.

---

# OSCam Patch-Manager 3.4.0

- CAM, başlatma betiği ve şifreli ayarlar her alıcı ve doğrulanmış yuva için program klasörüne kaydedilir. Değişimden sonra hizmet önceki durumuna döner. Kurtarma sonucu belirsizse günlük saklanır.
- S3, S4 ve NCam, EMU 802 ve 803 için oscam-emu.patch dosyasını kullanır. Önceki yama tarihli bir .bak dosyasında saklanır.
- Açılış sesi iptal edildiğinde ve normal bitişte durur.

---

# OSCam Patch-Manager 3.3.9

- 3.3.8 sürümünden geçişte doğrulanmış 3.3.9 güncelleyicisini ayrı çalıştırın. Eski düğme kurulum yedeklerinde hata verebilir ve backup.zip dosyasının üzerine yazabilir.
- Delpiero katkısıyla: alıcı, multiboot ve CAM özeti, anonim tanılama, yedek geçmişi, disk alanı ve yerel WebIF CSS tasarımcısı.
- Müzik kapatıldığında çalma hemen durur. Oynatıcı ve ana pencere aynı parça seçimini gösterir.
- Güncelleme, yükleyicinin yedeklerini ve önceki ZIP yedeğini korur.

---

# OSCam Patch-Manager 3.3.8

- Yeniden başlatma sırasında başlatma bağımsız değişkenleri korunur. Profil değiştirildiğinde sekme ve bağlantı noktası geri yüklenir. Anahtarlık kilitliyken eski kimlik bilgileri aranmaz. CAM geri yükleme işlemi, yedeklemeden önce ve sonra hizmet durumunu denetler.
- Pencere konumu DPI değişikliklerine uyum sağlar. CFG karşılaştırması ek dosya başlıklarını tanır. Yükleme onayında hedef ve commit doğrulanır.
- OSCam ve yama sürümleri EMU 802 ve 803 için ayrı gösterilir. Sürümler farklıysa yayımlanan yamanın doğrulanmış tabanını onaylayabilirsiniz.

---

# OSCam Patch-Manager 3.3.7

- Açılış ekranındaki İptal düğmesi, ana pencereyi açmadan başlatmayı durdurur.
- CAM dağıtımına dosya karşılaştırma, yedekleme ve geri yükleme eklendi. Git Sync, doğrulanan yansı sürümünü ve EMU iş akışlarının durumunu gösterir. Ses çalma ve güncelleme pencereleri düzenlendi.
- CAM dağıtım prototipi ve numaralı adımlar, yerel çalışma alanı ve tümleşik başlangıç betiği düzenleyicisi fikirleri için Delpiero’ya teşekkürler.

# OSCam Patch-Manager 3.3.6

- Güncelleme pencereleri daha küçük açılır ve başlık vurgulanır.
- Derleyici pencere boyutunu hatırlar. Kurulum veya derleme öncesi onayla çalışma klasörü oluşturabilir. Boş alanda ev klasöründeki OSCam-Builder önerilir.
- CAM penceresi beklenen ve alınan SSH parmak izlerini kaydırılabilir durum alanında gösterir. Uyuşmazlık bağlantıyı engeller.
- Başlangıçtan sonra ses çıkışı yeniden denetlenir. Pencere kapanırken ve güncelleme sonrası yeniden başlatılırken çıkış sesi için süre tanınır.
- Kurtaran’ın önerisiyle çoklu mimari derleyicisi artık özel derleme araçlarının en üstünde.
- Alıcı Merkezi her multiboot imajı için ayrı WebIf ve CAM ayarları, bağlantı noktaları, hizmetler ve yollar sunar. SSH ve SFTP için her imaj ve bağlantı noktasının SHA256 parmak izini alıcıda doğrulayın. Girişleri sistem anahtarlığında kaydedebilir, yükleyebilir veya silebilirsiniz. FTP şifresizdir.
- Etkin imajı elle seçin. İmaj sunucu anahtarları ve kayıtlı girişler için sistem anahtarlığının kilidi açık olmalıdır. Linux, Secret Service hizmetini destekler. Bağlantı değiştiğinde parola alanları temizlenir.
- Temel profilde değişen SSH ve SFTP parmak izleri iletişim kutusunda karşılaştırılır. Otomatik kabul yapılmaz.
- EMU 802/803 yükleme düğmesi gizlendi. Dahili işlevler ve arayüzler korunuyor.
- CAM araması systemd, init.d ve çalışan OSCam ile NCam süreçlerini dinamik yollarda da algılar. Özel betik klasörleri ve elle seçim korunur. SFTP taraması zaman aşımlarını yönetir. Durum denetimi gerçek program yolunu okur.
- CAM penceresi küçültüldü. Windows’ta 3.3.5 sürümünden 3.3.6 sürümüne geçişte otomatik yeniden başlatmanın ardından tıklama sesleri ve ses efektleri, çıkışta ise kapanış sesi duyuldu.
- Tanınan yerel hizmetlerde CAM yönetimi süreçleri ve PID dosyalarını denetler, killall için uyarır ve yeniden başlatmayı doğrular. Aynı adlı diğer süreçler etkilenebilir. Dizin sahibi farklıysa bir kez veya profil ve hizmet için geri alınabilir onay verilebilir. Sahip denetimden sonra programı değiştirebilir.
- CAM yönetimi bulunan programları ve işlem durumlarını gösterir. Betik, program ve yapılandırma yolları SFTP üzerinden seçilip her imaj için kaydedilebilir. Belirsiz yapılandırmalarda seçim gerekir. Güvenli olmayan betikler çalıştırılmaz.
- Çıkışta ve güncelleme sonrası yeniden başlatmada oynatıcı konumu kaydeder, müzik dosyasını ve ses çıkışını serbest bırakır. Ses düzeyi korunur.
- Kurtaran’ın geri bildirimi üzerine çoklu mimari derleyicisi yinelenen CFG/EMU yamaları ve çelişen statik kitaplık seçenekleri için uyarı veriyor. Otomatik değişiklik yapmıyor. Windows’ta yalnızca erişim zamanının değişmesi artık eski yama yedeklerinin temizlenmesini engellemiyor.

---

# OSCam Patch-Manager 3.3.5

- Güncelleme pencerelerinde sürümler, ilerleme ve kurulum günlüğü daha net gösteriliyor.
- Sistem Merkezi ve Alıcı Merkezi için yeni simgeler, uyarlanabilir pencereler ve sekiz dilde adlar.
- Derleyici sütunları pencereye uyum sağlar. Kılavuzu yardım düğmesi veya F1 ile açın.
- Güncelleme sonrası kısa gecikmeler için tıklamalar ve diğer efektler başlangıçta ve aygıt değiştiğinde ses çıkışını yeniden denetler.
- Açılış ekranı otomatik Impact seçimi için yedek olarak chord.wav kullanır.

---

# OSCam Patch-Manager 3.3.4

- Pencere boyutlarıyla ilgili geri bildirimi için Kurtaran’a teşekkürler. Güncelleme onayı ve kurulum günlüğü açılışta ve monitör değiştiğinde ekrana uyarlanır. Boyutları elle değiştirilebilir.
- Sistem Araçları → Custom Build Tools altında bağımsız olarak geliştirilen çok mimarili derleyiciye erişebilirsiniz. İlham verdiği için Delpiero’ya teşekkürler. Adı katkıda bulunanlar bölümüne eklendi.
- Derleyici çalışma, kaynak ve araç zinciri klasörlerini hatırlar, derleyicileri denetler ve seçilen kaynaklardaki OSCam ile EMU sürümlerini algılar. EMU deposu kısayolu korunur. Yamalar otomatik uygulanmaz.
- ARM, Mipsel ve SH4 için statik ve dinamik derlemeler tek tek veya altısı birlikte yapılabilir. GigaBlue için ayrı bir dinamik profil bulunur. Linux ve WSL kullanan Windows sistemlerinde canlı günlük, ilerleme, iptal, ikili dosya denetimi ve ZIP dışa aktarımı desteklenir.
- SDK paketleri onaydan sonra ayrı indirilir ve SHA-256 ile doğrulanır. Eski OpenSSL sürümleri için uyarı gösterilir. Yalnızca güvenilir kaynak ve araçlar kullanın.
- Arayüz sekiz dili ve 85 temayı destekler. Derleyici düğmeleri, araç ipuçları ve mesajları çevrildi. Harici araçların özgün çıktıları korunur.
- Oturum için onaylanan sunucu anahtarı kayıtlı anahtarla çelişirse SSH ve SFTP oturum açmadan önce durur.

---

# OSCam Patch-Manager 3.3.3

Derleme araçlarında çalışma dizini, dosya kopyalama ve canlı günlükle onaylı betik çalıştırma. Üç CAM sekmesi, büyük düzenleyici ve bağlantı tanılama. SSH parmak izini oturum için onaylamadan önce doğrulayın. Kurulum iletileri güncelleme penceresinde. Tema veya dil değiştirilirken yama düğmelerinin üst üste gelmesi düzeltildi.

---

# OSCam Patch-Manager 3.3.2

Boyutlandırılabilir sistem araçları ve daha büyük düzenleyici. CAM yönetiminde etkin tema ve FTP, FTPS, SFTP, SSH oturum testleri. Program dizinindeki Auto-Backup klasörüne alt klasörler olmadan zaman damgalı yedekleme ve klasörü açma. Konsoldaki HTML görünümü düzeltildi. Anahtar doğrulamalı ayrı SSH testi. systemd hizmetleri ve init.d betikleri algılanır. Seçim veya özel yol profile kaydedilir ve işlem durumu doğrulanır. Mevcut dosyaları seçin. Kapatırken kaydedin, değişiklikleri silin veya iptal edin. CAM yeniden başlatılmadan otomatik yedekleme ve yazma denetimi. Sistem araçları → Emu yama klasörünü aç (portable/output/). Eklenti entegrasyonu ve klasör yükleme izinlerine ilişkin iletiler güncellendi.

---

# OSCam Patch-Manager 3.3.1

Alıcı profilleri, şifreli yedekleme ve geri yükleme ile FTP/FTPS/SFTP düzenleyicisi. SSH ile tek CAM hizmeti denetimi (systemd veya init.d). Sistem araçlarında Style Mix, Auto Backup ve karantinalı System Cleaner.

---

# OSCam Patch-Manager 3.3.0

Ayrı EMU dosyaları, hedef denetimi ve değiştirmeden önce yedekleme. oscam-emu-802.patch / oscam-emu-803.patch

EMU 803 · https://github.com/speedy005/oscam-emu-803.git

3.3.0 sürümü, 3.2.10 geliştirme sürümündeki özellikleri içerir. Güncelleme düğmesi ve arayüz ölçekleme metinleri düzeltildi. Güncelleme paketi 3.2.9 sürümü içindir.

---

# OSCam Patch-Manager 3.2.10

Yamayı yenile, EMU 802 ve 803 için dört yerel yöntem sunar. Klasik 803 seçeneği, 802 ön ayarı etkinken doğru depoyu seçer. Sabitlenmiş revizyonlar ve özel dallar başka kaynağa aktarılmaz. Sürüm denetimi etkin kalır.

---

# OSCam Patch-Manager 3.2.9

EMU 802 ve 803 için sürüm denetimli klasik oluşturma ve GitHub karşılaştırması. Daha büyük pencerede ilerleme çubuğu, yüzde ve canlı günlük. Başarılı kurulumdan sonra isteğe bağlı yeniden başlatma.

Yeni düğmeler, ilerleme iletileri, sürüm hataları ve kurulum günlüğü sekiz dilde sunulur.

Güncelleme çubuğu temayla uyumlu, kontrastlı bir renk kullanır. Başlangıçtaki güncelleme hatasının nedeni yalnızca bir kez gösterilir.

---

# OSCam Patch-Manager 3.2.8

Günlük ve canlı durum ayrı ayrı kopyalanır. Durum kontrolü veya sekme değişikliği sayaçları etkilemez. Ham metin kopyalanamaz veya kesilemez. Pencere boyutu ve konumu kaydedilir. Windows profil yedekleri D: sürücüsündeki Receiver-Sicherungen klasörüne kaydedilir.

---

# OSCam Patch-Manager 3.2.7

Alıcı araçları, Yama seçimi düğmesinin önündedir. OSCam sayaçları adlar, adresler ve kanallar olmadan alınır ve kopyalanır. HTTPS, Digest ve sunucu isterse Basic yöntemini destekler. TLS, HTTP 401 ve HTTP 403 ayrı gösterilir. Profil kaydedilince oturum bilgileri bellekte kalır. Yerel HTTP girişi ve 30 saniyede bir sorgulama için seçili alıcıya açık onay gerekir. HTTPS önerilir.

Canlı kontrol, OSCam durum XML verisini işler ve sondaki CDATA günlüğünü atar. Tanılama satırında API yolu, HTTP kodu, içerik türü ve işlem aşaması görünür. XML-OK durumun okunduğunu doğrular. Yalnızca anonim sayaçlar kopyalanır. Digest kullanılsa bile HTTP şifresizdir. Yalnızca güvenilir yerel ağda kullanın.

# OSCam Patch-Manager 3.2.6

Fikirleri ve kendi mod sürümünde sunduğu yeni özellikler için Delpiero’ya çok teşekkürler!

- Alıcı profillerini yönetin, WebIf’i tarayıcıda açın ve istemci ve okuyucu sayılarını anlık olarak kontrol edin. İsterseniz oturum açma bilgilerini sistemin kimlik bilgisi kasasına kaydedebilirsiniz.
- Günlük önizlemesi yalnızca olay türlerini ve sayılarını gösterir. Değişikliklerden önce profiller yedeklenir. Temizleme aracı eski geçici dosyaları karantinaya alır.
- Yerel bir oscam.conf dosyası oluşturun ve derleme klasörünü doğrudan açın.
- Haftanın gününü görün, Style Mix’i, Delpiero’nun dört temasını ve Speedy005 Neon Green’i deneyin. Kendi banner görselinizi önizleyip kaydedebilir veya özgün görsele dönebilirsiniz.


---

# OSCam Patch-Manager 3.2.5

- Doğrulamadan sonra yalnızca en son otomatik yama yedeği saklanır. Program eski otomatik yedekleri silmeden önce SHA-256 değerini doğrular ve yeni yamayı tekrar okur. InfoScreen yolları, temizleme sonuçlarını ve ZIP kontrollerini gösterir.

# OSCam Patch-Manager 3.2.4

- Yükleyici bu sürümün kaynak kodu commit’ini ve Git ağacını doğrular. İmzalı ZIP dosyası doğrulanmış kaynakları içerir. Python bağımlılıkları önceden belirlenmiş özet değerleriyle denetlenmeye devam eder.
- Linux’ta özel durum dizininin izinleri düzeltildi. İmzalamadan önce Linux ve Windows üzerinde temiz kurulumlar sınanır.

# OSCam Patch-Manager 3.2.3

- Bilgi ekranı karşılama mesajını, telif hakkını, başlığı, istatistikleri ve ilerlemeyi önceki kayıttan bağımsız olarak ortalar. Sistem bilgileri özgün biçimini korur ve normal günlük satırları sola hizalı kalır.

# OSCam Patch-Manager 3.2.2

- Boyutu değiştirilebilen güncelleme penceresi, yeterli alan varsa 800 × 600 mantıksal piksel boyutunda ortalanmış olarak açılır. Değişiklik listesi ayrı olarak kaydırılır ve işlem düğmeleri görünür kalır.
- Derleme günlüğü geçmişinde, Patch Doctor aracında, müzik çalarda ve başlangıç ayarlarında uzun etiketler ve düğmeler için daha fazla alan ayrıldı.

# OSCam Patch-Manager 3.2.1

- Konsol ilerlemeyi, uyarıları ve iletişim kutularındaki sonuçları gösterir. Denetimler geçmişi korur. Önceki iletileri okumak için yukarı kaydırın, yenilerini izlemek için en alta dönün. Tanınan giriş bilgileri maskelenir. Yazı boyutu arayüz ölçeğine uyar.
- Ana pencere büyütülmüş olarak açılır. Boyutunu değiştirmek için geri yükleyin. F11 tam ekran modunu açıp kapatır.

# OSCam Patch-Manager 3.2.0

- Ana pencere, yama karşılaştırması, müzik çalar ve iletişim kutuları yeniden boyutlandırılabilir. Kaydırma çubukları yüksek DPI değerlerinde denetimlere erişim sağlar. İlk üç pencere boyut ve konumunu hatırlar. F11 ana pencerede tam ekran modunu açıp kapatır.

---

# OSCam Patch-Manager 3.1.9

- Telif hakkı satırı bir [MUSIC] mesajından sonra da ortalanır.
- Ölçek değişikliği artık üç eşzamanlı yanıp sönmeyi kesmez. Başlık gizliyken de revizyon numarası yanıp söner. Güncellik doğrulandığında numara kırmızı, durum metni ise yeşil ve kalın kalır.

---

# OSCam Patch-Manager 3.1.8

- Konsoldaki düz metin, HTML ve biçimlendirilmiş metin arayüzle aynı ölçekte gösterilir. Renkler, kalın yazı ve simgeler korunur.
- “Bugün ne derliyoruz?” başlığı ilerleme çubuğuyla birlikte kayar ve ölçeklendirme ayarlarından gizlenebilir. Başlık gizlense bile revizyon numarası yanıp söner.

---

# OSCam Patch-Manager 3.1.7

- EMU 802/803 için kayıtlı depoyu seçebilir ve hedef dalı görebilirsiniz. GitHub izinleri ve dal koruması istek üzerine denetlenir. Yükleme engeli devam eder.
- Her iki yama yöntemi de sessiz moda uyar ve sesleri yinelemez. İptal ve fark bulunmaması ayrı seslerle bildirilir. Özgün WAV dosyaları değişmedi.
- %50–200 ölçeklendirme, konsoldaki mevcut ve yeni biçimlendirilmiş metinleri, revizyon göstergelerini ve uyarlanabilir iletişim kutularını kapsar. Küçük ekranlarda düğme yazıları daha okunaklı, satır yükseklikleri ve boşluklar daha tutarlıdır.

---

# OSCam Patch-Manager 3.1.6

- Ölçek aralığı artık %50–200. Otomatik ayar kullanılabilir alanı, mantıksal DPI değerini ve satır kaydırmayı dikkate alır. Küçük ekranlarda iletişim kutuları ve düğmeler çevrilmiş metne uyum sağlar. Kayıtlı ölçek korunur.
- Sistem izleyicisi speedy OSCam Emu kaynağından hemen sonra speedy OSCam Emu New kaynağını denetler.
- Ses efektleri sessiz mod ve ses düzeyi ayarlarına uyar. Yama ve güncelleme sonuçları yinelenen sesler olmadan bildirilir. Ses testi altı dilde kullanılabilir.
- Yama işlemleri grafik arayüz olmadan da özgün WAV dosyalarını kullanır. Sessiz mod yedek oynatmayı da engeller. Otomatik denetim ikinci bir başlangıç sesi çalmaz.

---

# OSCam Patch-Manager 3.1.5

- Tek bir başarısız denetim artık tüm ağı çevrimdışı göstermez. Zaman aşımı, Git eksikliği, erişim reddi ve doğrulanmamış sonuçlar ayırt edilir.
- Yazar yoksa “Belirtilmedi” gösterilir ve iki yöntem de başlıkta “unknown” kullanır. Kayıtlı adlar korunur.
- Günlük seçilen yöntemi gösterir. Her iki pencere de varyantları listeler. “Yama durumu” yalnızca son durumu gösterir ve dosya oluşturmaz.
- Klasik yöntem seçili revizyonların tamamını karşılaştırır. GitHub karşılaştırması iki sabit master dalını kullanır ve .github, .gitlab ile emu dizinlerini dışarıda bırakır.

---

# OSCam Patch-Manager 3.1.4

- Üç eşzamanlı yanıp sönmeden sonra doğrulanan revizyon numarası kırmızı, durum mesajı yeşil kalır. Satırın tamamı kalın yazılır.
- Dosya bilgileri kalın yazıyla ve farklı renklerle vurgulanır. Dosya boyutu KiB cinsinden virgülden sonra iki basamakla gösterilir.

---

# OSCam Patch-Manager 3.1.3

- Revizyon denetimi arka planda devam eder. Günlüğe ilk sonuçtan sonra yalnızca durum veya revizyon değişiklikleri kaydedilir.
- Yama oluşturulduğunda veya indirildiğinde ve ZIP dosyası oluşturulduğunda konsol OSCam-Emu revizyonunu, bayt cinsinden tam dosya boyutunu, dosya adını ve tam yolu renkli gösterir.

---

# OSCam Patch-Manager 3.1.2

- Konsol düğmeleri satır genişliğini eşit aralıklarla doldurur. Klasör ve depo düğmeleri eşit genişlikte dört sütunda hizalanır. Düğme genişlikleri çevirilere ve arayüz ölçeğine göre ayarlanır.
- Doğrulanan OSCam revizyonu konsolda ve durum göstergesinde yeşil görünür. “Bugün ne derliyoruz?” ile birlikte üç kez kırmızı yanıp söner ve ardından yeşil kalır. Üç göstergeyi tek bir zamanlayıcı yönetir.
- S3, S3-Speedy, NCam Bonecrew ve S4 için taşınabilir yollar ve kayıtlı hedefler kullanılır. Temizlik yalnızca yama ve ZIP çıktısını kaldırır. Git yerel değişiklikleri denetler. Kopyalama ve arşivleme sırasında seçilen revizyonlar doğrulanır.

---

# OSCam Patch-Manager 3.1.1

- Güncellemeden sonra arayüz önceki işlemin kapanmasını bekler. Tam ekran, kaydedilen ölçek, yazı tipleri ve düğme boyutları elle başlatmadaki sırayla uygulanır.
- Varsayılan çalışma klasörleri, çıktılar ve yama yedekleri program klasöründeki `portable/workspaces`, `portable/output` ve `portable/backups` altında tutulur. Göreli yollar program klasörünü temel alır. Mevcut veriler ve erişim bilgileri yerinde kalır.
- Revizyon ve “Bugün ne derliyoruz?” tek bir zamanlayıcıyla birlikte üç kez yanıp söner. Her kırmızı aşamadan sonra yalnızca güncelliği doğrulanan revizyon yeşile döner. Karşılaştırma yapılamazsa çevrimiçi revizyon turuncu kalır.

---

# OSCam Patch-Manager 3.1.0

- Streamboard ve speedy OSCam Git üzerindeki doğrulanmış commit’ler aynıysa güncel OSCam revizyonu yeşil gösterilir. Yerel durum ayrı belirtilir.
- Streamboard’a erişilemiyorsa speedy OSCam Git üzerinde doğrulanan çevrimiçi revizyon gösterilir ve karşılaştırmanın yapılamadığı belirtilir. Eşitleme uyarısı yalnızca doğrulanmış iki farklı commit için görünür.
- Revizyon ve “Bugün ne derliyoruz?” sorusu altı dilde de birlikte üç kez yanıp söner.
- Her iki yöntem de `oscam-emu.patch` dosyasını uygulamanın veri klasörüne kaydeder. İçeriği farklı bir dosyanın üzerine yazmadan önce aynı klasörde bir yedek oluşturulur ve doğrulanır. Yama başlığı, revizyon bilgileri ve kontroller değişmedi.
- “Yama oluştur” ve “Yamayı yenile” pencerelerindeki düğme adları ve açıklamalar altı dilde güncellendi. Düğme boyutları yazı boyutuna ve metin uzunluğuna göre ayarlanır.

---

# OSCam Patch-Manager 3.0.9

- Açılış ekranının varsayılan asgari gösterim süresi 22 saniyeden 2 saniyeye indirildi. Gerekli tüm başlangıç kontrolleri eksiksiz tamamlanır.
- SpeedyNitro tamamen kaldırıldı.
- Speedy OSCam Build Tool kaldırıldı.
- Temizleme işlemi eski program dosyalarını yalnızca SHA-256 değerleri özgün dosyaların değerleriyle eşleştiğinde siler. Kullanıcı dosyaları, değiştirilmiş dosyalar ve sembolik bağlantılar korunur.
- 201 otomatik testin tamamı başarıyla geçti.

---

# OSCam Patch-Manager 3.0.8

- Çıkış onayı artık hareketli görev çubuğunu başlatmıyor. Kapanış animasyonu yalnızca onay ve arka plan görevlerinin tamamlanmasından sonra başlıyor.
- Daha büyük ölçek kaydırıcısı, sürüklerken yüzde göstergesi ve bırakınca önizleme.

---

# OSCam Patch-Manager 3.0.7

- Yama oluşturma bölümü başlığı ile ilk düğme sırası arasındaki dikey boşluk artırıldı. Düğme düzeni değişmedi.

---

# OSCam Patch-Manager 3.0.6

- Qt ses bildirimleri revision ve click, sistem denetimi tamamlanma mesajının altında 14 pt boyutunda, farklı renklerde ve ortalanmış olarak gösterilir. Ses hataları normal günlükte kalır.
- Çıkış onaylandıktan ve arka plan görevleri tamamlandıktan sonra gökkuşağı çubuğu, ses kapalıyken de soldan sağa dolar.

---

# OSCam Patch-Manager 3.0.5

- Konsol araç çubuğu pencere genişliğine uyarlanır. Kontrol merkezi, yama karşılaştırma, başarılar ve yardım birlikte kalır; yeterli alan olduğunda dokuz düğme tek satırda görünür.

---

# OSCam Patch-Manager 3.0.4

- Program klasörü açılırken ve diğer etkinlik göstergelerinde oluşan Qt hatası düzeltildi (QPainter içe aktarımı).

---

# OSCam Patch-Manager 3.0.3

- Telif hakkı satırı ve sistem denetimi tamamlanma mesajı ortalanır. info, login, start ve success için dört normal Qt ses mesajı gizlenir; sesler ve hata tanıları korunur.

---

# OSCam Patch-Manager 3.0.2

- Yardım, Başarımlar düğmesinden hemen sonra aynı satırdadır. Kontrol merkezinin on modülünde daha büyük yazı, A−/A+, 16 pt varsayılana dönme, modüle özel yazı boyutu kaydı ve kaydırılabilir içerik bulunur.

---

# OSCam Patch-Manager 3.0.1

- OSCam Kontrol Merkezi daha büyük ve ayarlanabilir yazı (16 pt, A−/A+, 12–24 pt), uyarlanabilir kartlar ve pencere boyutu, büyütme durumu ve yazı boyutunu kaydetme özelliği sunar. Başarımlar yama karşılaştırmasının yanında; AI asistanı arayüzden kaldırıldı.
- Sistem ve revizyon kontrolleri arayüz başlatıldıktan hemen sonra başlar. Mevcut beş erişilebilirlik kontrolü paralel yürütülür; geçici mirror bilgisi beş yerine bir saniye sonra gösterilebilir. Eşzamanlı yanıp sönme yine doğrulanmış revizyon ve tamamlanmış sistem kontrolü gerektirir.

---

# OSCam Patch-Manager 3.0.0

- Yardım merkezinde daha büyük metin, yazı boyutu kontrolleri ve pencere boyutu, büyütme durumu ile yazı boyutunun kaydedilmesi.

---

# OSCam Patch-Manager 2.9.9

- Altı dilde 12 konu, tam metin arama ve otomatik dil seçimiyle yeni çevrimdışı yardım merkezi.

---

# OSCam Patch-Manager 2.9.8

- Ortak arayüz ses yöneticisi, Windows ve Linux için alternatif oynatma ve ses testi.

---

# OSCam Patch-Manager 2.9.7

- Ortak ilerleme çubuğu işlem başlatıldığında görünür. Otomatik %15 ve %100 değerleri kaldırıldı; gerçek ilerleme bildirimleri önceliklidir.

---

# OSCam Patch-Manager 2.9.6

- Daha erken kontrol ve paralel geçici GitHub ayna durumu. Tam doğrulama gerekliliği değişmedi.

---

# OSCam Patch-Manager 2.9.5

- Speedy OSCam Build Tool düğmesi kaldırıldı. Diğer işlevler ve korumalar değişmedi.

- Yenileme düğmesi yalnızca durum penceresini açar; yama yenilemez.

---

# OSCam Patch-Manager 2.9.4

- Yol görünümü klasör çakışmalarını bildirir ve mevcut klasörleri ayrı ayrı açar; yapılandırma değişmez.

---

# OSCam Patch-Manager 2.9.3

- Ayrı yerel taban bildirimi artık 26 piksel, kalın ve turuncu gösteriliyor.

---

# OSCam Patch-Manager 2.9.2

- Program klasörüne doğrudan erişim ve yerel commit ile son doğrulanmış çevrimiçi HEAD'in bağımsız karşılaştırması.

---

# OSCam Patch-Manager 2.9.1

- Çevrimiçi doğrulamayı ayıran kompakt yeşil revizyon göstergesi. Üç eşzamanlı yanıp sönme, renkli konsol ve dikey iletişim kutusu düğmeleri.
- Yeni salt okunur yol görünümü: program klasörü ve kullanılan veri yolları ayrı gösterilir.

---

# OSCam Patch-Manager 2.9.0

- Yeni yerel Git tanılaması: klasör durumu ve HEAD son çevrimiçi kontrolden ayrı gösterilir. Depo yoksa açık mesaj. Checkout veya oluşturma yöntemi değişikliği yok.

---

# OSCam Patch-Manager 2.8.9

- Yerel checkout olmadan doğrulanmış çevrimiçi taban için başlangıç animasyonu geri getirildi. Çevrimiçi revizyon mavi, eksik yerel durum görünür; kontroller değişmedi.

---

# OSCam Patch-Manager 2.8.8

- Yöntem seçimi son doğrulanmış çevrimiçi tabanı ve yerel HEAD’i ayrı gösterir, yeniden kontrol sağlar. Otomatik taban seçimi veya değişikliği yok.

---

# OSCam Patch-Manager 2.8.7

- Çevrimiçi taban doğrulanmış ancak yerel checkout yoksa tarafsız bilgi gösterilir. Git kontrolleri değişmez.

---

# OSCam Patch-Manager 2.8.6

- EMU 802/803 düğmesi yerel HEAD, ağaç ve bilinen arşiv etiketlerini salt okunur gösterir. Yükleme yapılmaz.

---

# OSCam Patch-Manager 2.8.5

- GitHub uyumlu yerel karşılaştırma artık oscam-emu.patch dosyasını ortak kullanıcı veri dizinine kaydeder. Yedekleme devam eder.

---

# OSCam Patch-Manager 2.8.4

- GitHub uyumlu yerel karşılaştırma oscam-emu.patch olarak kaydedilir; farklı mevcut dosya önce yedeklenir. Önceki yöntem değişmez.

---

# OSCam Patch-Manager 2.8.3

- Mevcut yama yöntemi veya GitHub uyumlu yerel karşılaştırma seçimi. Doğrulanmış commit ve ağaç bilgileriyle mevcut başlık korunur; yükleme veya workflow başlatma yapılmaz.

---

# OSCam Patch-Manager 2.8.2

- Geliştirici penceresinde upstream durumu, ayrı commit sayaçları, doğru karşılaştırma yönü ve kısa düğmeler. Otomatik senkronizasyon yok.

---

# OSCam Patch-Manager 2.8.1

- Doğrulanmış depo sahibi için fork karşılaştırma ve senkronizasyon kısayolları; GitHub üzerinde manuel onay.

---

# OSCam Patch-Manager 2.8.0

- Actions tercihlerini hatırlama, Windows Kimlik Bilgisi Yöneticisinde isteğe bağlı token, sabit bağımlılıkları yeniden yükleme ve imzalı delta güncellemesi.

---

# OSCam Patch-Manager 2.7.9

- 2.7.8 sürümünden 2.7.9 sürümüne imzalı güncellemeyi sınayan bakım sürümü. İşlev veya anahtar değişikliği yok.

---

# OSCam Patch-Manager 2.7.8 (2026-12-25)

- **İmzalama anahtarı değişikliği:** 2.7.8 yeni bir Ed25519 genel anahtarı kullanır. 2.7.7 ve önceki sürümlerden geçişte bir defalık doğrulanmış manuel kurulum gerekir; imza doğrulaması etkin kalır.
- **GitHub Actions: varsayılan genel mod.** Mevcut indirme işleviyle yayımlanan dosyalara erişilebilir ve GitHub hesabı ya da token olmadan genel iş akışının durumu denetlenebilir. Genel istekler iş akışı başlatamaz.
- **İsteğe bağlı geliştirici modu.** Yetkili geliştiriciler kendi token'ları ile depo ve dal seçebilir, mevcut iş akışlarını açıkça başlatabilir ve doğrulanmış çalışma kimliğiyle izleyebilir. Token dağıtılmaz veya iletişim kutusu tarafından kaydedilmez.
- Yerel derleme, indirme ve mevcut yükleme işlevleri değişmedi. 27 çevrimdışı test başarıyla tamamlandı. 2.7.8 sürümü imzalanacak bir sürüm adayı olarak hazırlanmıştır.

---

# OSCam Patch-Manager 2.7.7 (2026-12-23)

- **Resmî güncelleme yolu 2.7.4 → 2.7.7.** Yerleşik araçla doğrudan güncelleme profilleri, ayarları ve oturum açma bilgilerini korur. Yeni kurulum için imzalı tam paketi kullanın.
- **Yama oluştur**, ikili dosyalardaki değişiklikleri de içeren bir Standard Git yaması oluşturur. Program yamanın uygulanabildiğini, sonucun hedef ağaçla tam olarak eşleştiğini ve değişikliklerin geri alınabildiğini doğrular.
- Otomatik başlık her iki commit kimliğini içerir. Yazar ve e-posta alanları kullanılabilir. Yama, çalışan programın klasörüne otomatik oluşturulan dosya adıyla kaydedilir. Günlükte tam yol gösterilir.
- Yama yenileme, **Speedy 802** ve **Speedy 803** devre dışı kalır. Yalnızca Standard yama oluşturulabilir.

---

# OSCam Patch-Manager 2.7.6 (2026-12-23)

- Otomatik başlıklı standart Git yamaları için test sürümü.

---

# OSCam Patch-Manager 2.7.4 (2026-12-21)

- Windows ve Linux sistemlerinde GitHub yüklemesi, tamamlanan r12082 yamasını oscam-cccam-emu.patch gibi eklentileri yeniden uygulamadan doğrular.
- Birlikte yüklenmeden önce iki dal ayrı ayrı doğrulanır. Standart yama Speedy eklentilerini içermez. Speedy 802 ek TVCAS/Conax değişikliklerini içermezken Speedy 803 bunları korur. Seçilen WebIF tasarımı korunur.

---

# OSCam Patch-Manager 2.7.3 (2026-12-21)

- Windows’ta uygulama ile Git çalışma dizini veya geçici klon farklı sürücülerde bulunabilir. Git yine de deponun kök dizinini tam olarak doğrulamalıdır.
- Eşitleme, checkout, pull veya başarılı yama oluşturma işleminden sonra yerel commit doğrulanmış kaynakla yeniden karşılaştırılır. Geçmiş farklıysa uyarı görünür kalır.
- Sistem izleyicisi Linux loop aygıtlarını ve bölümlerini gizler.
- Windows’ta dosya kilidi için bekleme süresi dolduğunda program bekleyen tanıtıcıyı kapatır ve zaman aşımını bildirir. Mevcut kilit korunur.
- Windows’ta proje yedeklemesi özgün dosya baytlarının özetini hesaplar. Önizleme ile arşiv karşılaştırılırken CRLF satır sonları ve ikili veriler korunur. Taşıma işlemi de mevcut ZIP dosyalarının, yamaların ve ayarların tüm baytlarını korur.
- Düzenleyici, yama denetimi, yerel kopyalar ve ZIP dışa aktarımı, EMU sürümü veya WebIF tasarımı değişse bile kullanıcı verileri klasöründe son oluşturulan yamayı kullanır. Düzenleyici daha yeni yamaların üzerine yazılmasını önler.
- Seçim kaydedilir. Standart sürüm gerekli WebIF form düzeltmesini içerir ve Speedy eklentilerini içermez. Özel CSS her iki Speedy seçeneği için isteğe bağlıdır.

Standart · oscam-mirror kaynağından yerel eklentisiz özgün EMU 802 ve özgün CSS.

Speedy EMU 802 · Ortak eklentiler dahildir. Ek TVCAS/Conax emülatörü yoktur. Özgün Conax okuyucusu korunur.

Speedy EMU 803 · Ortak eklentiler ve ek TVCAS/Conax emülatörü.

Her iki Speedy seçeneğinde CCcam.cfg içe aktarma ve WebIF düzenleme, ECM/CW kaydı, simgeli ECMBIN, yenilenmiş dosya tanılama ve Stream Relay olmadan da mutex başlatma bulunur.

Nagra-Tiger kodu r12081 OSCam okuyucusunda zaten bulunur. Dahil edilmesi derlemeye bağlıdır. Kartlar ve cihazlar test edilmedi.

r12081 için incelenen Speedy dallarında yalnızca EMU_VERSION farklıdır. Bu değer gösterilen sürümü, günlüğü ve okuyucu seri numarasını etkiler. Ek düzeltme veya uyumluluk avantajı doğrulanmadı.

- r12082 için iki Git kaynağı aynı olmalıdır. Program, doğrulanmış yamayı aktarmadan önce değişen okuyucu ve test dosyalarını, sürüm satırını ve üst kaydı denetler.

Doğru OSCam r12082 tabanında GNU `patch --fuzz=0` beş yama birleşimindeki 1001 değişiklik bloğunun tamamını satır kayması veya reddedilen blok olmadan uyguladı. 2.7.2 sürümünde r12081 için oluşturulan arşivlenmiş yama r12081 ile tam olarak eşleşti. r12082 üzerinde GNU patch varsayılan ayarlarıyla yapılan denemede `CS_VERSION` bağlam satırı değiştiği için `globals.h` dosyasında `fuzz 2` uyarısı görüldü. Hem Git hem de sıkı doğrulama yamayı reddetti. Taban farklıysa yamayı ilgili Git kaydı için yeniden oluşturun.

---

# OSCam Patch-Manager 2.7.2 (2026-12-21)

- OSCam sürüm seçimi master dalını izler. Dal geçmişinde bulunmayan kayıtlı veya yapıştırılmış commit’ler geçişten önce reddedilir.
- AutoFix, r12081 için doğrulanan oscam-mirror master dalını destekler. Güncellenen Speedy emu-802 ve emu-803 dallarının commit kimliği, OSCam tabanı ve Git ağacı doğrulanır.

---

# OSCam Patch-Manager 2.7.1 (2026-12-21)

- AutoFix, Speedy `master` dalıyla OSCam r12081 için dört dosyadaki çakışmaları giderir (EMU 802 ve 803). Kaynak eşleşmezse veya bilinmeyen bir çakışma oluşursa işlem durur.
- Okuyucular yeniden yüklenirken OSCam hata yönetimi korunur. ECMBIN yalnızca okuyucu listesi başarıyla değiştirildikten sonra yeniden yüklenir. WebIF, okuyucuları yeniden başlatmadan önce ayarları kaydeder ve görüntülenen metindeki özel karakterleri kodlar.
- Windows başlatma betikleri CRLF kullanır, Python sürümünü (3.10–3.15) denetler ve bağımsız değişkenleri her çalışma dizininden iletir. Yükleyici tırnak içindeki yolları kabul eder.

---

# OSCam Patch-Manager 2.7.0 (2026-12-18)

- Dosya ve klasör seçim pencerelerinde Qt, hicolor temasında varsa bilgisayar simgesinin PNG sürümünü kullanır. Böylece WSLg altında SVG arabellek uyarıları önlenir.
- Windows kurulum programı Python ve pip için kısa geçici yollar kullanır ve hedef yolun geri alma için de uygun olduğunu önceden denetler.
- Başlatıcı ve kurulum programı, QtMultimedia ve Linux’ta PulseAudio dahil grafik arayüz kitaplıklarını denetler. Kurulum programı, geçişten önce tüm paket listesinin SHA256 değerini ve yeni çalışma ortamını doğrular. Komut satırı artık `doctor --strict --gui` seçeneğini de destekler.
- CLI komutu `doctor --strict`, Git sürümünün en az 2.40 olduğunu denetler ve iki birleştirme yöntemini de sınar. Sistem tanılaması armv8l ile ARM64 ayrımını yapar.
- Doğrulanmış OSCam r12079 kaynaklarında Speedy ve Mirror için EMU 802 ve 803 oluşturulurken CCcam iki kez eklenmez. Her iki WebIF şablonu da korunur. Bilinmeyen çakışmalar işlemi durdurmaya devam eder.
- Elle EMU seçerken depo, dal ve commit birlikte doğrulanır. Yama başlıkları arayüz dilinden bağımsızdır. Windows’ta proje yedekleme ve geri yükleme düzeltildi, ilerleme çubuğundaki hata iletilerinin kontrastı artırıldı.
- Komut satırı (CLI) masaüstü olmadan çalışır. OSCam kontrol merkezindeki Patch Doctor, kaynak dosyalarını değiştirmeden Git kayıtlarını, nesnelerini ve SHA256 özetlerini kullanarak yamaları denetler.
- Ana pencere ve kontrol merkezi ekrana uyum sağlar. WSLg üzerinde uyumlu hicolor temalarında SVG arabellek uyarılarını önlemek için bilgisayar simgesinin PNG sürümü kullanılır.
- Ubuntu 22.04 üzerinde başlangıç denetimi libxkbfile1 paketini tanır. Git 2.40 veya daha yeni bir sürümün her iki birleştirme testini de geçmesi gerekir.
- Platform ve Python sürümüne göre SHA256 bağımlılık kilitleri eklendi; kurulum hash doğrulaması ve yalnızca ikili paketler gerektirir.
- Yükleyici ayrı bir sanal ortam hazırlar, etkinleştirmeden önce denetler, önceki ortamı yedek olarak saklar ve kesilen geçişleri kalıcı günlükten kurtarır.
- Kullanıcı ayarları, yedekler ve mevcut başlatıcılar korunur. Güvensiz sembolik bağlantılar, geçersiz kilitler, yetersiz disk alanı veya güvensiz izinler işlemi güvenli biçimde durdurur.
- Ayarlar okuma sırasında değişirse önizleme çakışmayı bildirir ve kaydedilen değişiklikleri korur.

---

# OSCam Patch-Manager 2.6.1 (2026-12-14)

- EMU 802 ve 803 birlikte yüklenmek üzere hazırlanırken Windows’ta da Git dosyalarının satır sonları korunur. Dışa aktarılan dosyalar ile Git ağacı arasındaki farklar yine algılanır.
- Live Auto-Fix, Git iletilerinin dilinden bağımsız olarak r12076 ve r12077 için Speedy master ve Mirror master dallarındaki bilinen çakışmaları tanır. Özel diff ayarları artık yama oluşturmayı etkilemez. İmzalı 14 kural ve kaynak doğrulama denetimleri değişmedi.
- Sistem durumu LED’lerinin kapalı veya sabit yanma ayarı ve seçilen yanıp sönme aralığı yeniden başlatma ve güncelleme sonrasında korunur. Kaydetme başarısız olursa kaydırıcı son kaydedilen değere döner.
- Başlatma tamamlandığında revizyon numarası ve karşılama iletisi birlikte tam üç kez yanıp söner. Her yanışta kısa bir ses duyulur. Dil değiştirildiğinde sesler tekrarlanmaz.
- Tema değiştirildiğinde açılış sesi ayarı, ses düzeyi ve ses profilleri korunur. Windows’ta arka plan müziği, önceki sürümlerin kaydettiği dosya yollarında da doğru parçanın kaydedilen konumundan devam eder.

---

# OSCam Patch-Manager 2.6.0 (2026-12-13)

- r12077 için yama oluşturma artık speedy005/master, emu-802, emu-803 ve oscam-mirror/master kaynaklarını destekler. Özel WebIF CSS kullanıldığında da EMU 802 ve 803 için CacheEx düzeltmeleri korunur.
- Git denetimi eşitleme gecikmesini ayrışan geçmişlerden ayırır. Doğrulanmamış birleşimler engellenmeye devam eder.
- Temizleme işlemi etkilenen dosya ve klasörleri gösterir, eş zamanlı işlemleri önler ve sonucu bir kez bildirir. Yeniden oluşturma başarısız olursa önceki yama ve .alt yedeği korunur.

---

# OSCam Patch-Manager 2.5.9 (2026-12-13)

- Yama ve yerel Git deposu oluşturulurken her günlük iletisi yalnızca bir kez gösterilir.
- İlerleme çubuğu, Git işlemleri ve yüklemeler sırasında yüzde değerlerini doğru işler.
- EMU 802 ve 803 birlikte yüklenirken r12073 ile r12076 arasındaki doğrulanmış Speedy ve Mirror kaynakları, WebIF CSS kullanılsa da kullanılmasa da tanınır. Daha önce eklenmiş CCcam uzantıları yeniden uygulanmaz.

---

# OSCam Patch-Manager 2.5.8 (2026-12-13)

- EMU 802 ve 803 için yama oluşturma işlemi, r12076 dahil olmak üzere doğrulanmış speedy005/master ve oscam-mirror kaynaklarını destekler. WebIF için HTTP keep-alive değişiklikleri korunur. Bilinmeyen çakışmalar yama oluşturmayı durdurur.
- Seçilen EMU dalı ilgili depoyla eşleştirilir. Sürüm uyuşmazlığı durumunda mevcut yama ve yedeği korunur.
- Sistem denetimi ve gösterge paneli Windows 11’i daha güvenilir biçimde tanır. Ana günlük penceresi yerleşim ve tıklamalarla ilgili dahili tanılama iletilerini gizler. Git ve derleyici çıktılarının tamamı görünür kalır.

---

# OSCam Patch-Manager 2.5.7 (2026-12-13)

- Live Auto-Fix artık r12076 için doğrulanmış oscam-mirror/oscam-emu kaynak kodunu tanıyor. Üç yeni kural, WebIF, CCcam ve ECM kaydıyla ilgili çakışmaları yalnızca doğrulanmış kaynak sürümlerinde çözüyor. Önceki on bir kuralın tamamı korundu. Bilinmeyen çakışmalar yama oluşturmayı durduruyor.
- Otomatik Git denetimi, OSCam revizyonu aynı kalsa bile yeni commit’leri algılar. DNS, ağ, zaman aşımı ve veri alma hatalarını ayrı ayrı bildirir.
- r12076 için EMU 802 ve 803 yamaları WebIF CSS dosyasıyla veya dosyasız oluşturulabilir ve yenilenebilir. Onaydan sonra yamanın uygulanması, hedef ağaç, geri alma ve deneme derlemesi arka planda denetlenir.
- İşlevler için gerekli 68 dosya denetlenir. Çakışma, kaynak değişikliği veya başarısız denetim durumunda önceki yama ve yedeği korunur. Güncellemeler özel yamaları ve kişisel ayarları korur. Başlangıçta LED ayarı yeniden yazılmadan okunur.
- Seasonal Effects & Holiday Edition, özgün çizimler ve çevrilmiş kutlama mesajlarıyla sekiz tema sunar. Tarihe göre otomatik seçim, elle seçim veya kapalı durum kaydedilir. Yama oluşturulurken animasyonlar duraklar.
- Yüksek kontrastlı günlük renkleri açık ve koyu temalara uyum sağlar. Standart çıktıda ve hata çıktısında zaman damgaları ve boş satırlar korunur. İletişim kutuları, ipuçları ve ilerleme bilgileri altı dilde sunulur. Git ve derleyici tanılama iletileri değişmeden kalır.

# OSCam Patch-Manager 2.5.6 (2026-12-12)

- Windows’ta bağımsız tam ZIP kurulumlarında açılış çökmesi giderildi. İsteğe bağlı yerel Build Station yoksa Build Tool düğmesi paketle gelen başlatıcıyı kullanır.
- Üç çatışma kuralı taslağı, OSCam r12049 EMU aynası içe aktarımının r12073 ile birleştirilmesinde yeniden üretilen çatışmayı kapsar. Kesin commitleri, kaynak ağaçlarını, birleştirme tabanını, Git aşamalarını ve sonuçları doğrular.
- Bildirilen çatışma, aynanın master dalındaki bcce1a42 commitiyle birebir yeniden üretildi. Çatışma ağacının tamamı ve üç Git aşaması eşleşiyor. Diğer kaynak commitleri, Git aşamaları aynı olsa bile reddediliyor.

# OSCam Patch-Manager 2.5.5 (2026-12-12)

- Live Auto-Fix, EMU 802 ve 803 için doğrulanmış iki geçmiş WebIF çakışma örüntüsünü destekler. Bilinmeyen çakışmalar yama oluşturmayı durdurmaya devam eder.
- Çakışma günlüğü, kimlik bilgileri içermeyen kaynak URL’sini, dalı, seçilen commit’i ve Git birleştirme tabanını gösterir.
- Bağımsız olarak doğrulanan r12073 tabanlı EMU 802 ve 803 dal durumları doğrudan seçilebilir. Kaynak doğrulaması, doğrulanmamış commit’leri reddetmeye devam eder.

# OSCam Patch-Manager 2.5.4 (2026-12-11)

- Patch Manager, Git 2.40 veya daha yeni bir sürüm gerektirir ve gerekli iki birleştirme kipini de sınar. Uyumlu kurulumu otomatik seçer. Böyle bir kurulum yoksa başlatıcı, onaydan sonra Git kurmayı veya güncellemeyi önerir.
- Ubuntu 22.04’te başlatıcı, yapılandırılmış APT kaynaklarını denetler ve yalnızca eski Git sürümleri sunuluyorsa izlenecek adımları açıklar.

# OSCam Patch-Manager 2.5.3 (2026-12-08)

- Ayarlar, OSCam Git Sync için ayrı bir ayrıntılı belirtecin girilmesini, sınanmasını, değiştirilmesini ve silinmesini sağlar. Doğrulanan belirteçler yalnızca sistem kimlik bilgisi kasasında saklanır.
- Yama uygulaması Git nesnelerinin aktarımını çalışma ağacının hazırlanmasından ayırır. Bilinen çakışmalar imzalı bir kural arşiviyle çözülebilir. OSCam Git Sync yalnızca doğrulanmış geliştirici hesabına açıktır.
- OSCam r12073, çakışan üç dosya için doğrulanmış bir çözümle desteklenir. OSCam’ın yeni nice önceliği başlatma işlemi ve ECM kaydı korunur.
- Doğrulanmış WebIF çakışma çözümü OSCam r12065’i de destekler. Git çakışma aşamalarını, dosya kiplerini ve sonuç blob’unu revizyon numarasından bağımsız olarak denetler. Bilinmeyen çakışmalarda yama oluşturma durur.

---

# OSCam Patch-Manager 2.5.2 (2026-12-08)

- Çevrimiçi güncelleyici indirme, imza doğrulama, yedekleme, kurulum ve geri alma işlemlerini arka planda yürütür. Arayüz yanıt vermeye devam eder ve indirme ilerlemesini gösterir. Windows çevrimiçi testi yeniden başlatmayı ve zaman aşımında kontrollü iptali doğruladı.

---

# OSCam Patch-Manager 2.5.1 (2026-12-08)

- yama oluşturma ve uygulama için dosyalar eklendi (`oscam_patch_addons/oscam-r12064-webif-resolution.patch`).
- yama oluşturma ve uygulama güncellendi (`oscam_source_integration.py`, `patch_operations.py`).

---

# OSCam Patch-Manager 2.5.0 (2026-12-08)

- Otomatik yama oluşturma, EMU 802 ve 803 için OSCam r12064’ü destekler. Doğrulanan WebIF çakışma çözümü kaynak projedeki okuyucu kaydetme, karakter kaçışlama ve API çıktısının yanı sıra CCcam içe aktarma, ECM günlükleme ve ECMBIN’i korur.
- Tam Streamboard klonlaması için süre sınırı artık 120 saniyedir.

---

# OSCam Patch-Manager 2.4.9 (2026-12-08)

- Varsayılan olarak kapalı olan “WebIF tasarımını yamaya ekle” seçeneği, normal EMU 802/803 yamasını oluştururken veya yenilerken seçilen GitHub ya da yerel CSS’yi ekler. Ayar config.json dosyasında saklanır.
- WebIF Styles’tan kaynak dizininde CSS değiştirme ile kaynak dizini ve OSCam/EMU sürümü seçme seçenekleri kaldırıldı.
- WebIF Styles, GitHub ve yerel dosyalardan CSS yükler. Alıcı profilleri FTP, FTPS, SFTP, korumalı parola saklama, şifreli yedekleme ve isteğe bağlı httpcss etkinleştirmesini destekler.
- Alıcı profilleri oluşturulabilir, düzenlenebilir, çoğaltılabilir ve silinebilir. Arayüz profil sayısını gösterir ve sonraki açılışta son seçilen profili geri yükler.
- Ekranı kaplayabilen HTML/CSS önizlemesi GitHub stilleri ve yerel CSS dosyaları için Durum, Okuyucular, Hizmetler, Yapılandırma ve Günlükler sayfalarını gösterir. Bannerları gömer, dış istekleri engeller ve JavaScript kullanmaz.
- Windows, Linux ve WSL2 başlatıcıları Python, Git ve uygulama bağımlılıklarını denetler. Eksik paketler onaydan sonra kurulur. WebEngine, Qt ile aynı yama sürümünü kullanır.
- İmzalı güncellemeler kurulu sürüm dosyasını eşitler ve kabuk başlatıcılarının çalıştırma iznini korur. Geri alma işlemi önceki sürüm dosyasını geri yükler.
- Windows ilk başlatma denetimi Python çalışma ortamı ve geçici paket dosyaları için daha kısa yollar kullanır. Qt WebEngine, Windows uzun yol ayarı değiştirilmeden kurulabilir.
- Doğrudan Python ile başlatma ve güncelleme sonrası yeniden başlatma dahil tüm başlatma yolları arayüz açılmadan önce bağımlılıkları denetler. Yüklenemeyen modüller onaydan sonra onarılabilir.
- Alıcı dizini seçimi, FTP veya SFTP üzerinden erişilebilen standart OSCam, iCAM ve EMU yapılandırma dizinlerini bulur. Özel yollar kullanılabilir ve CSS yüklemesi hedef dizinin onaylanmasını gerektirir.
- Alıcı profilleri parolanın kayıtlı olup olmadığını gösterir. Boş parola alanı kayıtlı parolayı korur. WebIF Styles penceresi yeniden boyutlandırılabilir ve ekranı kaplayabilir.
- Alıcı profilleri ve WebIF Styles seçimleri config.json dosyasına kaydedilir. Mevcut profiller içe aktarılır ve parolalar sistem kimlik deposunda kalır. FTP hataları başarısız adımı gösterir. MLSD olmayan sunucular LIST kullanabilir.
- Alıcı dizinleri sondaki eğik çizgi olsun ya da olmasın kabul edilir. FTP ve SFTP yapılandırma, yükleme ve yedekleme için standartlaştırılmış yollar kullanır.
- Alıcıdaki FTP ve SFTP testleri, ayrı test dizinlerinde CSS yüklemesini, şifreli yedeklemeyi, httpcss ayarını ve bayt düzeyinde geri yüklemeyi doğruladı. OSCam yeniden başlatılmadı.

---

# OSCam Patch-Manager 2.4.8 (2026-12-08)

- Ana pencere ve iletişim kutularındaki düğmeler için tutarlı, yüksek kontrastlı simgeler. Simgeler arayüzle birlikte ölçeklenir ve açık ve koyu renk şemalarında, imleç düğmenin üzerindeyken de görünür kalır.

---

# OSCam Patch-Manager 2.4.7 (2026-12-07)

- Ölçek düğmesinden önceki yeni düğme etkin EMU sürümünü gösterir. Kaydedilen 802 veya 803 seçimi patch oluşturma ve yenileme için geçerlidir. Varsayılan sürüm 803’tür. Her iki sürüm de yerel OSCam eklentilerini içerir.
- Patch’i S3’e kopyala, mevcut S3 patch’ini yedekler ve son oluşturulan patch’i kopyalar. Yeniden başlatma sonrası sürüm değişikliği, patch işlemleri, hedef ağaçlar ve S3 yedekleme ve kopyalama işlemleri Windows ve Linux’ta doğrulandı.
- EMU 802 ve 803 için GitHub patch dosyaları ayrı yönetilir. Mevcut varsayılan bağlantı yalnızca 803 yüklenirken güncellenir. Çevrimiçi indirme her iki sürümü sunar ve sürümü, dosyanın eksiksizliğini ve diff biçimini denetler.
- GitHub kaynak yüklemesi, EMU 802 ve 803 sürümlerini aynı OSCam tabanına göre doğrular. Onaydan sonra her iki kaynak dalını atomik olarak günceller. İş akışı üç patch dosyasını oluşturur ve yükleme master dalını ve varsayılan indirme bağlantılarını korur.
- Kaynak doğrulaması, yalnızca GitHub iş akışlarını değiştiren commit’lerden sonra da entegre OSCam revizyonunu tanır. Eski revizyonlar ve doğrulanmamış kaynak kodu değişiklikleri reddedilmeye devam eder.
- Patch oluşturma, kaynak yükleme ve GitHub iş akışı Streamboard ile GitHub aynasını karşılaştırır ve iki EMU sürümü için doğrulanmış aynı güncel OSCam tabanını kullanır. Eski, ayrışmış veya doğrulanamayan taban yüklemeyi engeller. İş akışı göndermeden önce kaynak değişirse mevcut patch dosyaları korunur.
- OSCam r12049 için patch oluşturma, doğrulanan WebIF çakışmasını otomatik çözer. Kaynak projenin karakter kaçışları ve altı ECM günlük alanı korunur. Tanınmayan dosya durumları reddedilmeye devam eder. EMU 802 ve 803 uygulandı ve SSL ile ve SSL olmadan derlendi.

---

# OSCam Patch-Manager 2.4.6 (2026-12-06)

- Windows’ta yama uygulanırken oluşan hedef ağaç uyuşmazlığı düzeltildi. Git dizini, yeni dosyalar dahil tüm dosya kiplerini doğrudan yamadan alıyor. Hedef ağacın birebir doğrulaması etkin kalıyor.
- Standart ve EMU yamaları Windows ve Linux’ta başarıyla oluşturulup uygulandı. Her iki durumda da elde edilen Git ağacı beklenen hedef ağaçla eşleşti.

---

# OSCam Patch-Manager 2.4.5 (2026-12-06)

- Yama oluşturulurken JSON yapılandırmasına başvuran yedek akış düzeltildi. Yerel bir `json` içe aktarımı, `oscam-emu.patch` yazılmadan önce işlemi durdurabiliyordu.
- Arayüzdeki tamamlanma bildirimi düzeltildi. İşlem başarısız olduğunda artık başarı bildirimi gösterilmiyor, ilerleme %100’e çıkarılmıyor ve eksik yama açılmaya çalışılmıyor.

---

# OSCam Patch-Manager 2.4.4 (2026-12-06)

- r12034 WebIF arayüzünde **Config → Global → Logging** altında altı yeni genel ayar bulunur. OSCam bu ayarları `oscam.conf` dosyasının `[global]` bölümüne kaydeder.
- **ECM/CW kaydı.** `Ecmcw log dir`, `Record ecm start byte` ve `Record ecm end byte` metin kayıtlarının hedef klasörünü ve ECM bayt aralığını belirler.
- **ECMBIN okuyucusu.** `Bin folder`, `Ecmbin start byte` ve `Ecmbin end byte` ikili dosyaların bulunduğu klasörü ve bayt aralığını belirler. Değişiklikler okuyucular yeniden yüklendiğinde uygulanır.
- EMM günlük kaydı mevcut `emmlogdir` ayarını ve aynı çıktı yolunu kullanmaya devam eder.
- CCcam-WebIF yamasının otomatik entegrasyonu, değişiklikler yinelenmeden Qt oluşturma ve yeniden oluşturma testlerini geçti. Standard, EMU ve AIO sürümleri canlı HTTP testlerini, SSL sürümü ise canlı HTTPS testini geçti.
- İçe aktarma desteği derlendiğinde Dosyalar menüsünde CCcam.cfg görünür. OSCam yapılandırma dizinindeki dosyayı açmak ve kaydetmek için WebIF oturum bilgileri gerekir. Salt okunur mod kaydetmeyi engeller.

---

# OSCam Patch-Manager 2.4.3 (2026-12-06)

- başlangıç ekranı güncellendi (`dialogs_splash.py`).
- yama oluşturma ve uygulama güncellendi (`oscam-emu.patch`, `oscam_patch_addons/README.md`, `oscam_patch_addons/preimages.pack`, `oscam_source_integration.py`).
- yama oluşturma ve uygulama için dosyalar eklendi (`oscam_patch_addons/oscam-cccam-webif.patch`).

---

# OSCam Patch-Manager 2.4.2 (2026-12-06)

- belgeler güncellendi (`README.md`).

---

# OSCam Patch-Manager 2.3.9 (2026-12-06)

- Başlangıç ekranı, altı tasarımın tamamında geçerli sürümü `APP_VERSION` üzerinden gösterir. Matrix tasarımında sürüm satırının konumu ve renkleri korunur. Nebula’da hareketli logo sürüm yazısını kapatmaz.

---

# OSCam Patch-Manager 2.3.8 (2026-12-06)

## OSCam r12034 ve EMU 803

- Yama oluşturma işlemi TVCAS/Conax desteğini ve CCcam.cfg içe aktarmayı Git’in üç yönlü birleştirmesiyle seçilen OSCam kaynak koduna otomatik olarak ekler. Zaten mevcut olan değişiklikleri tanır ve çakışma durumunda doğrulanmış son yamayı korur.
- Her iki ek yama başarıyla uygulandıktan sonra EMU sürümü 802’den 803’e yükselir. Çıktı değiştirilmeden önce yamanın uygulandığı kaynak ağacı beklenen Git ağacıyla karşılaştırılır.
- CCcam.cfg içe aktarma genel ayarlardan etkinleştirilir. Okuyucular yeniden yüklendiğinde yapılandırılan yeniden bağlanma sınırları içe aktarılan C okuyucularına uygulanır.

## İmzalı masaüstü güncellemeleri

- Güncelleyici kurulumdan önce SHA256 bildirim dosyasının imzasını, ZIP’in SHA256 sağlama toplamını ve ZIP imzasını uygulamada sabitlenmiş Ed25519 açık anahtarıyla doğrular. Uyumlu bir delta varsa onu, yoksa imzalı tam ZIP’i kullanır.
- İmzalı silme listeleri belirtilen başlangıç sürümü için geçerlidir ve yalnızca içeriği değişmemiş, silinmesine izin verilen dosyaları kaldırır. Kurulum başarısız olursa geri alma işlemi silinen ve değiştirilen dosyaları geri yükler.

---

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
