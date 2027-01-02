# Crystal'in kendi ayrıştırıcısı projeyi okur, araç yerleri buradan alır (c2v'nin clang'ı gibi).
# `c2i-tree PROJE` -> {"src/a.cr": [["close!", satır, baytla sütun], ...]}; ikisi de 1'den başlar.
# `c2i-tree format PROJE` -> {"src/a.cr": "biçimlenmiş metin"}, yalnız biçimi değişenler.
# Yalnız ayrıştırır, LLVM istemez. Makro gövdesi metin olarak kalır, içindeki adlar çıkmaz.
require "compiler/crystal/formatter"
require "json"

class Bangs < Crystal::Visitor
  getter found = [] of {String, Int32, Int32}

  def initialize(@lines : Array(String))
  end

  def visit(node : Crystal::Def | Crystal::Call)
    if node.name.size > 1 && node.name.ends_with?('!') && (at = node.name_location)
      found << {node.name, at.line_number, @lines[at.line_number - 1].char_index_to_byte_index(at.column_number - 1).not_nil! + 1}
    end
    true
  end

  def visit(node : Crystal::ASTNode)
    true
  end
end

if ARGV[0]? == "format"
  made = {} of String => String
  Dir.cd(ARGV[1]? || abort("c2i-tree format PROJE")) do
    Dir.glob("src/**/*.cr", "spec/**/*.cr").sort.each do |path|
      text = File.read(path)
      tidy = Crystal.format(text, path)
      made[path.gsub('\\', '/')] = tidy unless tidy == text
    rescue ex
      # Okunamayan dosya olduğu gibi kalır; `migrate` onu kendi sözüyle söyler.
      STDERR.puts "#{path}: #{ex.message}"
    end
  end
  puts made.to_json
  exit
end

root = ARGV[0]? || abort "c2i-tree [format] PROJE"
files = {} of String => Array({String, Int32, Int32})
Dir.cd(root) do
  Dir.glob("src/**/*.cr", "spec/**/*.cr").sort.each do |path|
    text = File.read(path)
    parser = Crystal::Parser.new(text)
    parser.filename = path
    bangs = Bangs.new(text.lines)
    parser.parse.accept bangs
    files[path.gsub('\\', '/')] = bangs.found.uniq unless bangs.found.empty?
  rescue ex : Crystal::SyntaxException
    abort "#{path}: #{ex.message}"
  end
end
puts files.to_json
