# Ümmet Merkezi — 181 dil aday matrisi

Google MADLAD-400 3B model deposunun sabit revizyonundaki 4.427.844 baytlık SentencePiece sözlüğü indirildi, SHA-256 doğrulandı; model ağırlığı indirilmedi. 256.000 sözlük birimi ve 456 adet `<2...>` biçimli kontrol/dil etiketi görüldü. Son gruptaki script ve kontrol işaretleri dil sayılmadı. Mevcut 181 ISO 639-3 hedefiyle yalnız tam kod veya resmî alpha-2 eşdeğeri eşleştirildi. Bir makro dil veya dil varyantı başka hedefin yerine geçirilmedi.

- MADLAD hedef token adayı: **153/181**; bu sayı çeviri kalitesi, kaynak yönü, çalıştırılmış model ya da yayın onayı değil.
- Chrome cihaz içi API: **38/181** belgeli kimlik; çalışma anında dil çifti ve cihaz kontrolü gerekir.
- Argos: [paket dizininde](https://github.com/argosopentech/argospm-index/blob/main/index.json) 100 paket; **45/181** kimliğin en az bir paket yönü ve **44/181** kimliğin İngilizce ile iki yönlü doğrudan paketi mevcut. Paket dosyaları/tek tek lisans ve performans doğrulanmadı. İngilizce ara dil kullanımı sonuç doğruluğunu garanti etmez.
- Birleşik kanıt: **153/181 aday**, **28 eksik**, **0 gerçek çalışma testi**, **0 bağımsız dil onayı**. Kapsam JSON'da dil başına açık.

Kaynaklar: [Google araştırma deposu](https://github.com/google-research/google-research/blob/master/madlad_400/README.md), [model kartı](https://huggingface.co/google/madlad400-3b-mt), [sabit revizyon sözlüğü](https://huggingface.co/google/madlad400-3b-mt/resolve/fa184c6/spiece.model), [Chrome dokümantasyonu](https://developer.chrome.com/docs/ai/translator-api). Model kartının Apache-2.0 lisansı ücretsiz hesaplama/hosting garantisi değildir. Kullanıcı mesajları, kişisel veri, ayet/hadisler gönderilmedi. Anlam doğruluğu, kaynak ve hedef dil çifti, cihaz hafızası/performans, insan moderasyonu ve dil uzmanı onayı gereklidir.

`audit-madlad-vocab.py` yerel sözlük dosyasını ayrıştırarak token listesini yeniden hesaplar; çalıştırmak için sözlük dosya adı spiece.model olmalıdır. JSON matrisinin kapsam/sayaç/yanlış onay denetimi `node check-translation-coverage.mjs`; gerçek çeviri çalıştırmaz.
