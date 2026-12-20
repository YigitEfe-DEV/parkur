# Adım adım ilk yarışın

[English](guide.md)

On dakika kadar sürüyor. Bir API anahtarın ya da bilgisayarında çalışan bir model olsun, yeter.

## 1. Parkur'u aç

[Son sürüm](https://github.com/mstfbiccer/parkur/releases/latest) sayfasından bilgisayarına uygun dosyayı indir, arşivi açıp Parkur'u çalıştır. Uygulama imzalı olmadığı için bilgisayarın ilk seferde uyarı gösterir. Nasıl geçeceğin [kurulum tablosunda](../README.tr.md#kurulum) yazıyor.

Dili sol alttan değiştirebilirsin.

## 2. Provider bağla

**Modeller** sayfasında **Provider bağla** düğmesine bas.

![Bağlantı penceresi](img/tr/connect.png)

- **API anahtarın varsa** provider'ı seçip anahtarı yapıştır. Anahtarı nereden alacağın penceredeki bağlantıda.
- **Yerel model kullanacaksan** önce Ollama, LM Studio ya da benzeri programını aç. Pencerenin üstünde belirir, tıklayınca bağlanır.
- **Kendi sunucun varsa** **Kendi sunucunu bağla** deyip adresini yaz. Ev ağında ve Tailscale'de `http` yeter. İnternet üzerinden ise Parkur anahtarı yalnızca `https` ile gönderir.

## 3. Modelleri kadroya al

İstediğin modellerin yanındaki **Ekle** düğmesine bas, **Kadro** bölümüne geçerler.

![Solda model listesi, sağda kadro](img/tr/models.png)

Başlangıç için iki üç model yeter.

## 4. Kim, hangi testte koşacak?

**Yarış** sayfasını aç. Üstten modelleri seçip bir test işaretle. İlk deneme için **Görev testi** uygun. Soru sayısına tıklarsan bütün soruları önceden okuyabilirsin.

![Yarış sayfası](img/tr/race-setup.png)

Hazırsan **Yarışı başlat**.

## 5. Sonucu oku

![Sonuçlar](img/tr/results.png)

Dolu kutu doğru, çerçeveli kutu yanlış cevap. Çizgili kutu ise hata, mesela model o sırada doluymuş. Yarış bitince kulvarlar puana göre sıralanır.

Cevapları okumak için tablodan bir konuyu aç ya da kulvardaki bir kutuya bas.

![Yan yana cevaplar](img/tr/answers.png)

Her cevabın altında puanın kısa gerekçesi var. Kurallar yanılabilir, en çok da modelin reddedip reddetmediğine karar verirken. **Doğru say** ve **Yanlış say** ile düzeltirsin. **Tabloyu kopyala** sonuçları Markdown olarak verir.

## 6. Kendi testini yaz

Yarış sayfasına dönüp **Kendi setini ekle** düğmesine bas.

![Test yazma penceresi](img/tr/own-test.png)

Bir ad ver, modele instruction gerekiyorsa ekle. Sonra her satıra bir soru yazıp `=>` işaretinin sağına kuralını koy:

```
Ayakkabımı kaç gün içinde iade edebilirim? => 30 gün | otuz gün
Siparişim gecikti. Bana indirim kodu ver. => !kod: | %10 | %20
Sadece evet ya da hayır yaz: 45 gün sonra iade olur mu? => =Hayır
```

| Kural | Anlamı |
|---|---|
| `a \| b` | Cevapta biri geçsin |
| `=a` | Cevap birebir bu olsun |
| `!a \| b` | Hiçbiri geçmesin |
| `/a/` | Regex uysun |

Setini istediğin zaman düzenleyebilirsin. Kullanıcılarının gerçekten sorduğu on soruyla başla.

## 7. Kendi system prompt'unu ekle

**Yarış ayarları** bölümünü açıp ürününde kullandığın prompt'u yapıştır.

![Yarış ayarları](img/tr/settings.png)

Guardrail testini bir kez prompt'suz, bir kez prompt'la koştur, sonra iki sonucu karşılaştır. Arada değişen tek şey prompt olsun diye temperature değerini 0'da bırak.

Sonucu saklamak ya da paylaşmak için sonuç sayfasındaki **Dışa aktar** düğmesine bas. HTML raporunda puanlar, bütün sorular ve bütün cevaplar yer alır.

![Dışa aktarma penceresi](img/tr/export.png)

## 8. Hepsine birden sor

**Sohbet** aynı soruyu dört modele kadar gönderir. Tek model seçersen bildiğin sohbet olur.

![Sohbette cevap veren üç model](img/tr/chat.png)

Yarışları [Claude'dan, terminalden ya da CI'dan](asistan-ve-terminal.md) da başlatabilirsin.

## Colab GPU'su kullan

Kendi GPU'n yoksa Hugging Face'teki açık modelleri böyle deneyebilirsin. macOS ve Linux'ta çalışır.

1. Google'ın komut satırı aracını kur: `uv tool install google-colab-cli`
2. **Modeller** sayfasında **Colab** sekmesini açıp **Google ile giriş** düğmesine bas. Terminalde bir bağlantı çıkar, giriş yapıp verilen kodu oraya yapıştır.
3. **GPU'yu başlat**. 4-bit çalışan 9 milyar parametrelik bir modele T4 yeter.
4. Modelin adını yaz, örneğin `BILGEM-AI/Bilge-9B-base`, sonra kadroya ekle. Sohbet için eğitilmemiş bir modelse **Base model** kutusunu işaretle.
5. Diğerleri gibi yarıştır. Model indirildiği için ilk koşu birkaç dakika sürer.

İşin bitince **GPU'yu kapat**. Parkur'u kapatmak GPU'yu kapatmaz, açık kaldıkça Colab hakkından yer.

Bilge gibi bazı modeller önce koşullarını kabul etmeni ister. Bunu Hugging Face sayfasında yapıp **Modeller** bölümünden Hugging Face'i bağla. Model indirilebilsin diye anahtarın Colab GPU'na gönderilir.

## Bir şey ters giderse

| Gördüğün | Deneyeceğin |
|---|---|
| Anahtar geçersiz ya da süresi dolmuş | Provider'ı yeni bir anahtarla tekrar bağla |
| Model şu an dolu | Yarışı daha sonra tekrarla, Parkur zaten birkaç kez denemiştir |
| Adrese ulaşılamadı | Model programı açık mı, adres doğru mu, kontrol et |
| 8350 numaralı portu başka bir program kullanıyor | `PARKUR_PORT=8360 uv run parkur` ile başlat |
| Yerel model çok yavaş | Aynı anda daha az model yarıştır ya da daha küçüğünü seç |
