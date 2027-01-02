# kemal-iyi

[Kemal](https://github.com/kemalcr/kemal) 1.15'in çekirdeği iyi 0.22'de: rotalar, `Router`,
filtreler, parametreler (form, JSON, dosya yükleme), hata sayfaları. MIT, Kemal'in lisansı
`LICENSE`, radix'inki `LICENSE.radix` içinde.

```crystal
module app

import kemal::*

get "/" do |env|
  "Merhaba"
end

post "/ad" do |env|
  json = env.params.json
  next json if json.is_a?(Error) # 400 ya da 413 olur
  "Merhaba #{json["ad"]?}"
end

Kemal.run 3000
```

`iyi run example_app.iyi` dener. Testler: `iyi test`.

## Kemal'den farkı

| Kemal | burada |
| --- | --- |
| `raise X.new`, `error X do` | `next X.new` (blokta) ya da `return X.new`; `X` için `impl Error` |
| `raise "metin"` | aynı: 500 sayfası, `error Panicked` yakalar |
| `env.params.json["x"]` | önce `is_a?(Error)` ayrılır; `body`, `files`, `all_files`, `raw_body` de öyle |
| `class A < Kemal::Handler`, `def call(env)` | `class A < HTTPHandler`, `def call(context : HTTPContext) : Error?`, `call_next(context)!` |
| `router.namespace "/a" do; get ...` | `router.namespace "/a" do \|r\|; r.get ...` |
| `add_context_storage_type(T)` | `impl Storable for T` |
| 8 KB'ı aşan cevap hemen yola çıkar | cevap zincir bitene kadar bellekte; sonradan gelen hata 200'ü 500'e çevirir |
| bozuk multipart parça başlığı 400 | std'nin okuyabildiği kadarı okunur |
| metot adında `*` geçen özel fiilde filtre genişler | genişlemez |
| `-Dpreview_mt` ile çok iş parçacığı | tek iş parçacığı |

Yok: WebSocket, SSE, statik dosya ve `send_file`, gzip, `only`/`exclude`, komut satırı
seçenekleri, sinyalle kapanma, şablonlar (`render`, `content_for`), geliştirme sayfasında yığın izi.
Yüklenen gövde diske akmaz, önce belleğe alınır (`max_request_body_size`, 8 MB).

## Testler

343 test Kemal'in kendi `spec/`inden geliyor: `crystaltoiyi spec` çevirdi, bir kısmı yukarıdaki
farklar yüzünden elle uyarlandı. 5 test de `radix` için. Alınmayanlar:

- Burada olmayan özelliklerin testleri: WebSocket, statik dosya, gzip, `only`, komut satırı, şablonlar.
- Önbellekte eşzamanlı arama (2), rota ağacını dışarıdan değiştirme (3), günlük yakalama (2).
- Yola çıkmış cevap (2), sarılmış ya da kapanmış `response.output` (3), 2 GB'lık `HEAD` (1).
- Yükleme: önden okunmuş gövde ve sınırı (3), bozuk parça başlığı ve yarım gövde (4), açık dosya
  sayısı (1), eski `tempfile` (1).
- Özel fiilde filtre anahtarı (2), kapanış mesajı ayarı, sürüm sabiti ve ek seçenekler (3).

`radix` ayrıca Crystal'inkiyle 4.000 rastgele rota kümesinde karşılaştırıldı: 48.806 satırın 13'ü
farklı. Hepsinde aynı rota seçiliyor, Crystal bırakılmış daldan fazladan parametre sızdırıyor.
