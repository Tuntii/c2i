<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="crystaltoiyi" width="440">
  </picture>
</p>

[English](README.md) | Türkçe

Crystal projesini [iyi](https://github.com/iyilang/iyi)'ye taşır.

```sh
iyi build -o crystaltoiyi main.iyi
crystal build -o c2i-tree tree/tree.cr

crystaltoiyi check ../kemal                       # ne geçer, ne kalır; hiçbir şey yazmaz
crystaltoiyi convert ../kemal --out ../kemal-iyi  # modülleri ve kalan işi yazar
crystaltoiyi spec ../kemal/spec --out testler     # *_spec.cr -> *_test.iyi
```

iyi 0.22 ve Crystal gerekir; `convert` onun standart kütüphanesini okur: komutun başına
`CRYSTAL_PATH="$(crystal env CRYSTAL_PATH)"` yaz. `export` etme: `iyi` de onu okur ve kendi kütüphanesini bulamaz.
Windows'ta kurulum İngilizce [README](README.md#install)'de. Küçük bir deneme: [ornek/greeter](ornek/greeter).

`check` üç şeyi ayırır: aracın kendi yazacağı yer, elle bakılacak yer, önce
tasarım isteyen engel. `--json` aynı listeyi ajanlar için verir.

`convert` iki aşamadır:

1. iyi 0.22'nin `migrate`'i ad alanlarını, import'ları, döngüleri ve eksik
   türleri yazar. 0.23 bu komutu kaldırıyor, o yüzden 0.22 yanında durmalı:
   `--iyi22 YOL`. Türler projenin testlerinden okunur ve bellek ister (Kemal'de
   5 GB sınırına tek başına sığdı); `--no-annotate` bu adımı atlar.
   Projede hem `close` hem `close!` varsa `./c2i-tree` (ya da `--tree YOL`), yani Crystal'in kendi
   ayrıştırıcısı her `close!`u bulur; adı `close_bang` olur.
2. Bu araç Crystal'in kütüphanesini iyi'ninkine çevirir ve kalanı derleyiciye
   sorar (`--iyi YOL`, ör. 0.23): eksik import'u ve dönüş tipini onun cevabından yazar.

Projenin `lib/`deki shard'ları da çevrilir ve çıktıya konur; iyi karşılığını bildiğin
shard'ı `[shards]`e yazarsan ona dokunulmaz.

`migrate`in sessizce bozduğu iki şey kaynağa bakılarak geri konur: `x.sort!` yerine yazılan,
sonucu atılan `x.sort`, ve aynı modüle inip birbirini ezen `A::Parser.parse` ile `B::Parser.parse`.

Projenin yeniden açtığı kütüphane türü (`class HTTP::Server::Context`) `trait` + `impl` olur, eklenen
alanlar `context.attachment`taki bir durum sınıfına gider. O metotlara muhtaç olup sahibinin import
ettiği modül sahibine katılır: iyi'de import döngüsü olmaz. Eskisini ezen metot (`previous_def`)
çevrilmez, `KALAN.md`de adı yazar. Hangi türler açılabilir: kurallarda `[open]` ve `[missing]`.

Kuralların sonucunu belli ettiği `{% if %}` dalları ve yazılı bir listenin üstünde dönen `{% for %}`
açılır: makronun içindeki hatayı derleyici satırıyla söylemez, onarılamaz.

`raise`, `rescue` ve `ensure` çalışır: `compat/exceptions.iyi` hatayı panic ile fırlatır, türüyle
geri verir. Hatayı dönüş değeri yapmak istersen `c2i.toml`da `rescue` kuralını `manual` yap.

Çıktıda `KALAN.md`, `kalan.json` ve kalanı bitirecek kişi ya da ajan için
`AJAN.md` vardır. Dolu bir klasörün üstüne yazmaz.

`spec` testleri çevirir: `describe` düzleşir, `it` `test` olur, `should` `assert_eq` ve
arkadaşlarına döner. `--in ÇIKTI` verilirse türleri `convert`in çıktısından import eder ve
`spec_helper`ı her dosyanın içine koyar. Projede `Spec.before_each` varsa her testin başına `before_each` yazar.
Çeviremediği beklentiyi olduğu gibi bırakıp satırını söyler. Projenin kendi adları için
`--rules DOSYA`: örneği `ornek/kemal-iyi/c2i.toml`.

## Örnek: Kemal

[ornek/kemal-iyi](ornek/kemal-iyi) Kemal'in çekirdeği, `convert` çıktısından elle bitirildi ve
Kemal'in kendi testlerinden 343'ünü geçiyor. Neyin farklı, neyin eksik olduğu README'sinde.

Elle bitirilmeyen, doğrudan `convert` çıktısı olan Kemal 1.15.0'ın 19 modülünün 19'u derleniyor, elle bakılacak 18 yer
kalıyor. Varsayılan ayarla gerçek istek karşılıyor: statik dosya sunuyor, SSE parça parça akıyor, WebSocket konuşuyor
([duman.iyi](bench/kemal-test/duman.iyi), [canli.iyi](bench/kemal-test/canli.iyi)). Kemal'in 600
testinden 534'ü geçiyor, 10'u kalıyor, 56'sı derlenmiyor. Bu, 2 Ocak 2027'de bir Windows makinesindeki tek koşu; güncel
sayı [iyi.tuntii.com](https://iyi.tuntii.com)'da.
Ölçen: [bench/kemal-test/kos.py](bench/kemal-test/kos.py).

Testleri de aynı araç çevirdiği için bir hata ikisinde birden gizlenebilir. Onu [esit.py](bench/kemal-esit/esit.py)
yakalar: asıl Kemal'e ve çevrilmişine aynı 479 ham isteği iki ayrı ayarla atar; durumu, başlıkları, gövdeyi ve
bağlantının nasıl bittiğini karşılaştırır. İlk koşusu statik dosyaların hiç sıkıştırılmadığını buldu. Şimdi kalan her
farkın nedeni biliniyor ve betikte yazılı; çoğu iki standart HTTP kütüphanesinden geliyor.

## Kemal'in shard'ları

| | modül | derlenen | kendi testleri |
| --- | --- | --- | --- |
| radix | 5 | 5 | 61'in 61'i, elle dokunmadan |
| backtracer | 4 | 4 | 28'in 20'si, `$~` satırları elle yazılınca; kalan 8 `caller` istiyor |
| exception_page | 2 | 2 | testleri tarayıcı ister, koşulmadı; sayfa üretildi ve kaçışı denetlendi |

On proje daha dört saatte bir çevrilip sınanıyor: [iyi.tuntii.com](https://iyi.tuntii.com).

## Ayar

Kurallar [rules/default.toml](rules/default.toml) içinde. Projenin kökündeki
`c2i.toml` (ya da `--rules DOSYA`) onların üstüne yazar:

```toml
[shards]
"radix" = "github.com/ben/radix"

[types]
"HTTP::Handler" = "uygulamam/handler::Handler"

[[rule]]
id = "ensure"
kind = "off"
```

## Sınırlar

- Statik dosya bütün okunup gönderilir. `compat/static.iyi` birden çok `Range` isteğine dosyanın tamamını verir.
- WebSocket ve SSE çalışır. WebSocket'te `stream`, `receive` ve istemci tarafı (`HTTP::WebSocket.new(uri)`)
  yok. `flush` ile akan cevaptan sonra bağlantı kapanır; `flush` çağırmayan cevap bütün gönderilir.
- Makro içinde açılan şablon (`ECR.embed`, Kemal'in `render`i) çevrilmez.
- TLS yok: `without_openssl` dalı seçilir.
- Exception'ın izi (`backtrace`, `caller`) ve son eşleşme (`$~`) iyi'de yok.
- Çağrılmayan generic metodu derleyici denetlemez. "Derlendi" yetmez, `spec` ile testleri koş.
- `check`in "kurala takılmayan satır" sayısı bir üst sınırdır: yalnız bilinen
  farkları sayar. Gerçek ölçü `convert`ten sonra derlenen modül sayısıdır.

`bench/kos.sh` aynı uygulamayı dört kez ölçer: Kemal (Crystal), iyi'nin kendi sunucusu, uyum paketi
ve `ornek/kemal-iyi`. İşlemci süresi, µs/istek, sakin bir sunucuda 6 turun ortancası [en az-en çok]:

| | `/` | `/users/7` | `/json` |
| --- | --- | --- | --- |
| Kemal, Crystal 1.21 | 55,7 [51-62] | 54,6 [52-59] | 58,0 [54-60] |
| kemal-iyi, iyi 0.22 | 55,8 [52-59] | 60,5 [58-63] | 62,0 [59-64] |

`/`de fark yok, `/users/7` %11, `/json` %7 yavaş. Kalan fark bellek ayırmadan geliyor: iyi'nin kendi HTTP
sunucusu istek başına 74-101 kez bellek ayırıyor, Kemal 23-31 kez. Ölçülen kemal-iyi, SSE ve WebSocket
eklenmeden hemen önceki sürüm.

## Lisans

[Apache-2.0](LICENSE). `ornek/kemal-iyi` ve `bench/kemal-test` Kemal'den ve radix'ten türedi, ikisi de MIT;
`compat/`ın bir kısmı Crystal'in standart kütüphanesini izler (Apache-2.0). Ayrıntı [NOTICE](NOTICE)'ta,
özgün bildirimler [licenses/](licenses) içinde. `convert` LICENSE dosyalarını taşımaz: çevirdiğin projenin
ve shard'larının bildirimlerini çıktıya kendin koy.
