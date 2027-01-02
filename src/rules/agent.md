# Kalan işi bitirme

Bu klasörü `crystaltoiyi convert` yazdı: Crystal projesinin iyi modülleri.
`kalan.json` kurallara takılan yerler, `KALAN.md` aynı liste ve her modülün
derleyicideki ilk hatası.

## Sıra

1. `KALAN.md` içindeki engellerden başla: eksik shard, yeniden açılmış tür, çevrilemeyen `rescue`.
2. En az import'u olan modülden yukarı çık. `iyi check -f json MODÜL.iyi` hataları
   verir. `iyi fix`i körlemesine koşma: benzer ad önerir (`tap` yerine `map`).
   `raise`, `rescue`, `tap`, `try`, `not_nil!` için `compat/exceptions` ve `compat/crystal` yazılmıştır, elle çevirme.
3. "Çevrilmeyen parçalar"a bak: ezilen metotlar ve karşılığı olmayan üst sınıflar. Kalan
   `*_crystal.cr` varsa iyi değildir; metotlarını `trait`e taşı, sonra dosyayı sil.
4. Her modül derlenince eski projenin testlerini taşı: `crystaltoiyi spec
   ESKİ/spec --out KLASÖR` çoğunu `*_test.iyi` olarak yazar, `iyi test` koşar.
   Derlenmesi davranışın aynı kaldığını göstermez; çağrılmayan metot denetlenmez bile.

## Kalıplar

| Crystal | iyi |
| --- | --- |
| `$~["ad"]` | `if found = desen.match(metin)`, `found["ad"]` |
| `throw`/`attempt` taklidini bırakıp hatayı değer yapmak | dönüş tipi `T \| NotFound`, `return NotFound.new`, çağıran `case ... in` ya da `!` |
| `class NotFound < Exception` | `struct NotFound` ve `impl Error for NotFound` |
| `include Handler` | `trait Handler` ve `impl Handler for Tür` |
| `with r yield` | `yield r`, çağıranda `\|r\| r.get ...` |
| `n += 1 while koşul` | blok `while` |
| `class String; def shout` | `def shout(text : String)` ya da `trait` |
| `class HTTP::Server::Context; property x` | `pub trait Ek` + `impl Ek for HTTPContext`; durum, `context.attachment`a konan bir `HTTPAttachment` alt sınıfında |
| HTTP handler'ında `raise X.new` | `return X.new`; `call` ve `call_next` `Error?` döner, `call_next(context)!` yukarı geçirir |
| rota bloğunda `raise X.new` | `next X.new`; blokta `!` yazılamaz: `y = f; next y if y.is_a?(Error)` |
| `rescue ex` ile her şeyi yakalamak | `group { \|g\| g.spawn(unit: :same) { ... }.value }`: panic `Panicked` olarak döner |
| `{% if compare_versions(...) %}` | dalı sil |

## Sessiz farklar

Derlenir ama başka iş yapar; aramadan bulunmaz:

- `Regex#match?` iyi'de metnin **tamamını** ister. "İçinde geçiyor mu" için
  `düzen === metin` ya da `metin.matches?(düzen)`.
- iyi'nin `raise "metin"`i `attempt` içinde `Foreign` olarak döner; türü yoktur.
- Dize dilimleri (`s[i]`, `s[a..b]`, `s[i, n]`) **bayt** sayar, `size` ve `MatchData#begin` **harf**.
  Türkçe metinde ikisini karıştırma: `bytesize` ve `byte_begin` kullan.
- `sleep 5` Crystal'de saniye, iyi'de milisaniyedir; araç `Compat::Crystal.nap` yazar.
- Dönüş tipi bilinemeyen, hiç çağrılmayan def `: Nil` yazılır. Değerini kullanan yer derlenmezse
  doğru tipi sen yaz.
- `throw` kullanmayan handler'da `def call(context) : Nil` derlenir ama dönen hatayı yutar; `: Error?` yaz.
- `URI.decode` bozuk `%zz`de panic eder; araç Crystal gibi davranan `Escapes.decode` yazar.
  `JSON.parse` de panic eder: dışarıdan gelen metinde `JSON.parse?`.
- `Path#join` ve `/`: iyi'de `/` ile başlayan parça kökün **yerine geçer**, Crystal'de ucuna eklenir.
  Dışarıdan gelen yolu böyle ekleme, klasörün dışına çıkılır. `expand` da sondaki `/`yi düşürür.
- `getter x : T { ... }` bloğu sessizce atılırdı; araç onu `@x ||= ...` yapar.
- `Server.serve`, `workers: 1` ile bile blokun ulaştığı modül durumunu reddeder;
  `examples/kemal-iyi/kemal.iyi`deki kabul döngüsüne bak.

Ayrıntı: `iyi doc AD`. 0.23 ve sonrasında `iyi guide from-ruby-crystal`, `iyi guide errors`.
