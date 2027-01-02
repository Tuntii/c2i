<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" alt="crystaltoiyi" width="440">
  </picture>
</p>

[English](README.md) | Türkçe

crystaltoiyi bir [Crystal](https://crystal-lang.org) projesini, shard'larını ve testlerini
[iyi](https://github.com/iyilang/iyi)'ye çevirir, bitiremediği yerleri listeler.

On bir gerçek proje dört saatte bir çevriliyor, sınanıyor ve hızı Crystal'le karşılaştırılıyor:
**[iyi.tuntii.com](https://iyi.tuntii.com)**

Çevirinin örneği İngilizce [README](README.md#example)'de.

## Kurulum

Crystal ve iyi **0.22** gerekir; sonraki sürümlerde `convert`in başladığı `iyi migrate` yok.

```sh
curl -fsSL https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.sh | IYI_VERSION=0.22.0 sh
export PATH="$HOME/.local/bin:$PATH"

git clone https://github.com/Tuntii/c2i && cd c2i
iyi build -o crystaltoiyi src/main.iyi
crystal build -o c2i-tree src/tree.cr
```

Windows komutları İngilizce [README](README.md#install)'de.

## Kullanım

```sh
# Ne çevrilir, ne çevrilmez. Hiçbir şey yazmaz.
./crystaltoiyi check examples/greeter

# iyi modüllerini yazar.
CRYSTAL_PATH="$(crystal env CRYSTAL_PATH)" ./crystaltoiyi convert examples/greeter --out ../greeter-iyi

# *_spec.cr dosyalarını *_test.iyi yapar, sonra koş.
./crystaltoiyi spec examples/greeter/spec --out ../greeter-iyi --in ../greeter-iyi
cd ../greeter-iyi && iyi test
```

- `CRYSTAL_PATH`i yalnız `convert` için yaz, `export` etme: `iyi` de onu okur.
- Çıktıdaki `KALAN.md` kalan işi listeler, `AJAN.md` onu bitirecek kişiye ya da ajana yol gösterir.
- Derlenen modül yine de yanlış olabilir: iyi, çağrılmayan generic metodu denetlemez. Testleri koş.
- `convert` tipleri testlerinden öğrenir, büyük projede bu bellek ister: Kemal yaklaşık 5 GB kullanıyor.
  `--no-annotate` bu adımı atlar.

Bütün seçenekler için `./crystaltoiyi` yaz.

## Sınırlar

Çoğu projede elle yapılacak iş kalır. Çevrilmeyenler:

- iyi'de olmayan `backtrace`, `caller` ve `$~`
- makro içinde açılan şablonlar: `ECR.embed`, Kemal'in `render`i
- `previous_def` ile kütüphane metodunun yerine geçen metotlar
- TLS ve WebSocket'in istemci tarafı

## Ayar

Projene bir `c2i.toml` koy ya da `--rules DOSYA` ver; [varsayılan kuralların](src/rules/default.toml) üstüne yazar:

```toml
[shards]
"radix" = "github.com/ben/radix"   # shard'ı çevirme, bunu import et

[types]
"HTTP::Handler" = "uygulamam/handler::Handler"

[[rule]]
id = "ensure"
kind = "off"
```

## Depo

| | |
| --- | --- |
| `src/` | Araç: her adım bir modül, testi yanında. Komut satırı `main.iyi`. |
| `src/compat/` | Çıktıya kopyalanan paketler: HTTP, WebSocket, exception ve Crystal kütüphanesinin başka parçaları. |
| `src/rules/` | Çeviri kuralları. |
| `examples/` | `greeter` ve elle bitirilmiş Kemal çekirdeği `kemal-iyi`. |
| `test/kemal/` | Kemal'in kendi testlerini çevrilmiş Kemal'de koşar. |
| `test/parity/` | İki Kemal'e aynı istekleri atıp cevapları karşılaştırır. |
| `bench/` | Crystal'le hız karşılaştırmaları. |
| `site/` | iyi.tuntii.com'u üretir. |

Aracın testleri: `iyi test`.

## Lisans

[Apache-2.0](LICENSE). Bazı parçalar Crystal, Kemal ve radix'ten geliyor; ayrıntı [NOTICE](NOTICE)'ta. `convert` lisans
dosyalarını taşımaz: çevirdiğin projenin ve shard'larının lisanslarını çıktıya kendin koy.
